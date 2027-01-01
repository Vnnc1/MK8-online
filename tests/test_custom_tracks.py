"""Course discovery and add-on routing. All fixtures are synthetic."""
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'toolchain'), str(ROOT / 'tests')]
from test_ctgp_pack import bntx, msbt, sarc, unnamed_sarc
from test_settings_layout import page_layout
import camera_layout
import course_objects
from settings_layout import pane, sections
import custom_tracks as tracks
from variant_catalog import read_marker


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(data)
    return path


def table(strings):
    header = 8 + len(strings) * 4
    data, offsets = b'', [header]
    for text in strings:
        data += text.encode() + b'\0'
        offsets.append(header + len(data))
    return struct.pack(f'<I{len(offsets)}I', 0xc2 | len(strings) << 8, *offsets) + data


def map_data(*objects):
    keys, values = table(['MapObjResList']), table(objects)
    root = 20 + len(keys) + len(values)
    types = b'\xa0' * len(objects) + bytes(-len(objects) % 4)
    return (struct.pack('<4s4I', b'YB\1\0', 20, 20 + len(keys), 0, root) + keys + values
            + struct.pack('<4I', 0x1c1, 0xc0000000, root + 12, 0xc0 | len(objects) << 8)
            + types + b''.join(struct.pack('<I', i) for i in range(len(objects))))


def course_bank(*names):
    # Stream-only BARS files keep the original bank size and prefetch offsets.
    end = 16 + len(names) * 12
    directory = bytearray(b'BARS' + struct.pack('<IHHI', 4096, 0xfeff, 0x0101, len(names)) + bytes(4 * len(names)))
    metadata = bytearray()
    for name in names:
        directory.extend(struct.pack('<II', end + len(metadata), 2048))
        strings = b'STRG' + struct.pack('<I', len(name) + 1) + name + b'\0'
        metadata.extend(b'AMTA\xff\xfe\x00\x04' + struct.pack('<IIIII', 28 + len(strings), 0, 0, 0, 28) + strings)
    return directory + metadata


def object_map(name, obj_id, summary=None):
    keys = table(['MapObjIdList', 'MapObjResList', 'Obj', 'ObjId'])
    values = table([name])
    root = 20 + len(keys) + len(values)
    return (struct.pack('<4s4I', b'YB\1\0', 20, 20 + len(keys), 0, root) + keys + values
            + struct.pack('<7I', 0x3c1, 0xc0000000, root + 28, 0xc0000001, root + 40, 0xc0000002, root + 52)
            + struct.pack('<9I', 0x1c0, 0xd1, obj_id if summary is None else summary,
                          0x1c0, 0xa0, 0, 0x1c0, 0xc1, root + 64)
            + struct.pack('<3I', 0x1c1, 0xd1000003, obj_id))


def flow_data(*rows, manager=None):
    keys = table(['ColSize', 'Kart', 'Label', 'MgrId', 'ObjId', 'ResName', 'X', 'Y', 'Z'])
    values = table([name for _, name in rows])
    root = 20 + len(keys) + len(values)
    data = bytearray(struct.pack('<4s4I', b'YB\1\0', 20, 20 + len(keys), 0, root) + keys + values)
    data += struct.pack('<I', len(rows) << 8 | 0xc0) + b'\xc1' * len(rows) + bytes(-len(rows) % 4)
    pointers = len(data)
    data += bytes(4 * len(rows))
    for i, (obj_id, _) in enumerate(rows):
        struct.pack_into('<I', data, pointers + 4 * i, len(data))
        size = len(data) + 52
        data += struct.pack('<13I', 0x6c1, 0xc1000000, size, 0xc0000001, size + 28, 0xa0000002, i,
                            0xd1000003, manager if manager is not None else obj_id,
                            0xd1000004, obj_id, 0xc0000005, size + 60)
        data += struct.pack('<IIfIfIf', 0x3c1, 0xd2000006, 0.5, 0xd2000007, 1.0, 0xd2000008, -2.0)
        data += struct.pack('<I5B3x5i', 0x5c0, *([0xd1] * 5), -1, 1, 2, 3, 4)
        data += struct.pack('<3I', 0x1c0, 0xa0, i)
    return data


class TrackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.local = Path(tmp.name)
        self.rom = self.local / 'game'
        self.mods = self.local / 'user-no-mii/mods'
        self.source = self.mods / 'Test Pack/romfs'
        self.labels = {str(s.label): 'Base ' + k for k, s in tracks.SLOTS.items()}
        self.labels.update({str(key): 'Base cup ' + icon for key, icon, _ in tracks.CUPS})
        self.labels['1501'] = 'Intro'
        self.messages(self.rom, self.labels)

    def messages(self, root, labels):
        return write(root / 'UI/USen/message.sarc', sarc({'Common.msbt': msbt(labels)}))

    def discover(self):
        return tracks.discover(self.source, self.rom, 'en')

    def test_title_art_or_an_unsupported_folder_is_not_a_course(self):
        self.messages(self.source, {'1401': 'Replacement'})
        for k in ('Gu_Menu', 'Fake', 'CT_01'):
            write(self.source / 'Course' / k / 'course_model.szs', b'model')
        write(self.source / 'Course/Gu_FirstCircuit/course_maptexture.bntx', b'map')
        self.assertEqual(self.discover(), [])

    def test_seasons_dlc_battle_and_named_slot_order(self):
        for key in reversed(list(tracks.SLOTS)):
            s = tracks.SLOTS[key]
            for folder in s.folders:
                write(self.source / 'Course' / folder / 'course_model.szs', b'model')
        write(self.source / 'UI/cmn/menu/ym_CoursePict_Bu_BattleStudium_00^u.bntx', b'art')
        self.messages(self.source, {'11720': 'Forest', '11605': 'Nature', '11406': 'Arena'})
        rows = self.discover()
        self.assertEqual(len(rows), 104)
        self.assertEqual(len(rows[43]['folders']), 4)
        self.assertEqual(sum(r['dlc'] for r in rows), 48)
        self.assertEqual(sum(r['battle'] for r in rows), 8)
        self.assertEqual((rows[67]['id'], rows[67]['name'], rows[67]['cup']), ('Cnsw_62', 'Forest', 'Nature'))
        self.assertEqual((rows[101]['name'], rows[101]['picture']), ('Arena', True))

    def test_only_resources_referenced_by_this_map(self):
        for key in ['Cloud', 'Ocean', 'Unused']:
            write(self.source / 'MapObj' / key / 'tree.bfres', b'model')
        write(self.source / 'Course/Gu_FirstCircuit/course_muunt.byaml', map_data('Ocean', 'BaseAsset'))
        write(self.source / 'Course/Gu_WaterPark/course_model.szs', b'model')
        write(self.rom / 'Course/Gu_WaterPark/course_muunt.byaml', map_data('Cloud'))
        self.messages(self.source, {'1301': 'Cup A', '1401': 'New', '1402': self.labels['1402']})
        rows = self.discover()
        self.assertEqual([r['objects'] for r in rows], [['Ocean'], ['Cloud']])
        self.assertEqual([r['name'] for r in rows], ['New', self.labels['1402']])
        self.assertEqual([r['cup'] for r in rows], ['Cup A', 'Cup A'])

    def test_course_specific_objects_use_the_shared_asset_route_with_local_precedence(self):
        self.cup()
        course = self.source / 'Course/Gu_FirstCircuit'
        write(course / 'course_muunt.byaml', map_data('Cloud'))
        write(self.source / 'Course/Gu_WaterPark/course_muunt.byaml', map_data('Cloud'))
        common = write(self.source / 'MapObj/Cloud/Sky.bfres', b'shared')
        collision = write(self.source / 'MapObj/Cloud/Sky.kcl', b'collision')
        local = write(course / 'MapObj/Cloud/Sky.bfres', b'local')
        sound = write(course / 'MapObj/Cloud/Sky.bars', b'sound')
        write(course / 'MapObj/Other/Z.bfres', b'unused')
        write(course / 'MapObj/Cloud/other.txt', b'unrelated')
        packs = [(self.source, 'One', {})]
        cups, _ = tracks.assemble(packs, self.rom, 'en', False)
        files, _ = self.plan(cups)
        self.assertEqual({k: v for k, v in files.items() if 'MapObj/' in k}, {
            'CourseAssets/TK000/MapObj/Cloud/Sky.bfres': local,
            'CourseAssets/TK000/MapObj/Cloud/Sky.kcl': collision,
            'CourseAssets/TK000/MapObj/Cloud/Sky.bars': sound,
            'CourseAssets/TK001/MapObj/Cloud/Sky.bfres': common,
            'CourseAssets/TK001/MapObj/Cloud/Sky.kcl': collision,
        })
        write(course / 'Other/Unexpected.bfres', b'invalid')
        with self.assertRaisesRegex(ValueError, 'Invalid file in course'):
            self.plan(cups)

    def test_course_specific_objects_can_supply_a_new_model(self):
        self.cup()
        write(self.rom / 'Data/objflow.byaml', flow_data((1003, 'Base')))
        write(self.source / 'Data/objflow.byaml', flow_data((140, 'Ramp')))
        course = self.source / 'Course/Gu_FirstCircuit'
        write(course / 'course_muunt.byaml', object_map('Ramp', 140))
        model = write(course / 'MapObj/Ramp/Ramp.bfres', b'local')
        self.assertEqual(self.discover()[0]['objects'], ['Ramp'])
        cups, _ = tracks.assemble([(self.source, 'One', {})], self.rom, 'en', False)
        files, _ = self.plan(cups)
        self.assertEqual(files['MapObj/Ramp/Ramp.bfres'], model)
        self.assertFalse(any(k.startswith('Course/') and '/MapObj/' in k for k in files))

    def test_malformed_optional_names_and_invalid_maps(self):
        path = write(self.source / 'Course/Gu_FirstCircuit/course_muunt.byaml', map_data('Object'))
        write(self.source / 'UI/USen/message.sarc', b'broken')
        self.assertIsNone(self.discover()[0]['name'])
        for bad in (b'bad', map_data('Object')[:-1], map_data('../escape'), map_data('a\\b'),
                    map_data('Object')[:16] + b'\xff' * 4):
            path.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.discover()

    def test_add_only_selected_object_definitions_without_replacing_stock(self):
        self.cup()
        stock = write(self.rom / 'Data/objflow.byaml', flow_data((1003, 'ZBase')))
        write(self.source / 'Data/objflow.byaml', flow_data((140, 'Ramp'), (141, 'Unused'), (1003, 'Changed')))
        write(self.source / 'Course/Gu_WaterPark/course_muunt.byaml', object_map('Ramp', 140))
        write(self.source / 'Course/Gu_Cake/course_muunt.byaml', object_map('Unused', 141))
        model = write(self.source / 'MapObj/Ramp/Ramp.bfres', b'model')
        hitbox = write(self.source / 'MapObj/Ramp/Ramp.kcl', b'collision')
        write(self.source / 'MapObj/Unused/Unused.bfres', b'unused')
        packs = [(self.source, 'One', {'Gu_Cake': {'disabled': True}})]
        cups, _ = tracks.assemble(packs, self.rom, 'en', False)
        files, _ = self.plan(cups)
        self.assertEqual(files['MapObj/Ramp/Ramp.bfres'], model)
        self.assertEqual(files['MapObj/Ramp/Ramp.kcl'], hitbox)
        self.assertFalse(any('Unused' in name or name.endswith('/MapObj/Ramp/Ramp.bfres') for name in files))
        self.assertEqual(stock.read_bytes(), flow_data((1003, 'ZBase')))
        result = write(self.local / 'merged.byaml', files['Data/objflow.byaml'])
        table = course_objects.Byaml(result)
        rows = table.definitions()
        self.assertEqual(list(rows), [140, 1003])
        self.assertEqual(table.root % 4, 0)
        self.assertLess(table.root, min(rows.values()))
        self.assertEqual(table.count(table.values, course_objects.STRINGS), 2)
        self.assertEqual([table.name(i) for i in range(2)], ['Ramp', 'ZBase'])
        for i, pos in enumerate(rows.values()):
            fields = table.fields(pos)
            self.assertEqual(fields['Label'], (course_objects.STRING, i))
            self.assertEqual(table.array(fields['ResName'][1], course_objects.STRING), (i,))
            self.assertEqual(table.fields(fields['ColSize'][1])['Z'], (course_objects.FLOAT, 0xc0000000))
            self.assertEqual(table.array(fields['Kart'][1], course_objects.INT), (0xffffffff, 1, 2, 3, 4))

    def test_placed_object_missing_from_summary_and_unmodified_stock_only_pack(self):
        self.cup()
        write(self.rom / 'Data/objflow.byaml', flow_data((1003, 'Base')))
        path = write(self.source / 'Course/Gu_WaterPark/course_muunt.byaml', object_map('Base', 1003))
        packs = [(self.source, 'One', {})]
        files, _ = self.plan(tracks.assemble(packs, self.rom, 'en', False)[0])
        self.assertNotIn('Data/objflow.byaml', files)
        path.write_bytes(object_map('Ramp', 140, summary=1003))
        cups, _ = tracks.assemble(packs, self.rom, 'en', False)
        with self.assertRaisesRegex(ValueError, '140'):
            self.plan(cups)

    def test_missing_invalid_and_conflicting_object_definitions_stop_before_launch(self):
        self.cup()
        write(self.rom / 'Data/objflow.byaml', flow_data((1003, 'Base')))
        write(self.source / 'Course/Gu_WaterPark/course_muunt.byaml', object_map('Ramp', 140))
        write(self.source / 'MapObj/Ramp/Ramp.bfres', b'ramp')
        packs = [(self.source, 'One', {})]

        def plan():
            return self.plan(tracks.assemble(packs, self.rom, 'en', False)[0])[0]

        with self.assertRaisesRegex(ValueError, '140'):
            plan()
        for data in (b'broken', flow_data((140, 'Ramp'))[:-1], flow_data((140, '../outside')),
                     flow_data((140, 'Ramp'), (140, 'Other')), flow_data((141, 'Other')),
                     flow_data((140, 'Ramp'), manager=999), flow_data((140, 'Missing'))):
            write(self.source / 'Data/objflow.byaml', data)
            with self.assertRaises(ValueError):
                plan()
        write(self.source / 'Data/objflow.byaml', flow_data((140, 'Ramp')))
        other = self.mods / 'Other/romfs'
        write(other / 'Course/Gu_FirstCircuit/course_muunt.byaml', object_map('Platform', 140))
        write(other / 'MapObj/Platform/Platform.bfres', b'platform')
        write(other / 'Data/objflow.byaml', flow_data((140, 'Platform')))
        packs.append((other, 'Two', {}))
        with self.assertRaisesRegex(ValueError, '140'):
            plan()
        write(other / 'Course/Gu_FirstCircuit/course_muunt.byaml', object_map('Platform', 142))
        write(other / 'Data/objflow.byaml', flow_data((142, 'Platform')))
        result = write(self.local / 'mixed.byaml', plan()['Data/objflow.byaml'])
        self.assertEqual(list(course_objects.Byaml(result).definitions()), [140, 142, 1003])
        write(other / 'Course/Gu_FirstCircuit/course_muunt.byaml', object_map('Ramp', 140))
        write(other / 'Data/objflow.byaml', flow_data((140, 'Ramp')))
        path = write(other / 'MapObj/Ramp/Ramp.bfres', b'ramp')
        self.assertIn('MapObj/Ramp/Ramp.bfres', plan())
        path.write_bytes(b'different')
        with self.assertRaisesRegex(ValueError, 'Conflicting course resource'):
            plan()

    def test_ignore_outside_symlinks(self):
        write(self.local / 'outside/Gu_FirstCircuit/course_model.szs', b'model')
        self.source.mkdir(parents=True)
        try:
            (self.source / 'Course').symlink_to(self.local / 'outside', target_is_directory=True)
        except OSError:
            self.skipTest('symlinks unavailable')
        self.assertEqual(self.discover(), [])

    def cup(self, number=0):
        entries = []
        for k, slot in tracks.SLOTS.items():
            if slot.cup != number:
                continue
            for folder in slot.folders:
                base = self.rom / 'Course' / folder
                for resource in ('course_model.szs', 'course_kcl.szs', 'Course.bars', f'Course_{folder}.bars'):
                    write(base / resource, b'original')
                write(base / 'course_muunt.byaml', map_data('Cloud'))
            entries.append(tracks.Track(self.source, k, 'New ' + str(slot.position)))
        return entries

    def plan(self, cups):
        files, extra, icons = tracks.plan(self.rom, cups)
        self.assertEqual(len(icons), len(cups))
        return files, extra

    def test_course_bank_resolves_only_its_own_extra_streams(self):
        cup = self.cup()
        stream = Path('Audio/Resource/Stream')
        write(self.rom / stream / 'BGM_MENU.bfstm', b'stock')
        write(self.source / stream / 'BGM_MENU.bfstm', b'global replacement')
        write(self.source / stream / 'BGM_OTHER.bfstm', b'unrelated')
        intro = write(self.source / stream / 'BGM_INTRO.bfstm', b'intro')
        primary = write(self.source / stream / 'pBGM_WU_FIRST_CIRCUIT_N.bfstm', b'normal')
        data = course_bank(b'BGM_INTRO', b'BGM_MENU', b'BGM_INTRO', b'pBGM_WU_FIRST_CIRCUIT_N')
        bank = write(self.source / 'Course/Gu_FirstCircuit/BGM.bars', data)
        files, _ = self.plan([cup])
        self.assertEqual({k: v for k, v in files.items() if k.endswith('.bfstm')}, {
            'CourseAssets/TK000/Audio/Resource/Stream/BGM_INTRO.bfstm': intro,
            'Audio/Resource/Stream/TK000_N.bfstm': primary,
        })
        self.assertEqual(files['Course/TK000/BGM.bars'].read_bytes(), data)
        intro.unlink()
        with self.assertRaisesRegex(ValueError, 'BGM_INTRO'):
            self.plan([cup])
        for bad in (data[:-10], b'BARS', course_bank(b'BGM_bad/../BGM_MENU')):
            bank.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.plan([cup])

    def test_original_and_extra_coexist_and_unrelated_assets_stay_out(self):
        cup = self.cup(4)
        original = self.rom / 'Course/Gwii_MooMooMeadows/course_model.szs'
        custom = write(self.source / 'Course/Gwii_MooMooMeadows/course_model.szs', b'custom')
        write(self.source / 'UI/cmn/menu.sarc', b'incompatible')
        write(self.source / 'UI/cmn/common.sarc', b'ignored')
        write(self.source / 'Kart/Wing/test.szs', b'ignored')
        files, extra = self.plan([cup])
        self.assertEqual(extra, '30000=33:31000:TK000,38:31001:TK001,36:31002:TK002,35:31003:TK003')
        output = self.local / 'new'
        tracks.stage(output, files, extra)
        tree = output / 'romfs'
        self.assertEqual((tree / 'Course/TK000/course_model.szs').read_bytes(), b'custom')
        self.assertEqual((tree / 'Course/TK000/course_kcl.szs').read_bytes(), b'original')
        self.assertEqual((tree / 'Course/TK000/Course_TK000.bars').read_bytes(), b'original')
        self.assertFalse((tree / 'UI/cmn/menu.sarc').exists())
        for key in ['Course/Gwii_MooMooMeadows', 'Kart', 'UI/cmn/common.sarc']:
            self.assertFalse((tree / key).exists())
        display = tracks.embedded.messages(tree / 'UI/USen/message.sarc')
        self.assertEqual([display(j) for j in [1441, 30000, 31000, 31100]],
                         [self.labels['1441'], 'Modded Cup', 'New 0', 'New 0'])
        with self.assertRaises(FileExistsError):
            tracks.stage(output, files, extra)
        self.assertEqual(original.read_bytes(), b'original')
        self.assertEqual(custom.read_bytes(), b'custom')

    def test_partial_cup_keeps_original_labels_for_fillers(self):
        races = self.cup(4)
        write(self.source / 'Course/Gwii_MooMooMeadows/course_model.szs', b'custom')
        cups, _ = tracks.assemble([(self.source, 'Mountain', {})], self.rom, 'en', False)
        self.assertEqual([r.key for r in cups[0]], [r.key for r in races])
        _, spec = self.plan(cups)
        self.assertEqual(spec, '30000=33:31000:TK000,38:1442:TK001,36:1443:TK002,35:1445:TK003')

    def test_refuse_duplicate_slots_missing_assets_and_unsafe_titles(self):
        cup = self.cup()
        for bad in [[], cup[:2], [cup[0]] * 4, [cup[0]._replace(title='bad\0name'), *cup[1:]]]:
            with self.assertRaises(ValueError):
                self.plan([bad])
        (self.rom / 'Course/Gu_FirstCircuit/course_kcl.szs').unlink()
        with self.assertRaisesRegex(ValueError, 'course_kcl'):
            self.plan([cup])

    def test_optional_thumbnail_requires_a_bounded_single_course_texture(self):
        path = write(self.source / 'pic.bntx', b'garbage')
        image = lambda: tracks.texture(self.source, 'pic.bntx', picture=True)
        self.assertIsNone(image())
        tex = (0x2006, 304, 256, 3, bytes(304 * 256))
        path.write_bytes(bntx({'pic': tex}))
        self.assertEqual(image(), path)
        for data in (bntx({'pic': tex, 'more': tex}), bntx({'pic': (*tex[:3], 32, tex[4])}),
                     bntx({'pic': tex})[:-8], bntx({'pic': (0xb06, 8192, 1, 0, b'')})):
            path.write_bytes(data)
            self.assertIsNone(image())

    def test_files_only_redirect_during_this_courses_load(self):
        cup = self.cup()
        cup[0] = cup[0]._replace(shared=('Cloud',))
        sky = write(self.source / 'MapObj/Cloud/Sky.bfres', b'FRES')
        write(self.source / 'MapObj/Other/Other.bfres', b'FRES')
        write(self.source / 'MapObj/Cloud/config.json', b'{}')
        coin = write(self.source / 'RaceCommon/Item/ItemCoinB/ItemCoinB.bfres', b'coin')
        stream = write(self.source / f'Audio/Resource/Stream/pBGM_{cup[0].slot.music[0]}_N.bfstm', b'FSTM')
        files, _ = self.plan([cup])
        self.assertEqual({k: v for k, v in files.items() if 'MapObj/' in k or 'Stream/' in k},
                         {'CourseAssets/TK000/MapObj/Cloud/Sky.bfres': sky, 'Audio/Resource/Stream/TK000_N.bfstm': stream})
        self.assertEqual(files['CourseAssets/TK000/RaceCommon/Item/ItemCoinB/ItemCoinB.bfres'], coin)
        self.assertFalse(any(p.startswith('Course/') and p.count('/') > 2 for p in files))
        cup[0] = cup[0]._replace(shared=('../outside',))
        with self.assertRaisesRegex(ValueError, 'scenery'):
            self.plan([cup])

    def test_multiple_singles_with_shared_donor_keep_separate_cups_and_stock_fillers(self):
        self.cup()
        packs = []
        for name, key in [('One', 'Gu_FirstCircuit'), ('Two', 'Gu_FirstCircuit'), ('Three', 'Gu_WaterPark')]:
            source = self.mods / name / 'romfs'
            write(source / 'Course' / key / 'course_model.szs', b'model')
            packs.append((source, name, {}))
        cups, arenas = tracks.assemble(packs, self.rom, 'en', False)
        self.assertFalse(arenas)
        self.assertEqual([[r.title for r in cup if r.source] for cup in cups], [['One', 'Three'], ['Two']])
        for group in cups:
            self.assertEqual(len({r.key for r in group}), 4)
            self.assertTrue(all(not r.slot.dlc for r in group))
        for lang in tracks.ct.LANGUAGES:
            write(self.rom / f'UI/{lang}/message.sarc', sarc({'Common.msbt': msbt(self.labels)}))
        files, _ = self.plan(cups)
        for lang in tracks.ct.LANGUAGES:
            common, = tracks.ct.sarc_read(files[f'UI/{lang}/message.sarc'])['files']
            labels, texts = tracks.ct.msbt_read(common[3])
            title, second, cup, track, empty = [texts[labels[n]] for n in ('30000', '30001', '30500', '30501', '30502')]
            self.assertEqual(title, second)
            self.assertTrue(title.strip('\0') and '+' not in title)
            self.assertEqual(empty, '\0')
            period = '。\0' if lang.endswith(('ja', 'zh')) else '.\0'
            self.assertTrue(cup.endswith(period) and track.endswith(period))
            self.assertEqual(texts[labels['1301']], self.labels['1301'] + '\0')

    def test_arena_only_adds_pages_without_changing_any_race_cup(self):
        self.cup(24)
        key = 'Bu_BattleStadium'
        original = self.rom / 'Course' / key
        for mode in tracks.BATTLE_MODES:
            write(original / f'{mode}_muunt.byaml', map_data('Base'))
        write(self.source / 'Course' / key / 'course_muunt.byaml', map_data('Castle'))
        write(self.source / 'Course' / key / 'shine_muunt.byaml', map_data('Tower'))
        for obj in ('Castle', 'Tower'):
            write(self.source / 'MapObj' / obj / 'model.bfres', b'custom')
        other = self.mods / 'Second/romfs'
        write(other / 'Course' / key / 'course_model.szs', b'alt')
        packs = [(self.source, 'First', {}), (other, 'Second', {})]
        cups, arenas = tracks.assemble(packs, self.rom, 'en', False)
        self.assertEqual(cups, [])
        self.assertEqual([list(page) for page in arenas], [[5], [5]])
        self.assertEqual(arenas[0][5].shared, ('Castle', 'Tower'))
        files, spec, icons = tracks.plan(self.rom, cups, arenas=arenas)
        self.assertEqual((spec, icons), ('', []))
        self.assertEqual(files['Course/BA005/coin_muunt.byaml'], original / 'coin_muunt.byaml')
        self.assertIn('CourseAssets/BA005/MapObj/Tower/model.bfres', files)
        self.assertNotIn('Course/BA005/MapObj/Tower/model.bfres', files)
        self.assertEqual(files['Course/BA013/course_model.szs'].read_bytes(), b'alt')
        self.assertFalse(any(k.startswith('Course/Bu_') for k in files))
        with self.assertRaisesRegex(ValueError, 'eight'):
            tracks.plan(self.rom, [], arenas=arenas * 5)

        board = camera_layout._layout(page_layout(), [pane(b'pan1', 'N_All_00'), camera_layout.BEGIN, camera_layout.END])
        board_key = 'mn_BattleCourseSlct_00.szs'
        data = sarc({board_key: tracks.ct.yaz0_store(sarc({'layout': board})), 'other': b'unrelated'})
        menu = write(self.rom / tracks.MENU, data)
        markers = {'Test Pack': {'tracks': {}}, 'Second': {'tracks': {}}}
        result = tracks.prepare(self.local, self.rom, menu, 'en', False, markers)
        self.assertEqual((result['cups_extra'], result['arenas']), ('', '2020'))
        markers['Second']['tracks'][key] = {'disabled': True}
        single = tracks.prepare(self.local, self.rom, menu, 'en', False, markers)
        self.assertEqual(single['arenas'], '20')
        self.assertNotEqual(result['identity'], single['identity'])
        root = self.local / 'derived/tracks/current/romfs'
        display = tracks.embedded.messages(root / 'UI/USen/message.sarc')
        self.assertEqual(display(32005), 'Test Pack')
        self.assertEqual(display(11406), self.labels['11406'])
        updated = {f[0]: f[3] for f in tracks.ct.sarc_read((root / tracks.MENU).read_bytes())['files']}
        self.assertEqual(updated['other'], b'unrelated')
        joined = tracks.ct.sarc_read(tracks.ct.yaz0_decode(updated[board_key]))['files'][0][3]
        refs = [p[96:].rstrip(b'\0') for _, p in sections(joined) if p[:4] == b'prt1']
        self.assertCountEqual(refs, [b'cm_L_NXBtnIconL_00', b'cm_L_NXBtnIconR_00'])
        self.assertEqual(menu.read_bytes(), data)
        (original / 'coin_muunt.byaml').unlink()
        with self.assertRaisesRegex(ValueError, 'coin_muunt'):
            tracks.plan(self.rom, [], arenas=arenas)

    def test_marker_is_exclusive_and_checks_preferences(self):
        file = write(self.source / 'Course/Gu_Cake/course_model.szs', b'food')
        marker = write(self.source.parent / 'variant.json', b'{"tracks":{}}')
        with self.assertRaises(ValueError):
            read_marker(self.mods, 'Test Pack')
        self.assertEqual(read_marker(self.mods, 'Test Pack', True)['tracks'], {})
        for bad in (b'{"tracks":{"Gu_Cake":{"label":""}}}', b'{"tracks":{"../file":{}}}',
                    b'{"tracks":{},"target":"X"}', b'{"tracks":[]}'):
            marker.write_bytes(bad)
            with self.assertRaises(ValueError):
                read_marker(self.mods, 'Test Pack', True)
        self.assertTrue(file.exists())

    def test_partial_cup_save_is_independent_of_translation(self):
        races = self.cup()
        for item in races[1:3]:
            write(self.source / 'Course' / item.key / 'course_model.szs', b'custom')
        write(self.rom / 'UI/USes/message.sarc', sarc({'Common.msbt': msbt(self.labels)}))
        write(self.source / 'UI/USes/message.sarc', sarc({'Common.msbt': msbt({'1301': 'Copa'})}))
        menu = write(self.rom / tracks.MENU, b'menu')
        markers = {'Test Pack': {'tracks': {}}}
        with patch.object(tracks.ct, 'cup_select_add_icons', return_value=b'combined'):
            english, spanish = [tracks.prepare(self.local, self.rom, menu, lang, False, markers)
                                for lang in ('en', 'es')]
        self.assertEqual(english['identity'], spanish['identity'])
        self.assertEqual(english['cups_extra'], spanish['cups_extra'])
        ui = self.local / 'derived/tracks/current/romfs/UI'
        en = tracks.embedded.messages(ui / 'USen/message.sarc')
        es = tracks.embedded.messages(ui / 'USes/message.sarc')
        self.assertEqual([en(i) for i in (30000, 30500, 30501)],
                         ['Modded Cup', 'This cup is unavailable.', 'This track is unavailable.'])
        self.assertEqual([es(i) for i in (30000, 30500, 30501)],
                         ['Copa modificada', 'Esta copa no está disponible.', 'Este circuito no está disponible.'])

    def test_cjk_notice_has_its_own_hidden_pane_and_keeps_the_stock_font(self):
        fonts = struct.pack('<4sIII12s', b'fnl1', 28, 1, 4, b'NX_std.fcpx')
        stock = bytearray(pane(b'txt1', 'T_Text_00')) + bytes(312)
        struct.pack_into('<I', stock, 4, len(stock))
        original = camera_layout._layout(page_layout(), [fonts, stock])
        menu = sarc({'mn_Page_Dialog_Catalog.szs': tracks.ct.yaz0_store(unnamed_sarc([original]))})
        with self.assertRaisesRegex(ValueError, 'cup dialog'):
            tracks.notice_font(menu)
        with patch.object(tracks, 'NOTICE_LAYOUT_SHA', hashlib.sha256(original).hexdigest()):
            archive = tracks.ct.sarc_read(tracks.notice_font(menu))['files'][0][3]
        layout = tracks.ct.sarc_read(tracks.ct.yaz0_decode(archive))['files'][0][3]
        table, normal, notice = [p for _, p in sections(layout)]
        self.assertEqual(normal, stock)
        for i, face in enumerate((b'NX_std.fcpx', b'turbo_messageFontOutline_50.bffnt')):
            offset, = struct.unpack_from('<I', table, 12 + 4 * i)
            self.assertEqual(table[12 + offset:].split(b'\0')[0], face)
        self.assertEqual((notice[12:21], notice[8] & 1, notice[90]), (b'T_Mods_00', 0, 1))

    def test_oversized_manifest_never_replaces_working_cache(self):
        self.cup()
        model = write(self.source / 'Course/Gu_FirstCircuit/course_model.szs', b'custom')
        menu = write(self.rom / tracks.MENU, b'menu')
        args = self.local, self.rom, menu, 'en', False, {'Test Pack': {'tracks': {}}}
        with patch.object(tracks.ct, 'cup_select_add_icons', return_value=b'combined'):
            result = tracks.prepare(*args)
            current = self.local / 'derived/tracks/current/manifest.json'
            original = current.read_bytes()
            model.write_bytes(b'changed')
            with patch.object(tracks, 'MANIFEST_LIMIT', len(original)), \
                 patch.object(tracks, 'signature', return_value=['x' * 256]):
                with self.assertRaisesRegex(ValueError, 'manifest'):
                    tracks.prepare(*args)
            self.assertEqual(current.read_bytes(), original)
            self.assertEqual(tracks.prepare(*args), result)

    def test_cache_reuses_files_and_refuses_unknown_outputs(self):
        self.cup()
        model = write(self.source / 'Course/Gu_FirstCircuit/course_model.szs', b'changed')
        write(self.source / 'Course/Gu_Cake/course_model.szs', b'disabled model')
        self.messages(self.source, {'1301': 'Cup', '1401': 'Circuit'})
        source = self.source
        markers = {'Test Pack': {'tracks': {'Gu_Cake': {'disabled': True}}}}
        menu = write(self.rom / 'UI/cmn/menu.sarc', b'menu')

        def launch():
            with patch.object(tracks.ct, 'cup_select_add_icons', return_value=b'combined'):
                return tracks.prepare(self.local, self.rom, menu, 'en', False, markers)

        result = launch()
        cache = self.local / 'derived/tracks/current/romfs'
        self.assertEqual((cache / 'Course/TK000/course_model.szs').read_bytes(), model.read_bytes())
        self.assertEqual((cache / 'Course/TK002/course_model.szs').read_bytes(), b'original')
        with patch.object(tracks, 'stage', side_effect=AssertionError('unexpected rebuild')), \
             patch.object(tracks.ct, 'cup_select_add_icons', side_effect=AssertionError('icon conversion')):
            self.assertEqual(result, tracks.prepare(self.local, self.rom, menu, 'en', False, markers))
        (cache / tracks.MENU).write_bytes(b'broken')
        self.assertEqual(launch(), result)
        self.assertEqual((cache / tracks.MENU).read_bytes(), b'combined')
        markers['Test Pack']['tracks']['Gu_FirstCircuit'] = {'label': 'New'}
        with patch('custom_tracks.os.link', side_effect=OSError('different volume')):
            self.assertEqual(launch()['identity'], result['identity'])
        with patch.object(tracks, 'stage', side_effect=AssertionError('unchanged copied files')):
            self.assertEqual(launch()['identity'], result['identity'])
        display = tracks.embedded.messages(cache / 'UI/USen/message.sarc')
        self.assertEqual(display(31000), 'New')
        keep = write(cache / 'important.txt', b'leave me')
        with self.assertRaisesRegex(ValueError, 'Unexpected file'):
            launch()
        self.assertTrue(keep.is_file())
        self.assertTrue(source.is_dir())

    def test_all_races_in_order_with_dlc_and_season_fallbacks(self):
        for number in range(24):
            for item in self.cup(number):
                folder = item.slot.folders[0]
                write(self.source / 'Course' / folder / 'course_model.szs', b'new course')
        write(self.rom / 'Course/Du_Animal_Spring/Course_Du_Animal.bars', b'shared')
        rows = [(self.source, 'All', {})]
        base, _ = tracks.assemble(rows, self.rom, 'en', False)
        full, _ = tracks.assemble(rows, self.rom, 'en', True)
        self.assertEqual(len(base), 12)
        self.assertEqual(full[:12], base)
        self.assertEqual(len(full), 24)
        self.assertEqual([t.key for c in full for t in c], [k for k, s in tracks.SLOTS.items() if not s.battle])
        files, extra = self.plan(full)
        self.assertIn('52:31043:TK043', extra)
        self.assertEqual(len(extra.split(';')), 24)
        self.assertEqual(len([p for p in files if p.endswith('/course_model.szs')]), 99)
        for suffix, expected in [('', b'original'), ('_64', b'new course'), ('_65', b'original'), ('_66', b'original')]:
            self.assertEqual(files[f'Course/TK043{suffix}/course_model.szs'].read_bytes(), expected)
        self.assertIn(b'Course_Du_Animal.bars\0', files['Course/TK043_64/Course_TK043_64.barslist'])
        self.assertEqual(tracks.assemble(rows, self.rom, 'en', False), (base, []))

    def test_combined_pages_keep_the_ctgp_prefix_and_intro_labels_disjoint(self):
        pack = self.local / 'ctgp/pack'
        romfs = pack / 'romfs'
        files = [write(romfs / tracks.MENU, b'icons'), write(romfs / 'Course/CTGP01/course_model.szs', b'ct'),
                 write(romfs / 'Course/CTGP01/MapObj/Sky/Sky.bfres', b'sky'),
                 write(romfs / 'Course/CTGP01/RaceCommon/Item/ItemCoinB/ItemCoinB.bfres', b'coin'),
                 self.messages(romfs, dict(self.labels, **{'30000': 'CTGP', '31000': 'CT1', '31100': 'CT1 intro'}))]
        manifest = dict(layout='added', cups_extra=tracks.ct.cups_extra(),
                        files={p.relative_to(romfs).as_posix(): {'bytes': p.stat().st_size} for p in files})
        save = lambda: write(pack / 'manifest.json', json.dumps(manifest).encode())
        save()
        cups = [self.cup()] * 32
        with patch.object(tracks.ct, 'packed_cup_icons', return_value=[b'ct'] * 16):
            out, spec, icons = tracks.plan(self.rom, cups, pack)
        self.assertEqual(len(icons), 48)
        self.assertTrue(spec.startswith(tracks.ct.cups_extra() + ';30016=27:31064:TK000'))
        self.assertIn('30047=', spec)
        self.assertTrue(spec.endswith('31291:TK127'))
        self.assertEqual(out['Course/CTGP01/course_model.szs'].read_bytes(), b'ct')
        self.assertEqual(out['CourseAssets/CTGP01/MapObj/Sky/Sky.bfres'].read_bytes(), b'sky')
        self.assertIn('CourseAssets/CTGP01/RaceCommon/Item/ItemCoinB/ItemCoinB.bfres', out)
        self.assertFalse(any(p.startswith('Course/CTGP01/') and p.count('/') > 2 for p in out))
        show = tracks.embedded.messages(write(self.local / 'result.sarc', out['UI/USen/message.sarc']))
        self.assertEqual([show(n) for n in (30000, 31000, 31100, 31064, 31291, 31391)],
                         ['CTGP', 'CT1', 'CT1 intro', 'New 0', 'New 3', 'New 3'])
        self.assertEqual((show(30016), show(30047)), ('Modded Cup', 'Modded Cup'))
        with self.assertRaisesRegex(ValueError, '32'):
            tracks.plan(self.rom, cups + [cups[0]], pack)
        manifest['layout'] = 'base'
        save()
        with self.assertRaisesRegex(ValueError, 'layout'):
            tracks.ctgp_files(pack)
        manifest['layout'] = 'added'
        manifest['files']['Course/CTGP01/../../bad'] = {'bytes': 0}
        save()
        with self.assertRaisesRegex(ValueError, 'CTGP'):
            tracks.ctgp_files(pack)

    def test_intro_uses_only_the_active_cup_art_and_never_replaces_the_original(self):
        cup = self.cup()
        path = 'UI/cmn/race/ym_CupIconMushroom_130x130^h.bntx'
        icon = write(self.source / path, bntx({'cup': (0x801, 210, 210, 4, bytes(114688))}))
        files, _ = self.plan([cup])
        self.assertNotIn(path, files)
        self.assertEqual([files[f'CourseAssets/TK00{i}/cup.bntx'] for i in range(4)], [icon] * 4)
        self.assertNotIn('Course/TK000/cup.bntx', files)
        icon.write_bytes(bntx({'cup': (0x801, 210, 210, 4, bytes(90000))}))
        self.assertNotIn('CourseAssets/TK000/cup.bntx', self.plan([cup])[0])

    def test_shared_crest_is_cached_for_the_menu_and_intros(self):
        self.cup()
        for name in ('One', 'Two'):
            write(self.mods / name / 'romfs/Course/Gu_FirstCircuit/course_model.szs', b'custom')
        disc = (0x701, 200, 200, 4, bytes(114688))
        template = bntx({'cup': (0x701, 210, 210, 4, bytes(114688))})
        write(self.rom / tracks.CUP_TEMPLATE, template)
        write(self.mods / 'One/romfs' / tracks.CUP_TEMPLATE, template)  # A repack with unchanged stock art.
        modes = bntx({'ym_ModeIconGp_00^l': (0xb06, 186, 240, 4, b'\xff\0\0\xff' * 49152)})
        buttons = bntx({'ym_CupIconBack^h': disc, 'ym_CupIconMushroom^h': disc})
        menu = write(self.rom / tracks.MENU, sarc({
            'mn_ModeSlct_00.szs': tracks.ct.yaz0_store(unnamed_sarc([modes])),
            'mn_L_CupSlctBtn_00.szs': tracks.ct.yaz0_store(unnamed_sarc([buttons, b'FLAN FLTP P_CupIcon_00'])),
        }))
        args = self.local, self.rom, menu, 'en', False, {n: {'tracks': {}} for n in ('One', 'Two')}
        with patch.object(tracks.ct, 'cup_select_add_icons', return_value=b'combined') as add:
            first = tracks.prepare(*args)
            self.assertEqual(tracks.prepare(*args), first)
            add.assert_called_once()
            icon, reuse = add.call_args.args[1]
            self.assertEqual(reuse, 'ym_CupIconCT00^h')
            self.assertEqual(icon[:2], b'\0\0')
            mid = tracks.ct._gob(100, 100, 400, 2, 16)
            self.assertEqual(icon[mid:mid + 2], b'\x1f\0')
            overlay = self.local / 'derived/tracks/current/romfs/CourseAssets'
            intro = overlay / 'TK004/cup.bntx'
            expected = (overlay / 'TK000/cup.bntx').read_bytes()
            self.assertNotEqual(expected, template)
            self.assertEqual(intro.read_bytes(), expected)
            self.assertEqual((self.rom / tracks.CUP_TEMPLATE).read_bytes(), template)
            intro.write_bytes(b'broken')
            self.assertEqual(tracks.prepare(*args), first)
            self.assertEqual(intro.read_bytes(), expected)

    def test_packed_icons_preserve_red_and_blue_and_reject_truncation(self):
        slot = (0x701, 8, 8, 1, 512, 0, 0)
        for fmt, pixel in ((0x801, 0xf800), (0x701, 0x001f)):
            data = struct.pack('<H', pixel) * 256
            path = write(self.source / 'icon.bntx', bntx({'cup': (fmt, 8, 8, 0, data)}))
            self.assertIsNone(tracks.texture(self.source, 'icon.bntx'))  # Too small for the native race intro.
            self.assertEqual(tracks.ct.decode_icon(path, slot)[:2], b'\x1f\0')
            path.write_bytes(bntx({'cup': (fmt, 8, 8, 0, data[:2])}))
            with self.assertRaises(tracks.ct.PackError):
                tracks.ct.decode_icon(path, slot)
