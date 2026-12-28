"""(#424, #509) The interpreter that gen.py uses in place of Unicorn to resolve jump tables.

Each kind of instruction runs in both, one at a time, from the same random registers and memory. The words are random
encodings and the jump table is written here: nothing comes from the game."""
import importlib
import importlib.util
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT/'upstream/smm2recomp/recomp/tools'
EMULATOR = ROOT/'toolchain/recompiler/emulator'


def interpreter():
    """Our package under another name, so the installed Unicorn stays importable."""
    spec = importlib.util.spec_from_file_location('mk8_emulator', EMULATOR/'unicorn/__init__.py',
                                                  submodule_search_locations=[str(EMULATOR/'unicorn')])
    module = importlib.util.module_from_spec(spec)
    sys.modules['mk8_emulator'] = module
    spec.loader.exec_module(module)
    return module


ours = interpreter()
try:
    import unicorn
    from unicorn import arm64_const as theirs
except ImportError:
    unicorn = None

CODE, DATA, SIZE = 0x7000010000, 0x7300000000, 0x4000
UNKNOWN = object()

# name: (fixed bits, bits that vary, how much of them the interpreter must know)
INTEGER = {
    'adr, adrp': (0x10000000, 0xE0FFFFFF, 1),
    'add, sub immediate': (0x11000000, 0xE07FFFFF, 1),
    'add, sub shifted': (0x0B000000, 0xE0DFFFFF, .5),
    'add, sub extended': (0x0B200000, 0xE01FFFFF, .5),
    'logical immediate': (0x12000000, 0xE07FFFFF, .5),
    'logical shifted': (0x0A000000, 0xE0FFFFFF, .7),
    'move wide': (0x12800000, 0xE07FFFFF, .5),
    'bitfield': (0x13000000, 0xE07FFFFF, .2),
    'extract': (0x13800000, 0x805FFFFF, .3),
    'conditional compare': (0x3A400000, 0xC01FFBEF, 1),
    'conditional select': (0x1A800000, 0xC01FF7FF, 1),
    'divide, shift by register': (0x1AC00000, 0x801F3FFF, .3),
    'multiply': (0x1B000000, 0x80FFFFFF, .3),
    'branch': (0x14000000, 0x83FFFFFF, 1),
    'branch on condition': (0x54000000, 0x00FFFFEF, 1),
    'branch on zero': (0x34000000, 0x81FFFFFF, 1),
    'branch on bit': (0x36000000, 0x81FFFFFF, 1),
    'branch to register': (0xD61F0000, 0x006003E0, .7),
    'hint': (0xD503201F, 0x00000000, 1),
}
MEMORY = {
    'load, store': (0x39000000, 0xC0FFFFFF, .7),
    'load, store vector': (0x3D000000, 0xC0FFFFFF, .5),
    'load, store with writeback': (0x38000000, 0xC4DFFFFF, .4),
    'load, store with index': (0x38200800, 0xC4DFF3FF, .3),
    'pair': (0x28000000, 0xC5FFFFFF, .5),
    'literal': (0x18000000, 0xC4003FFF, .6),
    'acquire, release': (0x089FFC00, 0xC04003FF, 1),
    'vector element': (0x0D000000, 0x40405FFF, .3),
}
VECTOR = {
    'convert, move to integer': (0x1E200000, 0xC0DF03FF, 1),
    'compare': (0x1E202000, 0x00DFC3FF, 1),
    'conditional compare vector': (0x1E200400, 0x00DFF3FF, 1),
    'vector to integer': (0x0E002C00, 0x401F13FF, 1),
    'other vector': (0x0E000000, 0xF1FFFFFF, .9),
}
VALUES = (0, 1, 2, 3, 0x7F, 0x80, 0xFF, 0x7FFF, 0x8000, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF, 0x100000000,
          0x7FFFFFFFFFFFFFFF, 0x8000000000000000, 0xFFFFFFFFFFFFFFFF)


@unittest.skipUnless(unicorn, 'the generator packages are not installed (upstream requirements-gen.txt)')
class SameAsUnicornTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.random = random.Random(509)
        cls.mine = ours.Uc(ours.UC_ARCH_ARM64, ours.UC_MODE_ARM)
        cls.real = unicorn.Uc(unicorn.UC_ARCH_ARM64, unicorn.UC_MODE_ARM)
        for machine in (cls.mine, cls.real):
            machine.mem_map(CODE - SIZE, 2*SIZE)
            machine.mem_map(DATA, SIZE)
        cls.real.reg_write(theirs.UC_ARM64_REG_CPACR_EL1, 0x300000)

    def value(self):
        pick = self.random.random()
        return (self.random.choice(VALUES) if pick < .4 else self.random.getrandbits(64) if pick < .7 else
                self.random.getrandbits(8))

    def one(self, word, registers, flags, data):
        """(registers, SP, PC, flags, memory) after the instruction, or 'fault', in the interpreter and in Unicorn."""
        results = []
        self.real.ctl_remove_cache(CODE, CODE + 4)  # (Unicorn keeps the translation of the word that was there)
        for machine, names, error in ((self.mine, ours.arm64_const, ours.UcError), (self.real, theirs, unicorn.UcError)):
            places = [names.UC_ARM64_REG_X0 + i for i in range(29)] + [names.UC_ARM64_REG_X29, names.UC_ARM64_REG_X30,
                                                                       names.UC_ARM64_REG_SP]
            machine.mem_write(CODE, struct.pack('<I', word))
            machine.mem_write(DATA, data)
            for place, value in zip(places, registers):
                machine.reg_write(place, value)
            machine.reg_write(names.UC_ARM64_REG_NZCV, flags << 28)
            try:
                machine.emu_start(CODE, 0, count=1)
            except error as raised:
                results.append(('fault', raised.errno))
                continue
            if machine is self.mine:
                after = [UNKNOWN if machine.x[place] is None else machine.x[place] for place in places]
                state = UNKNOWN if machine.nzcv is None else machine.nzcv
            else:
                after = [machine.reg_read(place) for place in places]
                state = machine.reg_read(names.UC_ARM64_REG_NZCV) >> 28
            results.append((after, machine.reg_read(names.UC_ARM64_REG_PC), state, bytes(machine.mem_read(DATA, SIZE))))
        return results

    def compare(self, groups, count, memory=False, strict=True):
        for name, (fixed, free, least) in groups.items():
            with self.subTest(name):
                known = 0
                for _ in range(count):
                    word = fixed | self.random.getrandbits(32) & free
                    registers = [self.value() for _ in range(32)]
                    if memory:
                        base, first, second = word >> 5 & 31, word & 31, word >> 10 & 31
                        registers[base] = DATA + SIZE//2 + 16*self.random.randrange(-64, 64)
                        if fixed == 0x38200800 and word >> 16 & 31 not in (31, base):
                            registers[word >> 16 & 31] = self.random.randrange(-256, 256) & ((1 << 64) - 1)
                        # (the result of these is not defined: a base that is also transferred, one register loaded twice)
                        if fixed in (0x38000000, 0x28000000) and base in (first, second):
                            continue
                        if fixed == 0x28000000 and first == second:
                            continue
                    data = self.random.randbytes(SIZE)
                    mine, real = self.one(word, registers, self.random.randrange(16), data)
                    if mine == ('fault', ours.UC_ERR_INSN_INVALID):
                        continue  # (not in the interpreter: gen.py leaves the table unresolved)
                    known += 1
                    if not strict and real[0] == 'fault':
                        continue
                    label = f'{name}: {word:08x}'
                    if mine[0] == 'fault' or real[0] == 'fault':
                        self.assertEqual(mine, real, label)
                        continue
                    for i, (a, b) in enumerate(zip(mine[0], real[0])):
                        if a is not UNKNOWN:
                            self.assertEqual(hex(a), hex(b), f'{label}, register {i}')
                    self.assertEqual(hex(mine[1]), hex(real[1]), f'{label}, next address')
                    if mine[2] is not UNKNOWN:
                        self.assertEqual(mine[2], real[2], f'{label}, flags')
                    unknown = self.mine.unknown
                    different = [DATA + i for i in range(SIZE) if mine[3][i] != real[3][i]] if mine[3] != real[3] else []
                    self.assertEqual([hex(a) for a in different if a not in unknown], [], f'{label}, memory')
                self.assertGreaterEqual(known, count * least * .8, f'{name}: too few of its forms are known')

    def test_integer_instructions(self):
        self.compare(INTEGER, 400)

    def test_loads_and_stores(self):
        self.compare(MEMORY, 400, memory=True)

    def test_vector_instructions_leave_the_integer_state_alone_or_unknown(self):
        # (an encoding that does not exist is an error only in Unicorn)
        self.compare(VECTOR, 1500, strict=False)


class UnknownValueTests(unittest.TestCase):
    """What comes from a floating-point register is not computed, so it must never choose a target."""

    def setUp(self):
        self.uc = ours.Uc(ours.UC_ARCH_ARM64, ours.UC_MODE_ARM)
        self.uc.mem_map(DATA, SIZE)
        self.uc.reg_write(ours.arm64_const.UC_ARM64_REG_SP, DATA + 0x800)

    def run_words(self, *words):
        self.uc.mem_write(DATA, struct.pack(f'<{len(words)}I', *words))
        self.uc.emu_start(DATA, 0, count=len(words))

    def test_it_spreads_and_a_known_value_ends_it(self):
        x0 = ours.arm64_const.UC_ARM64_REG_X0
        self.run_words(0xFD0007E0,   # str d0, [sp, #8]
                       0xF94007E0,   # ldr x0, [sp, #8]
                       0x91000401)   # add x1, x0, #1
        for register in (x0, x0 + 1):
            with self.assertRaises(ours.UcError):
                self.uc.reg_read(register)
        self.run_words(0xF90007FF,   # str xzr, [sp, #8]
                       0xF94007E0,   # ldr x0, [sp, #8]
                       0x91000401)   # add x1, x0, #1
        self.assertEqual((self.uc.reg_read(x0), self.uc.reg_read(x0 + 1)), (0, 1))

    def test_an_address_or_a_condition_needs_a_known_value(self):
        for words in ((0x1E260000, 0xB9400001),   # fmov w0, s0 ; ldr w1, [x0]
                      (0x1E212000, 0x54000040),   # fcmp s0, s1 ; b.eq
                      (0x1E260000, 0xD61F0000)):  # fmov w0, s0 ; br x0
            with self.subTest(hex(words[1])), self.assertRaises(ours.UcError):
                self.run_words(*words)

    def test_an_instruction_that_is_not_here_is_an_error(self):
        with self.assertRaises(ours.UcError) as raised:
            self.run_words(0xD4000001)  # svc #0
        self.assertEqual(raised.exception.errno, ours.UC_ERR_INSN_INVALID)


# A function with the jump table the compiler of the game writes: cmp, b.hi, adrp, add, ldrsw, add, br, then the cases.
FUNCTION = (0x7100141F,   # cmp w0, #5
            0x540000E8,   # b.hi default
            0x2A0003E8,   # mov w8, w0
            0x90000009,   # adrp x9, table
            0x91100129,   # add x9, x9, #0x400
            0xB8A87928,   # ldrsw x8, [x9, x8, lsl #2]
            0x8B090108,   # add x8, x8, x9
            0xD61F0100,   # br x8
            0xD65F03C0, 0xD65F03C0, 0xD65F03C0, 0xD65F03C0)  # ret: the default (+0x20) and three cases
CASES = (0x24, 0x28, 0x2C, 0x24, 0x28, 0x2C)
BRANCH, TABLE = 0x1C, 0x400


@unittest.skipUnless((TOOLS/'gen.py').is_file(), 'upstream sources are not here (scripts/fetch-upstream.py)')
class JumpTableTests(unittest.TestCase):
    def module(self, emulator):
        """gen.py's Module over the function above, with `emulator` as its unicorn."""
        names = ('gen', 'analyze', 'lifter', 'nso', 'patches', 'passes', 'simd_c', 'sym')
        clean = {name: value for name, value in sys.modules.items() if name not in names}
        with mock.patch.dict(sys.modules, clean, clear=True), mock.patch.object(sys, 'path', [str(TOOLS), *sys.path]):
            sys.modules['unicorn'] = emulator
            sys.modules['unicorn.arm64_const'] = emulator.arm64_const
            try:
                gen = importlib.import_module('gen')
                lifter = gen.Lifter(CODE, 'c')
            except ImportError as error:
                self.skipTest(f'generator packages: {error}')
        image = bytearray(0x1000)
        struct.pack_into(f'<{len(FUNCTION)}I', image, 0, *FUNCTION)
        struct.pack_into(f'<{len(CASES)}i', image, TABLE, *(case - TABLE for case in CASES))
        module = object.__new__(gen.Module)
        module.nso, module.base = SimpleNamespace(image=image, text=(0, 4*len(FUNCTION))), CODE
        module.lo, module.hi = CODE, CODE + 4*len(FUNCTION)
        module.words, module.lifter = FUNCTION, lifter
        module.cache, module.stats, module.mu = {}, gen.Counter(), None
        return module

    def test_the_table_is_resolved(self):
        found = self.module(ours).jump_table(CODE + BRANCH, CODE, CODE + 4*len(FUNCTION))
        self.assertEqual(found, [CODE + 0x24, CODE + 0x28, CODE + 0x2C])

    @unittest.skipUnless(unicorn, 'Unicorn is not installed')
    def test_unicorn_finds_the_same(self):
        found = self.module(unicorn).jump_table(CODE + BRANCH, CODE, CODE + 4*len(FUNCTION))
        self.assertEqual(found, [CODE + 0x24, CODE + 0x28, CODE + 0x2C])


class GeneratorProcessTests(unittest.TestCase):
    def test_the_generator_loads_the_interpreter(self):
        sys.path.insert(0, str(ROOT/'toolchain'))
        self.addCleanup(sys.path.remove, str(ROOT/'toolchain'))
        from recompiler.generate import generator_environment
        # (a name that another installation left in the environment must not come first)
        with mock.patch.dict(os.environ, {'PYTHONPATH': str(ROOT/'tests')}):
            environment = generator_environment()
        loaded = subprocess.run([sys.executable, '-B', '-c', 'import unicorn; print(unicorn.__file__)'], env=environment,
                                cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(Path(loaded).resolve(), (EMULATOR/'unicorn/__init__.py').resolve())


if __name__ == '__main__':
    unittest.main()
