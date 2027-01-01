"""Read course references and extend the 4.0.1 object table for offline tracks."""
import re
import struct

from variants import catalog

FLOW = 'Data/objflow.byaml'
MAX_OBJECTS = 4096
STRING, ARRAY, DICT, STRINGS, BOOL, INT, FLOAT = 0xa0, 0xc0, 0xc1, 0xc2, 0xd0, 0xd1, 0xd2


class Byaml:
    """Only the little-endian nodes used by course maps and objflow."""

    def __init__(self, path):
        if not 16 <= path.stat().st_size <= 8 << 20:
            raise ValueError('Invalid course data size')
        self.data = path.read_bytes()
        if self.data[:4] != b'YB\x01\x00' or len(self.data) > 8 << 20 or self.word(4) not in (16, 20):
            raise ValueError('Unsupported course data')
        keys, self.values = self.word(4), self.word(8)
        self.root = self.word(keys - 4)  # Maps can have an extra path table offset.
        self.keys = [self.string(keys, i) for i in range(self.count(keys, STRINGS, 1024))]

    def word(self, pos):
        if pos + 4 > len(self.data):
            raise ValueError('Truncated course data')
        return struct.unpack_from('<I', self.data, pos)[0]

    def count(self, pos, kind, limit=16384):
        header = self.word(pos)
        if header & 255 != kind or header >> 8 > limit:
            raise ValueError('Unexpected course data table')
        return header >> 8

    def string(self, table, index):
        if index >= self.count(table, STRINGS):
            raise ValueError('Invalid course string index')
        start = table + self.word(table + 4 + 4 * index)
        end = table + self.word(table + 8 + 4 * index)
        if not start < end <= len(self.data) or end - start > 256 or self.data[end - 1]:
            raise ValueError('Invalid course string')
        return self.data[start:end - 1].decode('utf-8')

    def name(self, index):
        name = self.string(self.values, index)
        if not re.fullmatch(r'[a-zA-Z0-9_-]{1,96}', name):
            raise ValueError('Invalid course object name')
        return name

    def fields(self, pos):
        result = {}
        for i in range(self.count(pos, DICT, 256)):
            at = pos + 4 + 8 * i
            entry = self.word(at)
            key = entry & 0xffffff
            if key >= len(self.keys) or self.keys[key] in result:
                raise ValueError('Invalid course field')
            result[self.keys[key]] = entry >> 24, self.word(at + 4)
        return result

    def array(self, pos, kind, limit=16384):
        count = self.count(pos, ARRAY, limit)
        if self.data[pos + 4:pos + 4 + count] != bytes([kind]) * count:
            raise ValueError('Unexpected course array type')
        start = pos + 4 + ((count + 3) & ~3)
        if start + 4 * count > len(self.data):
            raise ValueError('Truncated course array')
        return struct.unpack_from(f'<{count}I', self.data, start)

    def references(self):
        root = self.fields(self.root)

        def values(key, kind):
            if key not in root:
                return ()
            tag, pos = root[key]
            if tag != ARRAY:
                raise ValueError(f'Invalid {key}')
            return self.array(pos, kind)

        names = {self.name(i) for i in values('MapObjResList', STRING)}
        ids = set(values('MapObjIdList', INT))
        # The engine also looks up placed objects, even if a map's summary omitted one.
        for pos in values('Obj', DICT):
            ids.add(object_id(self.fields(pos)))
        return names, ids

    def definitions(self):
        result = {}
        for pos in self.array(self.root, DICT, MAX_OBJECTS):
            key = object_id(self.fields(pos))
            if key in result:
                raise ValueError(f'Duplicate object ID {key}')
            result[key] = pos
        return result

    def definition(self, pos, schema):
        """Decode a selected row without carrying offsets or paths from the mod into the game."""
        fields = self.fields(pos)
        if {k: t for k, (t, _) in fields.items() if k != 'ModelName'} != schema:
            raise ValueError('Incompatible objflow fields')
        for key, (kind, value) in fields.items():
            if key == 'ModelName' and kind != STRING:
                raise ValueError('Invalid object model name')
            if kind == STRING:
                value = self.name(value)
            elif kind == ARRAY:
                if key == 'ResName':
                    value = tuple(self.name(i) for i in self.array(value, STRING, 3))
                    if not value:
                        raise ValueError('Missing object resources')
                else:
                    value = self.array(value, INT, 14)
                    if len(value) != (14 if key in ('Item', 'ItemObj') else 5):
                        raise ValueError('Invalid object collision array')
            elif kind == DICT:
                value = self.fields(value)
                if {k: t for k, (t, _) in value.items()} != dict.fromkeys('XYZ', FLOAT):
                    raise ValueError('Invalid object collision size')
            elif kind not in (INT, FLOAT) and not (kind == BOOL and value < 2):
                raise ValueError('Invalid object field')
            fields[key] = kind, value
        return fields


def object_id(fields):
    kind, value = fields.get('ObjId', (None, 0))
    if kind != INT or not 0 < value <= 0xffff:
        raise ValueError('Invalid course object ID')
    return value


def extend(base, schema, rows, added):
    """Keep the original key table. Object IDs and strings are both searched in sorted order."""
    entries = {key: base.definition(pos, schema) for key, pos in rows.items()}
    entries.update(added)
    keys = {name: i for i, name in enumerate(base.keys)}
    names = set()
    for fields in entries.values():
        names.update(v for t, v in fields.values() if t == STRING)
        names.update(fields['ResName'][1])
    if len(names) > 16384:
        raise ValueError('Too many course objects')
    strings = {name: i for i, name in enumerate(sorted(names))}
    data = bytearray(base.data[:base.values])
    offsets, text = [8 + 4 * len(strings)], bytearray()
    for name in strings:
        text.extend(name.encode() + b'\0')
        offsets.append(offsets[0] + len(text))
    data.extend(struct.pack(f'<I{len(offsets)}I', len(strings) << 8 | STRINGS, *offsets))
    data.extend(text)
    data.extend(bytes(-len(data) % 4))

    def array(kind, values):
        pos = len(data)
        n = len(values)
        data.extend(struct.pack('<I', n << 8 | ARRAY))
        data.extend(bytes([kind]) * n + bytes(-n % 4))
        data.extend(struct.pack(f'<{n}I', *values))
        return pos

    def record(fields):
        if not fields.keys() <= keys.keys():
            raise ValueError('Unknown object field in game table')
        pos = len(data)
        data.extend(struct.pack('<I', len(fields) << 8 | DICT))
        data.extend(bytes(8 * len(fields)))
        for i, key in enumerate(sorted(fields, key=keys.get)):
            kind, value = fields[key]
            if kind == STRING:
                value = strings[value]
            elif kind == ARRAY:
                value = array(STRING, [strings[s] for s in value]) if key == 'ResName' else array(INT, value)
            elif kind == DICT:
                value = record(value)
            struct.pack_into('<II', data, pos + 4 + 8 * i, kind << 24 | keys[key], value)
        return pos

    root = array(DICT, [0] * len(entries))
    struct.pack_into('<I', data, base.word(4) - 4, root)
    pointers = len(data) - 4 * len(entries)
    for i, obj_id in enumerate(sorted(entries)):
        struct.pack_into('<I', data, pointers + i * 4, record(entries[obj_id]))
    return bytes(data)


def scenery_roots(source, folders):
    """A course can override individual files in the pack's shared scenery."""
    paths = ['MapObj', *(f'Course/{folder}/MapObj' for folder in folders)]
    return [root for path in paths if (root := catalog.safe(source, path, folder=True))]


def register(rom, tracks, files):
    """The game reads one object table at startup and lists MapObj folders before opening their files."""
    selected = {}
    for item in tracks:
        if item.source and item.object_ids:
            selected.setdefault(item.source, []).append(item)
    if not selected:
        return set()
    base = Byaml(rom / FLOW)
    stock = base.definitions()
    if not stock:
        raise ValueError('Empty game object table')
    schema = {k: t for k, (t, _) in base.fields(next(iter(stock.values()))).items() if k != 'ModelName'}
    if schema.get('MgrId') != INT or schema.get('ResName') != ARRAY:
        raise ValueError('Invalid game object table')
    added, groups = {}, set()
    for source, items in selected.items():
        pack = source.parent.name
        flow = None
        for item in items:
            for obj_id in item.object_ids:
                if obj_id in stock:
                    continue
                if flow is None:
                    path = catalog.safe(source, FLOW)
                    if not path:
                        raise ValueError(f'{pack} ({item.title}): missing {FLOW} for object {obj_id}')
                    flow = Byaml(path)
                    rows = flow.definitions()
                if obj_id not in rows:
                    raise ValueError(f'{pack} ({item.title}): missing object {obj_id}')
                fields = flow.definition(rows[obj_id], schema)
                if added.setdefault(obj_id, fields) != fields:
                    raise ValueError(f'{pack}: conflicting course object {obj_id}')
                if len(added) + len(stock) > MAX_OBJECTS:
                    raise ValueError('Too many course objects')
                for name in fields['ResName'][1]:
                    if catalog.safe(rom, 'MapObj/' + name, folder=True):
                        continue
                    if name not in item.shared or not any(catalog.safe(root, f'{name}/{name}.bfres')
                                                          for root in scenery_roots(source, item.slot.folders)):
                        raise ValueError(f'{pack} ({item.title}): missing model for {name}')
                    groups.add(name)
    if added:
        for obj_id, fields in added.items():
            manager = fields['MgrId'][1]
            if manager not in stock and manager not in added:
                raise ValueError(f'Object {obj_id} requires missing manager {manager}')
        files[FLOW] = extend(base, schema, stock, added)
    return groups
