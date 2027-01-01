"""Identify course replacements using the 4.0.1 cup table. Never mount their whole RomFS."""
import hashlib
import json
import mmap
import os
from pathlib import Path
import re
import shutil
import struct
import tempfile
from typing import NamedTuple

import course_objects
import ctgp_pack as ct
from storage import require_space
from variants import catalog, embedded, management


class Slot(NamedTuple):
    cup: int
    position: int
    folders: tuple
    label: int
    music: tuple
    picture: str

    @property
    def battle(self):
        return self.cup == 24

    @property
    def dlc(self):
        return 12 <= self.cup < 24


MANIFEST_LIMIT = 4 << 20
CUPS = ct.BASE_CUPS + ct.BCP_CUPS
SLOTS = {}
for c, (_, _, courses) in enumerate(CUPS):
    for i, (directory, label, music, *picture) in enumerate(courses):
        folders = directory if isinstance(directory, tuple) else (directory,)
        stems = music if isinstance(music, tuple) else (music,)
        key = 'Du_Animal' if len(folders) > 1 else folders[0]
        SLOTS[key] = Slot(c, i, folders, label, stems, picture[0] if picture else key)
BATTLE_MODES = ('balloon', 'bombhei', 'coin', 'keidoro', 'shine')
for i, key in enumerate(ct.COURSE_ORDER[67 - 16:75 - 16]):
    picture = 'Bu_BattleStudium' if key == 'Bu_BattleStadium' else key
    music = key.replace('Bu_', 'BWU_').upper()
    SLOTS[key] = Slot(24, i, (key,), 11401 + i, (music,), picture)
assert len(SLOTS) == 104


def names(source, rom, regions, keys):
    """Keep matching titles in a renamed cup. Ignore an unchanged language archive."""
    result = {}
    for lang in dict.fromkeys(regions):
        rel = f'UI/{lang}/message.sarc'
        path = catalog.safe(source, rel)
        base = catalog.safe(rom, rel) if path else None
        if not base:
            continue
        try:
            read, default = embedded.messages(path), embedded.messages(base)
        except embedded.INVALID:
            continue
        found = {}
        for key in keys:
            try:
                title = read(key).strip()
                if catalog.valid_label(title):
                    found[key] = title, default(key).strip()
            except embedded.INVALID:
                continue
        renamed = {k for k, (title, original) in found.items() if title != original}
        renamed.update(k for cup, _, slots in CUPS if cup in renamed for _, k, *_ in slots)
        for key, (title, _) in found.items():
            if key in renamed:
                result.setdefault(key, title)
        if len(result) == len(keys):
            break
    return result


def discover(source, rom, language):
    """Describe one installed mod, in cup order. UI-only and menu mods do not create courses."""
    course = catalog.safe(source, 'Course', folder=True)
    if not course:
        return []
    present = {}
    for key, slot in SLOTS.items():
        for folder in slot.folders:
            directory = catalog.safe(course, folder, folder=True)
            if not directory:
                continue
            maps = ['course_muunt.byaml']
            if slot.battle:
                maps.extend(f'{mode}_muunt.byaml' for mode in BATTLE_MODES)
            if any(catalog.safe(directory, f) for f in ['course_model.szs', 'course_kcl.szs', *maps]):
                present.setdefault(key, []).append(folder)
    if not present:
        return []
    display = embedded.game_names(rom, language)
    keys = {SLOTS[k].label for k in present}
    keys.update(CUPS[SLOTS[k].cup][0] for k in present if not SLOTS[k].battle)
    titles = names(source, rom, (embedded.region(language), 'USen', 'EUen'), keys)
    rows = []
    for key, folders in present.items():
        slot = SLOTS[key]
        refs, ids = set(), set()
        for folder in folders:
            modes = ('course', *BATTLE_MODES) if slot.battle else ('course',)
            for mode in modes:
                rel = f'Course/{folder}/{mode}_muunt.byaml'
                path = catalog.safe(source, rel) or catalog.safe(rom, rel)
                if path:
                    names_used, ids_used = course_objects.Byaml(path).references()
                    refs.update(names_used)
                    ids.update(ids_used)
        roots = course_objects.scenery_roots(source, folders)
        shared = sorted(n for n in refs if any(catalog.safe(root, n, folder=True) for root in roots))
        preview = f'UI/cmn/menu/ym_CoursePict_{slot.picture}_00^u.bntx'
        rows.append(dict(id=key, base=display(slot.label), name=titles.get(slot.label),
                         cup=None if slot.battle else titles.get(CUPS[slot.cup][0]),
                         dlc=slot.dlc, battle=slot.battle, folders=folders, objects=shared, object_ids=sorted(ids),
                         picture=bool(catalog.safe(source, preview))))
    return rows


class Track(NamedTuple):
    source: Path | None
    key: str
    title: str
    shared: tuple = ()
    object_ids: tuple = ()

    @property
    def slot(self):
        return SLOTS[self.key]


def assemble(packs, rom, language, dlc):
    """Respect authored cups, then put loose races into the first compatible group of four."""
    display = embedded.game_names(rom, language)
    cups, loose, arenas = [], [], []
    for source, name, choices in packs:
        rows = discover(source, rom, language)
        if not rows:
            raise ValueError(f'{name}: no compatible courses')
        by_cup = {}
        for row in rows:
            key = row['id']
            pref = choices.get(key, {})
            if pref.get('disabled') or (row['dlc'] and not dlc):
                continue
            slot = SLOTS[key]
            fallback = name if len(rows) == 1 else management.collection_label(name, row['base'])
            label = pref.get('label') or row['name'] or fallback
            course = Track(source, key, label, tuple(row['objects']), tuple(row['object_ids']))
            if slot.battle:
                for page in arenas:
                    if slot.position not in page:
                        break
                else:
                    page = {}
                    arenas.append(page)
                page[slot.position] = course
            else:
                by_cup.setdefault(slot.cup, []).append(course)
        # Group authored partial cups the same way in every launcher language.
        partial = {CUPS[n][0] for n, races in by_cup.items() if 1 < len(races) < 4}
        named = names(source, rom, ('USen', 'EUen', 'USes', 'EUpt'), partial) if partial else {}
        for number, races in by_cup.items():
            if len(races) == 4:
                cups.append(races)
            elif CUPS[number][0] in named:
                selected = {x.key: x for x in races}
                cups.append([selected.get(k) or Track(None, k, display(s.label))
                             for k, s in SLOTS.items() if s.cup == number])
            else:
                for race in races:
                    for group in loose:
                        if len(group) < 4 and all(r.key != race.key for r in group):
                            group.append(race)
                            break
                    else:
                        loose.append([race])
    for group in loose:
        # Fill real race IDs only. Empty or repeated slots are unsafe in Grand Prix.
        first = group[0]
        for key, slot in SLOTS.items():
            if len(group) == 4:
                break
            if slot.cup == first.slot.cup and all(key != r.key for r in group):
                group.append(Track(None, key, display(slot.label)))
        cups.append(group)
    return cups, arenas


def companion_streams(files, rom, source, alias, path):
    """Only a course-local bank can opt in to additional streams such as the starting grid."""
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as bank:
        entries = ct.music_directory(bank, compact=True)
        if len(entries) > 4096:
            raise ValueError('Too many course music entries')
        names = set()
        for entry in entries:
            meta, audio = struct.unpack_from('<II', bank, entry)
            if bank[audio:audio + 4] == b'FWAV':
                continue  # embedded sound
            name = ct.music_name(bank, entries.stop, meta)
            if name.startswith(b'BGM_'):
                if not re.fullmatch(rb'BGM_[A-Za-z0-9_-]{1,96}', name):
                    raise ValueError('Invalid course stream name')
                names.add(name.decode('ascii'))
    for name in sorted(names):
        rel = f'Audio/Resource/Stream/{name}.bfstm'
        if catalog.safe(rom, rel):
            continue  # leave stock events, including menu music, untouched
        stream = catalog.safe(source, rel)
        if not stream:
            raise ValueError(f'Missing course stream {name}.bfstm')
        files[f'CourseAssets/{alias}/{rel}'] = stream


def course_files(files, rom, item, folder, alias):
    """An isolated copy of a donor's file set with this mod's course changes applied."""
    base = rom / 'Course' / folder
    source = catalog.safe(item.source, f'Course/{folder}', folder=True) if item.source else None
    prefix = 'Course/' + alias + '/'
    if not catalog.normal(base, True):
        raise ValueError(f'Missing original course {folder}')
    for directory in (base, source):
        if directory is None:
            continue
        for path in sorted(directory.iterdir()):
            if directory == source and path.name == 'MapObj' and catalog.normal(path, True):
                continue  # resources() serves these on demand outside the eagerly loaded course folder.
            if not catalog.normal(path):
                raise ValueError(f'Invalid file in course {folder}')
            if directory == source and path.name == 'BGM.bars':
                companion_streams(files, rom, item.source, alias, path)
            if path.suffix.lower() in ('.szs', '.byaml', '.bgenv', '.ptcl', '.bin', '.bntx', '.barslist', '.bars'):
                files[prefix + path.name] = path
    modes = BATTLE_MODES if item.slot.battle else ()
    for filename in ('course_model.szs', 'course_kcl.szs', 'course_muunt.byaml', *(f'{m}_muunt.byaml' for m in modes)):
        if prefix + filename not in files:
            raise ValueError(f'Missing {folder}/{filename}')
    bank = files.get(f'{prefix}Course_{folder}.bars')
    if bank:
        files[f'{prefix}Course_{alias}.bars'] = bank
        shared = (b'Course_Du_Animal.bars',) if prefix + 'Course_Du_Animal.bars' in files else ()
        files[f'{prefix}Course_{alias}.barslist'] = ct.barslist(alias, shared=shared)
    elif prefix + 'Course.bars' in files:
        files[f'{prefix}Course_{alias}.barslist'] = ct.barslist(alias, False)


def resources(files, item, alias, streams, new_groups, season=0):
    """Keep redirected files outside Course/<alias>, which the game preloads recursively."""
    if not item.source:
        return
    roots = course_objects.scenery_roots(item.source, [item.slot.folders[season]])
    for name in item.shared:
        if not re.fullmatch(r'[a-zA-Z0-9_-]{1,96}', name):
            raise ValueError('Invalid scenery name')
        assets = {}
        for root in roots:
            directory = catalog.safe(root, name, folder=True)
            if directory:
                assets.update((path.name, path) for path in sorted(directory.iterdir()))
        for path in assets.values():
            if path.suffix.lower() in ('.bfres', '.kcl', '.bars', '.barslist', '.ptcl', '.byaml', '.bntx'):
                if not catalog.normal(path):
                    raise ValueError('Invalid scenery file')
                rel = f'MapObj/{name}/{path.name}'
                if name not in new_groups:
                    rel = f'CourseAssets/{alias}/{rel}'
                old = files.setdefault(rel, path)
                if old != path and catalog.sha(old) != catalog.sha(path):
                    raise ValueError(f'Conflicting course resource {rel}')
    for name in ('DL_ItemBell', 'DL_ItemRupee', 'ItemCoinB', 'TS_ItemGesoCoin'):
        rel = f'RaceCommon/Item/{name}/{name}.bfres'
        path = catalog.safe(item.source, rel)
        if path:
            files[f'CourseAssets/{alias}/{rel}'] = path
    if item.slot.music:
        for kind in ('N', 'F'):
            stem = f'pBGM_{item.slot.music[season]}_{kind}'
            path = catalog.safe(item.source, f'Audio/Resource/Stream/{stem}.bfstm')
            if path:
                files[f'Audio/Resource/Stream/{alias}_{kind}.bfstm'] = path
                streams.add(stem.encode())


CUP_TEXT = {
    'en': ('Modded Cup', 'This cup is unavailable.', 'This track is unavailable.'),
    'de': ('Mod-Cup', 'Dieser Cup ist nicht verfügbar.', 'Diese Strecke ist nicht verfügbar.'),
    'es': ('Copa modificada', 'Esta copa no está disponible.', 'Este circuito no está disponible.'),
    'fr': ('Coupe modifiée', 'Cette coupe est indisponible.', 'Ce circuit est indisponible.'),
    'it': ('Trofeo modificato', 'Questo trofeo non è disponibile.', 'Questa pista non è disponibile.'),
    'nl': ('Aangepaste beker', 'Deze beker is niet beschikbaar.', 'Dit circuit is niet beschikbaar.'),
    'pt': ('Taça modificada', 'Esta taça está indisponível.', 'Esta pista está indisponível.'),
    'ru': ('Кубок модов', 'Этот кубок недоступен.', 'Эта трасса недоступна.'),
    'ja': ('MODカップ', 'このカップはえらべません。', 'このコースはえらべません。'),
    'ko': ('모드 컵', '이 컵은 선택할 수 없습니다.', '이 코스는 선택할 수 없습니다.'),
    'CNzh': ('模组杯', '此奖杯赛不可用。', '此赛道不可用。'),
    'TWzh': ('模組盃', '此盃賽無法使用。', '此賽道無法使用。'),
}


def add_names(archive, values, intros):
    parsed = ct.sarc_read(archive)
    common = next(blob for key, _, _, blob, _ in parsed['files'] if key == 'Common.msbt')
    labels, texts = ct.msbt_read(common)
    intro = texts[labels['1501']] if '1501' in labels else ''
    added = dict(values)
    for label in intros:
        added[str(label + 100)] = ct._retag(intro, values[str(label)])
    return ct.sarc_write(parsed, {'Common.msbt': ct.msbt_add(common, added)})


NOTICE_LAYOUT_SHA = '7f06df0e38032fd420e18e17b8c4816c9103bf4445a8252659e71e3460b27e6d'


def notice_font(data):
    """Give only custom notices the game's CJK font. Desktop substitutes can lack these glyphs."""
    import camera_layout as layout
    from settings_layout import sections

    key = 'mn_Page_Dialog_Catalog.szs'
    menu = ct.sarc_read(data)
    source, = (b for k, _, _, b, _ in menu['files'] if k == key)
    archive = ct.sarc_read(ct.yaz0_decode(source))
    idx, = (i for i, row in enumerate(archive['files']) if row[3][:4] == b'FLYT')
    original = archive['files'][idx][3]
    if hashlib.sha256(original).hexdigest() != NOTICE_LAYOUT_SHA:
        raise ValueError('Unexpected 4.0.1 cup dialog')
    parts = [p for _, p in sections(original)]
    fonts, = (i for i, p in enumerate(parts) if p[:4] == b'fnl1')
    parts[fonts] = struct.pack('<4sIIII12s36s', b'fnl1', 68, 2, 8, 20, b'NX_std.fcpx', b'turbo_messageFontOutline_50.bffnt')
    i = layout._pane_index(parts, b'txt1', 'T_Text_00')
    text = bytearray(parts[i])
    text[8] &= ~1  # Hidden until the player confirms an unavailable cup or track.
    text[12:21] = b'T_Mods_00'
    struct.pack_into('<f', text, 48, 70)
    struct.pack_into('<H', text, 90, 1)
    struct.pack_into('<8sff', text, 104, b'\xff' * 8, 33.55, 41.8)
    parts.insert(i + 1, text)
    updated = ct.sarc_write(archive, {idx: layout._layout(original, parts)}, by_index=True)
    return ct.sarc_write(menu, {key: ct.yaz0_store(updated, int.from_bytes(source[8:12], 'big'))})


def texture(source, rel, *, picture=False):
    path = catalog.safe(source, rel) if source else None
    if not path or path.stat().st_size > (384 << 10 if picture else 4 << 20):
        return None
    try:
        data = path.read_bytes()
        if data[32:40] != b'NX  \x01\x00\x00\x00':
            return None
        (tex,) = ct.bntx_textures(data).values()
        fmt, w, h, mips, size, tile, offset = tex
        if not (0 < w <= 1024 and 0 < h <= 1024 and mips == 1 and tile <= 5 and
                0 < size <= len(data) - offset):
            return None
        # Both the race intro and the course menu consume this image directly.
        if (w, h) != ((304, 256) if picture else (210, 210)):
            return None
        if fmt not in (0xb01, 0xb06, 0x1c01, 0x1c06, 0x2001, 0x2006) and (picture or fmt not in (0x701, 0x801)):
            return None
        return path if size >= ct.texture_bytes(fmt, w, h, tile) else None
    except embedded.INVALID:
        return None


def routes(slot, alias):
    # The 4.0.1 builder maps all four seasons to one slot, writing Summer (52) last.
    for season, folder in enumerate(slot.folders):
        course = ct.COURSE_IDS[folder]
        suffix = f'_{course}' if course in (64, 65, 66) else ''
        yield folder, alias + suffix, season


MENU = 'UI/cmn/menu.sarc'
CUP_TEMPLATE = 'UI/cmn/race/ym_CupIconMushroom_130x130^h.bntx'


def modded_cup_icon(menu, template):
    """Fit the stock Grand Prix crest inside the two native medal rims."""
    outer, *_, buttons, _, slot = ct._cup_button(menu)
    (archive,) = [b for k, _, _, b, _ in outer['files'] if k == 'mn_ModeSlct_00.szs']
    inner = ct.sarc_read(ct.yaz0_decode(archive))
    (modes,) = [b for _, _, _, b, _ in inner['files'] if b[:4] == b'BNTX']
    crest = ct.bntx_textures(modes).get('ym_ModeIconGp_00^l')
    (race,) = ct.bntx_textures(template).values()
    if (not crest or crest[:6] != (0xb06, 186, 240, 1, 196608, 4) or
            slot[:6] != (0x701, 200, 200, 1, 114688, 4) or race[:6] != (0x701, 210, 210, 1, 114688, 4) or
            any(t[6] + t[4] > len(b) for t, b in ((crest, modes), (slot, buttons), (race, template)))):
        raise ValueError('Unexpected 4.0.1 cup artwork')
    # A half-width crest fits both coins without stretching or clipping its corners.
    shield = ct.rgba8_linear(modes[crest[6]:crest[6] + crest[4]], 186, 240, 16)
    canvas = bytearray(372 * 372 * 4)
    for y in range(240):
        at = ((66 + y) * 372 + 93) * 4
        canvas[at:at + 186 * 4] = shield[y * 186 * 4:(y + 1) * 186 * 4]

    def medal(source, texture):
        _, width, height, _, size, tile, start = texture
        original = bytearray(source[start:start + size])
        face = ct.icon_rgb565(canvas, 372, 372, size, 1 << tile, width, height)
        for y in range(height):
            for x in range(width):
                if (x + 0.5 - width / 2) ** 2 + (y + 0.5 - height / 2) ** 2 < (width * 0.36) ** 2:
                    p = ct._gob(x, y, width * 2, 2, 1 << tile)
                    original[p:p + 2] = face[p:p + 2]
        return bytes(original)

    return medal(buttons, slot), template[:race[6]] + medal(template, race) + template[race[6] + race[4]:]


def ctgp_files(pack):
    """Only the launcher's imported, additive CTGP overlay can precede other courses."""
    manifest = catalog.safe(pack, 'manifest.json')
    if not manifest:
        raise ValueError('Missing CTGP manifest')
    data = json.loads(manifest.read_bytes())
    if data.get('layout') != 'added' or data.get('cups_extra') != ct.cups_extra():
        raise ValueError('Expected the added CTGP layout')
    files = {}
    messages = {f'UI/{lang}/message.sarc' for lang in ct.LANGUAGES}
    for rel, record in data['files'].items():
        if ('\\' in rel or ':' in rel or Path(rel).as_posix() != rel or
                not (rel in (MENU, ct.CONSOLE_FILE, ct.BGM_BANK) or
                     rel.startswith(('Course/CTGP', 'UI/cmn/menu/ym_CoursePict_CTGP', 'Audio/Resource/Stream/CTGP')) or
                     rel in messages)):
            raise ValueError('Unexpected CTGP overlay path')
        path = catalog.safe(pack, 'romfs/' + rel)
        if not path or path.stat().st_size != record['bytes']:
            raise ValueError('Missing or changed CTGP file')
        # Combined packs redirect CTGP scenery through the same lookup as other extra courses.
        if rel.startswith('Course/CTGP') and ('/MapObj/' in rel or '/RaceCommon/Item/' in rel):
            rel = 'CourseAssets/' + rel.removeprefix('Course/')
        files[rel] = path
    return files


def arena_controls(data):
    """Use the game's standalone shoulder glyphs above the battle board."""
    import camera_layout as layout
    from settings_layout import pane, sections

    key = 'mn_BattleCourseSlct_00.szs'
    menu = ct.sarc_read(data)
    source = next(f[3] for f in menu['files'] if f[0] == key)
    archive = ct.sarc_read(ct.yaz0_decode(source))
    (idx,) = [i for i, row in enumerate(archive['files']) if row[3][:4] == b'FLYT']
    original = archive['files'][idx][3]
    parts = [s for _, s in sections(original)]
    at = layout._children_end(parts, layout._pane_index(parts, b'pan1', 'N_All_00'))
    for side, x in [('L', -566), ('R', 566)]:
        parts.insert(at, pane(b'prt1', f'L_{side}Btn_00', x, 318, f'cm_L_NXBtnIcon{side}_00', scale=0.9))
    updated = ct.sarc_write(archive, {idx: layout._layout(original, parts)}, by_index=True)
    return ct.sarc_write(menu, {key: ct.yaz0_store(updated, int.from_bytes(source[8:12], 'big'))})


def arena_entries(arenas):
    # One bit per original arena ID, in the same order as the runtime (67..74).
    if len(arenas) > 8:
        raise ValueError('At most eight extra battle pages are supported')
    for page, selected in enumerate(arenas):
        if not selected:
            raise ValueError('Empty battle page')
        for index, item in sorted(selected.items()):
            if not item.slot.battle or index != item.slot.position:
                raise ValueError('Invalid arena slot')
            n = page * 8 + index
            yield item, f'BA{n:03d}', 32000 + n


def add_picture(files, item, alias):
    rel = f'UI/cmn/menu/ym_CoursePict_{item.slot.picture}_00^u.bntx'
    picture = texture(item.source, rel, picture=True)
    if picture:
        files[f'UI/cmn/menu/ym_CoursePict_{alias}_00^u.bntx'] = picture


def plan(rom, cups, ctgp=None, arenas=()):
    """Create only the added paths and the menu deltas. A mod's global UI is never installed."""
    before = ct.CT_COUNT // 4 if ctgp else 0
    if (not cups and not arenas) or len(cups) > 48 - before:
        raise ValueError(f'Expected 1 to {48 - before} extra cups')
    files = ctgp_files(ctgp) if ctgp else {}
    selected = [t for cup in cups for t in cup]
    selected.extend(item for item, _, _ in arena_entries(arenas))
    new_groups = course_objects.register(rom, selected, files)
    values, intros, icons, extra = {}, [], [], []
    if ctgp:
        icons.extend(ct.packed_cup_icons(files.pop(MENU).read_bytes()))
        extra.append(ct.cups_extra())
    streams = set()
    template = texture(rom, CUP_TEMPLATE) if cups else None
    for i, entries in enumerate(cups):
        if len(entries) != 4 or len({t.key for t in entries}) != 4 or any(t.slot.battle for t in entries):
            raise ValueError('A cup needs four distinct race slots')
        first = next((t for t in entries if t.source), entries[0])
        cup_label = ct.ADDED_CUP_LABEL + before + i
        icon = 'ym_CupIcon' + CUPS[first.slot.cup][1]
        rel = f'UI/cmn/race/{icon}_130x130^h.bntx'
        art = texture(first.source, rel)
        if art and (original := catalog.safe(rom, rel)) and catalog.sha(art) == catalog.sha(original):
            art = None
        icons.append(art or template or f'{icon}^h')
        parts = []
        for j, item in enumerate(entries):
            n = i * 4 + j
            alias = f'TK{n:03d}'
            slot = item.slot
            for folder, target, season in routes(slot, alias):
                course_files(files, rom, item, folder, target)
                resources(files, item, target, streams, new_groups, season)
                if art or template:
                    # None marks the shared intro texture generated only on a cache miss.
                    files[f'CourseAssets/{target}/cup.bntx'] = art
                if target == alias:
                    base_id = ct.COURSE_IDS[folder]
            add_picture(files, item, alias)
            label = slot.label
            if item.source:
                # Every block of 100 course labels needs the next 100 for race intros.
                index = before * 4 + n
                label = ct.ADDED_COURSE_LABEL + index + 100 * (index // 100)
                values[str(label)] = item.title
                intros.append(label)
            parts.append(f'{base_id}:{label}:{alias}')
        extra.append(f'{cup_label}=' + ','.join(parts))
    for item, alias, label in arena_entries(arenas):
        course_files(files, rom, item, item.key, alias)
        resources(files, item, alias, streams, new_groups)
        add_picture(files, item, alias)
        values[str(label)] = item.title
        intros.append(label)
    if any(not catalog.valid_label(title) for title in values.values()):
        raise ValueError('Invalid course title')
    ct.omit_music_prefetch(ctgp / 'romfs' if ct.BGM_BANK in files else rom, files, streams)
    for lang in ct.LANGUAGES:
        rel = f'UI/{lang}/message.sarc'
        if (rom / rel).is_file():
            names = values.copy()
            if extra:
                title, cup, track = CUP_TEXT[lang if lang.endswith('zh') else lang[2:]]
                for i in range(len(cups)):
                    names[str(ct.ADDED_CUP_LABEL + before + i)] = title
                # The dialogs use 30500/1. Hovering an empty slot must clear the previous title.
                names.update({'30500': cup, '30501': track, '30502': ''})
            files[rel] = add_names(files.get(rel, rom / rel).read_bytes(), names, intros)
    return files, ';'.join(extra), icons


def stage(output, files, extra, receipt=None):
    """Build a fresh, private tree. Never write through an existing hard link."""
    require_space(output, (4 << 30) + sum(len(x) for x in files.values() if isinstance(x, bytes)))
    output.mkdir()
    for rel, src in files.items():
        dest = output / 'romfs' / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(src, bytes):
            with dest.open('xb') as writer:
                writer.write(src)
        else:
            try:
                os.link(src, dest)
            except OSError:
                require_space(output, (4 << 30) + src.stat().st_size)
                with src.open('rb') as reader, dest.open('xb') as writer:
                    shutil.copyfileobj(reader, writer)
                if receipt is not None:
                    receipt.setdefault('copies', {})[rel] = signature(dest)
    manifest = json.dumps(receipt or {'cups_extra': extra}).encode()
    if len(manifest) > MANIFEST_LIMIT:
        raise ValueError('Course cache manifest too large. Select fewer courses.')
    (output / 'manifest.json').write_bytes(manifest)


def signature(path):
    st = path.stat()
    return [st.st_size, st.st_mtime_ns, st.st_dev, st.st_ino]


def cache_hit(current, files, receipt):
    """Refuse to clean up an unrelated directory or anything containing a link."""
    if not current.exists() and not current.is_symlink():
        return False
    manifest = catalog.safe(current, 'manifest.json')
    if not manifest or manifest.stat().st_size > MANIFEST_LIMIT:
        raise ValueError('Unrecognized course cache')
    previous = json.loads(manifest.read_bytes())
    if not isinstance(previous, dict) or not isinstance(previous.get('files'), dict):
        raise ValueError('Unrecognized course cache')
    found = set()
    for base, dirs, names in os.walk(current):
        for d in dirs:
            if not catalog.normal(Path(base) / d, True):
                raise ValueError('Unexpected link in course cache')
        for name in names:
            p = Path(base) / name
            if p == manifest:
                continue
            if not catalog.normal(p) or current / 'romfs' not in p.parents:
                raise ValueError('Unexpected file in course cache')
            rel = p.relative_to(current / 'romfs').as_posix()
            if rel not in previous['files']:
                raise ValueError('Unexpected file in course cache')
            found.add(rel)
    copies = previous.pop('copies', {})
    menu_digest = previous.pop('menu_digest', None)
    cup_digest = previous.pop('cup_digest', None)
    if not isinstance(copies, dict) or previous != receipt or found != receipt['files'].keys():
        return False
    if catalog.sha(current / 'romfs' / MENU) != menu_digest:
        return False
    for rel, source in files.items():
        dest = current / 'romfs' / rel
        if source is None:
            if catalog.sha(dest) != cup_digest:
                return False
        elif isinstance(source, bytes):
            if dest.stat().st_size != len(source) or dest.read_bytes() != source:
                return False
        elif rel in copies:
            if signature(dest) != copies[rel]:
                return False
        elif not dest.samefile(source):
            return False
    return True


def prepare(local, rom, menu, language, dlc, markers, ctgp=None):
    mods = local / 'user-no-mii/mods'
    if not catalog.normal(mods.parent, True) or not catalog.normal(mods, True):
        raise ValueError('Invalid mods folder')
    packs, ids = [], {}
    for name, marker in markers.items():
        source = mods / name / 'romfs'
        title = marker.get('label') or name
        if not catalog.valid_label(title):
            title = title.encode('utf-16le')[:110].decode('utf-16le', 'ignore').strip() + '…'
        packs.append((source, title, marker['tracks']))
        ids[source] = marker.get('id', name).casefold()
    if len(set(ids.values())) != len(packs):
        raise ValueError('Duplicate course pack identifier')
    cups, arenas = assemble(packs, rom, language, dlc)
    if not cups and not arenas:
        return None
    files, extra, icons = plan(rom, cups, ctgp, arenas)
    if extra and (region := embedded.game_region(mods.parent)) in ('JPja', 'KRko', 'CNzh', 'TWzh'):
        rel = f'UI/{region}/menu.sarc'
        if archive := catalog.safe(rom, rel):
            files[rel] = notice_font(archive.read_bytes())
    # Record identity follows the ordered slots and map content, not display language or folder renames.
    layout = [(ids.get(t.source), t.key, catalog.sha(files[f'Course/{alias}/course_muunt.byaml']),
               catalog.sha(files[f'Course/{alias}/course_kcl.szs']))
              for i, t in enumerate(t for cup in cups for t in cup)
              for _, alias, _ in routes(t.slot, f'TK{i:03d}')]
    if ctgp:
        layout.extend(('ctgp', rel, catalog.sha(path)) for rel, path in sorted(files.items())
                      if rel.startswith('Course/CTGP') and rel.endswith(('/course_muunt.byaml', '/course_kcl.szs')))
    for item, alias, _ in arena_entries(arenas):
        layout.append((ids[item.source], item.key, alias, catalog.sha(files[f'Course/{alias}/course_kcl.szs']),
                       *(catalog.sha(files[f'Course/{alias}/{m}_muunt.byaml']) for m in ('course', *BATTLE_MODES))))
    masks = ''.join(f'{sum(1 << n for n in page):02x}' for page in arenas)
    result = dict(cups_extra=extra, arenas=masks, identity=hashlib.sha256(json.dumps(layout).encode()).hexdigest())
    receipt = dict(result, files={key: signature(v) if isinstance(v, Path) else None for key, v in files.items()})
    # Decoding the cup artwork accounts for most of a warm launch. Validate inputs and the output.
    receipt['files'][MENU] = [catalog.sha(p) if isinstance(p, Path) else
                              hashlib.sha256(p).hexdigest() if isinstance(p, bytes) else p
                              for p in (Path(__file__), Path(ct.__file__), menu, *icons)]
    cache = local / 'derived/tracks'
    for directory in (cache.parent, cache):
        directory.mkdir(exist_ok=True)
        if not catalog.normal(directory, True):
            raise ValueError('Invalid course cache folder')
    current = cache / 'current'
    if not cache_hit(current, files, receipt):
        data = menu.read_bytes()
        template = rom / CUP_TEMPLATE
        if template in icons:
            button, intro = modded_cup_icon(data, template.read_bytes())
            first = icons.index(template)
            icons = [f'ym_CupIconCT{first:02d}^h' if icon == template else icon for icon in icons]
            icons[first] = button
            files = {k: intro if v is None else v for k, v in files.items()}
            receipt['cup_digest'] = hashlib.sha256(intro).hexdigest()
        if icons:
            data = ct.cup_select_add_icons(data, icons, places=(len(icons) + 11) // 12 * 12)
        files[MENU] = arena_controls(data) if arenas else data
        receipt['menu_digest'] = hashlib.sha256(files[MENU]).hexdigest()
        with tempfile.TemporaryDirectory(dir=cache) as work:
            staging, previous = Path(work) / 'next', Path(work) / 'previous'
            stage(staging, files, extra, receipt)
            if current.exists():
                current.rename(previous)
            try:
                staging.rename(current)
            except OSError:
                if previous.exists():
                    previous.rename(current)
                raise
    return result
