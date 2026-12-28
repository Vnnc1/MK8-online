"""Small authored containers exercise both NCZ encodings without console data."""
from io import BytesIO
import hashlib
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

from Crypto.Cipher import AES
from zstandard import ZstdCompressor

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "toolchain"))
from import_mk8 import Entry, HEADER, entries, ncz_chunks
import import_mk8 as importer
from repair import filesystem_path


def package(contents):
    names = b""
    table = b""
    body = b""
    for name, payload in contents.items():
        table += struct.pack("<QQII", len(body), len(payload), len(names), 0)
        names += name + b"\0"
        body += payload
    return struct.pack("<4sIII", b"PFS0", len(contents), len(names), 0) + table + names + body


class PackageTests(unittest.TestCase):
    def test_existing_flat_import_can_be_reused_without_packages(self):
        with tempfile.TemporaryDirectory() as folder:
            local = Path(folder)
            imported = local / "imports/mk8-4.0.1"
            (imported / "romfs").mkdir(parents=True)
            paths = {"romfs": str(imported / "romfs")}
            with patch.object(importer, "validate", return_value=paths) as validate:
                check_identity = lambda path: None
                self.assertEqual(importer.prepare({}, local, check_identity), paths)
                validate.assert_called_once_with(imported, check_identity)
            self.assertFalse((imported / "extracted").exists())

    def test_base_variants_require_one_known_content_id(self):
        for digest in importer.BASE_VARIANTS:
            for extension in (b".nca", b".ncz"):
                with self.subTest(digest=digest, extension=extension):
                    name = digest[:32].encode() + extension
                    self.assertEqual(importer.base_content(BytesIO(b"x"), {name: (0, 1)}), [(digest, name)])
        for index in ({}, {b"0" * 32 + b".nca": (0, 1)}):
            with self.subTest(index=index):
                self.assertIsNone(importer.base_content(BytesIO(b"x"), index))
        with self.assertRaisesRegex(ValueError, "ambíguo"):
            importer.base_content(BytesIO(b"x"), {digest[:32].encode() + b".nca": (0, 1) for digest in importer.BASE_VARIANTS})

    def test_selected_base_still_checks_size_and_full_hash(self):
        payload = b"conteudo sintetico"
        digest = hashlib.sha256(payload).hexdigest()
        name = digest[:32].encode() + b".nca"
        for body in (payload, payload[:-1], b"x" * len(payload)):
            with self.subTest(body=body), tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / "base.nca"
                with patch.dict(importer.SIZES, {digest: len(payload)}):
                    if body == payload:
                        importer.write_nca(BytesIO(body), {name: (0, len(body))}, digest, target)
                        self.assertEqual(target.read_bytes(), payload)
                    else:
                        with self.assertRaises(ValueError) as caught:
                            importer.write_nca(BytesIO(body), {name: (0, len(body))}, digest, target)
                        if len(body) == len(payload):  # (#144: the report names the content and its encoding)
                            self.assertIn(name.decode(), str(caught.exception))
                            self.assertIn("(NCA,", str(caught.exception))
                            # A reconverted dump keeps the size: accepted for per-file verification.
                            target.unlink()
                            self.assertEqual(importer.write_nca(BytesIO(body), {name: (0, len(body))}, digest,
                                                                target, reconverted=True), name.decode())
                            self.assertEqual(target.read_bytes(), body)
                        else:
                            with self.assertRaises(ValueError):
                                importer.write_nca(BytesIO(body), {name: (0, len(body))}, digest,
                                                   Path(folder) / "other.nca", reconverted=True)

    def test_prepare_selects_each_base_variant_without_doubling_disk_budget(self):
        """Contêineres autorais exercitam seleção, cópia e hashes; LibHac é validado separadamente."""
        bases = [b"h" * HEADER + b"base A", b"h" * HEADER + b"base B"]
        update, control = b"update sintetico", b"controle sintetico"
        digests = [hashlib.sha256(payload).hexdigest() for payload in (*bases, update, control)]
        for base_index, base_payload in enumerate(bases):
            for compressed in (False, True):
                with self.subTest(base=base_index, compressed=compressed), tempfile.TemporaryDirectory() as folder:
                    root = Path(folder)
                    tools = root / "tools/mk8-import"
                    tools.mkdir(parents=True)
                    (tools / "mk8-import.dll").touch()
                    encoded = base_payload
                    if compressed:
                        section = struct.pack("<QQQQ16s16s", HEADER, len(base_payload) - HEADER, 1, 0, b"\0" * 16, b"\0" * 16)
                        encoded = base_payload[:HEADER] + b"NCZSECTN" + struct.pack("<Q", 1) + section
                        encoded += ZstdCompressor().compress(base_payload[HEADER:])
                    base_name = digests[base_index][:32].encode() + (b".ncz" if compressed else b".nca")
                    (root / "base.nsp").write_bytes(package({base_name: encoded}))
                    (root / "update.nsp").write_bytes(package({digests[2][:32].encode() + b".nca": update,
                                                               digests[3][:32].encode() + b".nca": control}))
                    (root / "fixture.keys").write_bytes(b"fixture sem chaves reais")
                    config = {key: str(root / name) for key, name in
                              (("base_package", "base.nsp"), ("update_package", "update.nsp"), ("prod_keys", "fixture.keys"))}

                    def extract(base, patch_nca, control_nca, keys, title_keys, scratch, output, tool, workers):
                        self.assertEqual([path.read_bytes() for path in (base, patch_nca, control_nca)],
                                         [base_payload, update, control])
                        (output / "fixture").write_bytes(b"extraido")

                    sizes = {digest: len(payload) for digest, payload in zip(digests, (*bases, update, control))}
                    with patch.multiple(importer, ROOT=root, BASE=digests[0], BASE_VARIANTS=tuple(digests[:2]),
                                        PATCH=digests[2], CONTROL=digests[3], SIZES=sizes), \
                            patch.object(importer, "require_space") as space, \
                            patch.object(importer, "version", side_effect=lambda name: {"pycryptodome": "3.23.0", "zstandard": "0.25.0"}[name]), \
                            patch.object(importer, "io_workers", return_value=1), \
                            patch.object(importer, "extract", side_effect=extract) as extracted, \
                            patch.object(importer, "validate", side_effect=lambda output, validate: {"exefs": str(output / "exefs")}):
                        local = root / "local"
                        result = importer.prepare(config, local, lambda path: None)
                        extracted.assert_called_once()
                        expected_reserve = 16 * 1024**3 + 128 * 1024**2 + len(base_payload) + len(update) + len(control)
                        space.assert_called_once_with(local, expected_reserve)
                        published = local / "imports/mk8-4.0.1/extracted"
                        self.assertEqual(Path(result["exefs"]).parent, published)
                        self.assertEqual((published / "fixture").read_bytes(), b"extraido")
                        self.assertEqual(importer.prepare({}, local, lambda path: None), {"exefs": str(published / "exefs")})
                        extracted.assert_called_once()

    def test_prepare_verifies_every_file_of_a_reconverted_package(self):
        """(#144) Same-size NCAs with another hash are imported only when each extracted file matches."""
        import gzip
        payloads = (b"base sintetica", b"update sintetico", b"controle sintetico")
        digests = tuple(hashlib.sha256(payload).hexdigest() for payload in payloads)
        names = tuple(digest[:32].encode() + b".nca" for digest in digests)
        sizes = dict(zip(digests, map(len, payloads)))
        ghost = "romfs/Ghost/Fast/" + "g" * 196 + ".dat"
        extracted = {"exefs/main": b"codigo", "control/control.nacp": b"nacp", "romfs/Course/a.szs": b"pista",
                     ghost: b"ghost"}
        manifest = "".join(f"{hashlib.sha256(data).hexdigest()} {len(data)} {name}\n"
                           for name, data in sorted(extracted.items()))
        cases = [(index, label, outcome) for index, label in
                 enumerate(("do jogo base", "da atualização 4.0.1", "da atualização 4.0.1"))
                 for outcome in ("same", "changed", "extra")]
        for index, label, outcome in cases:
            with self.subTest(member=index, outcome=outcome), \
                    tempfile.TemporaryDirectory(dir=filesystem_path(tempfile.gettempdir())) as folder:
                root = importer.compiler_path(folder)
                tools = root / "tools/mk8-import"
                tools.mkdir(parents=True)
                (tools / "mk8-import.dll").touch()
                (root / "manifest.gz").write_bytes(gzip.compress(manifest.encode()))
                content = dict(zip(names, payloads))
                content[names[index]] = b"x" * sizes[digests[index]]
                base, update, keys = (root / name for name in ("base.nsp", "update.nsp", "fixture.keys"))
                base.write_bytes(package({names[0]: content.pop(names[0])}))
                update.write_bytes(package(content))
                keys.touch()
                config = {"base_package": str(base), "update_package": str(update), "prod_keys": str(keys)}
                local = root / "local"

                def extract(*args):
                    output = filesystem_path(args[6])  # The extractor can write beyond MAX_PATH.
                    files = dict(extracted)
                    if outcome == "changed":
                        files["romfs/Course/a.szs"] = b"PISTA"
                    if outcome == "extra":
                        files["romfs/Course/b.szs"] = b"mod"
                    for name, data in files.items():
                        (output / name).parent.mkdir(parents=True, exist_ok=True)
                        (output / name).write_bytes(data)

                with patch.multiple(importer, ROOT=root, BASE_VARIANTS=digests[:1], FILE_MANIFEST=root / "manifest.gz",
                                    PATCH=digests[1], CONTROL=digests[2], SIZES=sizes), \
                        patch.object(importer, "require_space"), \
                        patch.object(importer, "io_workers", return_value=2), \
                        patch.object(importer, "validate", side_effect=lambda output, check: {"exefs": str(output / "exefs")}), \
                        patch.object(importer, "version", side_effect=("3.23.0", "0.25.0")), \
                        patch.object(importer, "extract", side_effect=extract):
                    if outcome == "same":
                        result = importer.prepare(config, local, lambda path: None)
                        self.assertTrue(Path(result["exefs"]).is_dir())
                        continue
                    with self.assertRaises(ValueError) as caught:
                        importer.prepare(config, local, lambda path: None)
                    message = str(caught.exception)
                    self.assertTrue(message.startswith(f"Falha de integridade no pacote {label}."), message)
                    self.assertIn("não corresponde ao MK8 4.0.1", message)
                    self.assertIn("romfs/Course/a.szs difere" if outcome == "changed" else "sobra romfs/Course/b.szs",
                                  message)
                    self.assertEqual(list((local / "imports").iterdir()), [])

    BASE, UPDATE, CONTROL = b"h" * HEADER + b"base", b"h" * HEADER + b"atualizacao", b"h" * HEADER + b"controle 401"

    def run_import(self, base, update, files=None):
        """prepare() on two authored packages. Returns the NCAs the extractor received and what was printed."""
        import contextlib
        import gzip
        import io
        payloads = (self.BASE, self.UPDATE, self.CONTROL)
        digests = tuple(hashlib.sha256(payload).hexdigest() for payload in payloads)
        extracted = {"exefs/main": b"codigo", "control/control.nacp": b"nacp", "romfs/Course/a.szs": b"pista"}
        manifest = "".join(f"{hashlib.sha256(data).hexdigest()} {len(data)} {name}\n" for name, data in sorted(extracted.items()))
        received, output = [], io.StringIO()
        with tempfile.TemporaryDirectory(dir=filesystem_path(tempfile.gettempdir())) as folder:
            root = importer.compiler_path(folder)
            (root / "tools/mk8-import").mkdir(parents=True)
            (root / "tools/mk8-import/mk8-import.dll").touch()
            (root / "manifest.gz").write_bytes(gzip.compress(manifest.encode()))
            config = {}
            for key, name, data in (("base_package", "base.nsp", package(base)), ("update_package", "update.nsp", package(update)),
                                    ("prod_keys", "fixture.keys", b"fixture sem chaves reais")):
                (root / name).write_bytes(data)
                config[key] = str(root / name)

            def extract(*args):
                received.extend(Path(path).read_bytes() for path in args[:3])
                for name, data in {**extracted, **(files or {})}.items():
                    target = filesystem_path(args[6]) / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)

            with patch.multiple(importer, ROOT=root, BASE_VARIANTS=digests[:1], FILE_MANIFEST=root / "manifest.gz",
                                PATCH=digests[1], CONTROL=digests[2], SIZES=dict(zip(digests, map(len, payloads)))), \
                    patch.object(importer, "require_space"), patch.object(importer, "io_workers", return_value=2), \
                    patch.object(importer, "validate", side_effect=lambda output, check: {"exefs": str(output / "exefs")}), \
                    patch.object(importer, "version", side_effect=("3.23.0", "0.25.0")), \
                    patch.object(importer, "extract", side_effect=extract), contextlib.redirect_stdout(output):
                try:
                    importer.prepare(config, root / "local", lambda path: None)
                except ValueError as error:
                    self.assertEqual(list((root / "local/imports").iterdir()), [])
                    return received, output.getvalue(), str(error)
        return received, output.getvalue(), None

    @staticmethod
    def original(payload):
        return hashlib.sha256(payload).hexdigest()[:32].encode() + b".nca"

    def test_a_cartridge_copy_is_found_by_size_and_checked_file_by_file(self):
        """(#279, #506) Converted to NSP it has another header, and so another hash and other NCA names."""
        def converted(payload, compress=False):
            data = b"g" + payload[1:]
            name = hashlib.sha256(data).hexdigest()[:32].encode()
            if not compress:
                return {name + b".nca": data}
            section = struct.pack("<QQQQ16s16s", HEADER, len(data) - HEADER, 1, 0, b"\0" * 16, b"\0" * 16)
            return {name + b".ncz": data[:HEADER] + b"NCZSECTN" + struct.pack("<Q", 1) + section
                                    + ZstdCompressor().compress(data[HEADER:])}
        extra = {b"0" * 32 + b".cnmt.nca": b"metadados", b"1" * 32 + b".nca": b"manual"}
        update = {self.original(self.UPDATE): self.UPDATE, self.original(self.CONTROL): self.CONTROL}
        for compress in (False, True):
            with self.subTest(compress=compress):
                received, output, error = self.run_import({**extra, **converted(self.BASE, compress)}, update)
                self.assertIsNone(error)
                self.assertEqual(received, [b"g" + self.BASE[1:], self.UPDATE, self.CONTROL])
                self.assertIn("(do jogo base) tem o tamanho do 4.0.1 e outro hash", output)
                self.assertIn("conferindo o hash de cada arquivo extraído", output)
        received, _, error = self.run_import({self.original(self.BASE): self.BASE},
                                             {**converted(self.UPDATE), **converted(self.CONTROL, True), **extra})
        self.assertIsNone(error)
        self.assertEqual(received, [self.BASE, b"g" + self.UPDATE[1:], b"g" + self.CONTROL[1:]])
        # Same size is not enough: a changed file stops the import, and so do two candidates.
        for files, base, expected in (({"romfs/Course/a.szs": b"PISTA"}, converted(self.BASE), "romfs/Course/a.szs difere do 4.0.1"),
                                      (None, {**converted(self.BASE), b"2" * 32 + b".nca": b"z" * len(self.BASE)}, "não reconhece")):
            _, _, error = self.run_import(base, update, files)
            self.assertIn(expected, error or "")

    def test_swapped_packages_are_used_in_their_places(self):
        base = {self.original(self.BASE): self.BASE}
        update = {self.original(self.UPDATE): self.UPDATE, self.original(self.CONTROL): self.CONTROL}
        for first, second, swapped in ((base, update, False), (update, base, True)):
            received, output, error = self.run_import(first, second)
            self.assertIsNone(error)
            self.assertEqual(received, [self.BASE, self.UPDATE, self.CONTROL])
            self.assertEqual("estavam trocados" in output, swapped)

    def test_a_wrong_package_is_named_before_anything_is_rebuilt(self):
        def holding(title, payload=b"outro conteudo"):
            return {self.original(payload): payload, **({title.encode() + b"0" * 16 + b".tik": b"ticket"} if title else {})}
        base = {self.original(self.BASE): self.BASE}
        update = {self.original(self.UPDATE): self.UPDATE, self.original(self.CONTROL): self.CONTROL}
        game, patched, dlc, other = "0100152000022000", "0100152000022800", "0100152000023001", "0100abcdef012000"
        cases = (((holding(patched), update), "como jogo base é a atualização."),
                 ((holding(dlc), update), "como jogo base é o Booster Course Pass."),
                 ((holding(other), update), "como jogo base é de outro título (0100ABCDEF012000)."),
                 ((holding(game), update), "não reconhece o conteúdo deste pacote do jogo base."),
                 ((holding(None), update), "não reconhece o conteúdo deste pacote do jogo base."),
                 ((base, holding(game)), "como atualização é o jogo base."),
                 ((base, holding(dlc)), "como atualização é o Booster Course Pass."),
                 ((base, holding(patched)), "não é o da versão 4.0.1."),
                 ((base, holding(None)), "não é o da versão 4.0.1."),
                 ((base, {self.original(self.UPDATE): self.UPDATE}), "não é o da versão 4.0.1."))
        for packages, expected in cases:
            with self.subTest(expected=expected), patch.object(importer, "write_nca") as rebuilt:
                received, output, error = self.run_import(*packages)
                self.assertIn(expected, error or "")
                self.assertRegex(output, r"entradas NCA/NCZ no pacote \(1\): [0-9a-f]{32}\.nca \(\d+ bytes\)")
                self.assertEqual(received, [])
                rebuilt.assert_not_called()

    def test_reuse_counts_long_ghost_files_and_cleans_interrupted_extractions(self):
        with tempfile.TemporaryDirectory(dir=filesystem_path(tempfile.gettempdir())) as folder:
            local = importer.compiler_path(folder)
            profile = local / "games/mk8d/profiles/4.0.1.json"
            profile.parent.mkdir(parents=True)
            profile.write_text('{"input_sha256": {}}', encoding="utf-8")
            output = local / "imports/mk8-4.0.1/extracted"
            stale = local / "imports/mk8-stage-old"
            for root in (stale / "output/extracted", output):
                ghost = filesystem_path(root / "romfs/Ghost/Fast" / ("g" * 196 + ".dat"))
                ghost.parent.mkdir(parents=True)
                ghost.write_bytes(b"ghost")
            for name in ("exefs", "control", "romfs/Course"):
                (output / name).mkdir()
            (output / "exefs/main.npdm").write_bytes(bytes(12) + b"\x01")
            (output / "control/control.nacp").write_bytes(bytes(0x3060) + b"4.0.1")
            (output / "romfs-size.txt").write_text("1 5", encoding="ascii")
            with patch.object(importer, "ROOT", local):
                result = importer.prepare({}, local, lambda path: None)
            self.assertEqual(result["romfs"], str(output / "romfs"))
            self.assertFalse(stale.exists())

    def test_prepare_still_rejects_a_package_with_another_size(self):
        payloads = (b"base sintetica", b"update sintetico", b"controle sintetico")
        digests = tuple(hashlib.sha256(payload).hexdigest() for payload in payloads)
        names = tuple(digest[:32].encode() + b".nca" for digest in digests)
        sizes = dict(zip(digests, map(len, payloads)))
        for index, label in enumerate(("do jogo base", "da atualização 4.0.1", "da atualização 4.0.1")):
            with self.subTest(member=index), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                tools = root / "tools/mk8-import"
                tools.mkdir(parents=True)
                (tools / "mk8-import.dll").touch()
                content = dict(zip(names, payloads))
                content[names[index]] = b"x" * (sizes[digests[index]] + 1)
                base, update, keys = (root / name for name in ("base.nsp", "update.nsp", "fixture.keys"))
                base.write_bytes(package({names[0]: content.pop(names[0])}))
                update.write_bytes(package(content))
                keys.touch()
                config = {"base_package": str(base), "update_package": str(update), "prod_keys": str(keys)}
                local = root / "local"
                with patch.multiple(importer, ROOT=root, BASE_VARIANTS=digests[:1],
                                    PATCH=digests[1], CONTROL=digests[2], SIZES=sizes), \
                        patch.object(importer, "require_space"), \
                        patch.object(importer, "version", side_effect=("3.23.0", "0.25.0")), \
                        patch.object(importer, "extract") as extract:
                    with self.assertRaises(ValueError) as caught:
                        importer.prepare(config, local, lambda path: None)
                    self.assertIn(f"Falha de integridade no pacote {label}.", str(caught.exception))
                    extract.assert_not_called()
                    self.assertEqual(list((local / "imports").iterdir()), [])

    def test_ncz_stream_and_blocks_restore_identical_nca(self):
        block = 1 << 14
        plain = b"a" * block + bytes(range(256))
        key, nonce = b"k" * 16, b"n" * 8
        body = AES.new(key, AES.MODE_CTR, nonce=nonce, initial_value=HEADER // 16).encrypt(plain)
        header = b"h" * HEADER
        sections = b"NCZSECTN" + struct.pack("<Q", 1)
        sections += struct.pack("<QQQQ16s16s", HEADER, len(plain), 3, 0, key, nonce + b"\0" * 8)
        compressor = ZstdCompressor()
        first, last = compressor.compress(plain[:block]), plain[block:]
        blocks = struct.pack("<8sBBBBIQII", b"NCZBLOCK", 2, 1, 0, 14, 2, len(plain), len(first), len(last))
        for encoding in (compressor.compress(plain), blocks + first + last):
            data = header + sections + encoding
            self.assertEqual(b"".join(ncz_chunks(Entry(BytesIO(data), 0, len(data)), HEADER + len(plain))), header + body)
            with self.assertRaises(ValueError):
                list(ncz_chunks(Entry(BytesIO(data), 0, len(data)), HEADER + len(plain) + 1))

    def test_pfs_members_cannot_read_past_container(self):
        name = b"program.ncz\0"
        prefix = struct.pack("<4sIII", b"PFS0", 1, len(name), 0)
        data = prefix + struct.pack("<QQII", 0, 4, 0, 0) + name + b"abcd"
        index = entries(BytesIO(data), len(data))
        self.assertEqual(Entry(BytesIO(data + b"secret"), *index[b"program.ncz"]).read(99), b"abcd")
        with self.assertRaisesRegex(ValueError, "^O pacote está incompleto"):
            entries(BytesIO(data[:-1]), len(data) - 1)
        with self.assertRaisesRegex(ValueError, "^O pacote do jogo base está incompleto.*dividido em partes"):
            entries(BytesIO(data[:-1]), len(data) - 1, "base")
        with self.assertRaisesRegex(ValueError, "^O pacote da atualização 4.0.1 está incompleto"):
            entries(BytesIO(data[:-1]), len(data) - 1, "update")


if __name__ == "__main__":
    unittest.main()
