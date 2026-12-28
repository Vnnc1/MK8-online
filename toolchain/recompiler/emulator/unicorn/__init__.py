"""An AArch64 interpreter with the part of Unicorn's interface that the translator uses (upstream's tools/gen.py).

gen.py runs the few instructions before a `br` once for each index of a jump table, to learn where the branch goes.
Unicorn compiles them to machine code while running, and on some PCs its process ended with a fault (0xC0000409) at the
first one, so the game could not be prepared (#424, #509). generate.py puts this package before the installed Unicorn:
the same instructions run in plain Python, which also takes less time than a call into Unicorn per instruction.

Integer instructions, loads and stores follow the architecture. Floating-point and vector values are not computed: what
is read from them is unknown (None), and an address, a condition or a target that needs an unknown value stops the run
with UcError, like an instruction that is not here. gen.py then treats the table as unresolved, which is slower but
right. tests/test_jump_table_emulator.py compares each kind of instruction with the installed Unicorn.
"""
from . import arm64_const

UC_ARCH_ARM64, UC_MODE_ARM = 2, 0
UC_ERR_READ_UNMAPPED, UC_ERR_WRITE_UNMAPPED, UC_ERR_FETCH_UNMAPPED = 6, 7, 8
UC_ERR_INSN_INVALID, UC_ERR_ARG, UC_ERR_EXCEPTION = 10, 15, 21

ZERO, SP, DISCARD = 31, 32, 33  # places in Uc.x: the zero register, the stack pointer, writes to the zero register
MASK = {32: 0xFFFFFFFF, 64: 0xFFFFFFFFFFFFFFFF}


class UcError(Exception):
    def __init__(self, errno, detail=''):
        super().__init__(f'{detail or "emulator error"} ({errno})')
        self.errno = errno


class Uc:
    def __init__(self, arch, mode):
        if (arch, mode) != (UC_ARCH_ARM64, UC_MODE_ARM):
            raise UcError(UC_ERR_ARG, 'only AArch64')
        self.x = [0] * 34
        self.pc = self.nzcv = 0
        self.regions = []     # (start, end, bytes)
        self.unknown = set()  # addresses of bytes stored from a value that is not known

    def mem_map(self, address, size, perms=7):
        if address & 0xFFF or size & 0xFFF or any(address < end and start < address + size
                                                  for start, end, _ in self.regions):
            raise UcError(UC_ERR_ARG, 'invalid mapping')
        self.regions.append((address, address + size, bytearray(size)))

    def _at(self, address, size, error):
        for start, end, data in self.regions:
            if start <= address and address + size <= end:
                return data, address - start
        raise UcError(error, f'{address:#x} is not mapped')

    def mem_write(self, address, data):
        memory, at = self._at(address, len(data), UC_ERR_WRITE_UNMAPPED)
        memory[at:at + len(data)] = data
        if self.unknown:
            self.unknown.difference_update(range(address, address + len(data)))

    def mem_read(self, address, size):
        memory, at = self._at(address, size, UC_ERR_READ_UNMAPPED)
        return memory[at:at + size]

    def load(self, address, size):
        memory, at = self._at(address, size, UC_ERR_READ_UNMAPPED)
        if self.unknown and not self.unknown.isdisjoint(range(address, address + size)):
            return None
        return int.from_bytes(memory[at:at + size], 'little')

    def store(self, address, size, value):
        if value is None:
            self._at(address, size, UC_ERR_WRITE_UNMAPPED)
            self.unknown.update(range(address, address + size))
        else:
            self.mem_write(address, (value & ((1 << 8 * size) - 1)).to_bytes(size, 'little'))

    def reg_read(self, register):
        value = (self.pc if register == arm64_const.UC_ARM64_REG_PC else
                 self.nzcv << 28 if register == arm64_const.UC_ARM64_REG_NZCV else self.x[register])
        if value is None:
            raise UcError(UC_ERR_EXCEPTION, 'the register holds an unknown value')
        return value

    def reg_write(self, register, value):
        if register < DISCARD:
            self.x[register] = value & MASK[64]
        elif register == arm64_const.UC_ARM64_REG_NZCV:
            self.nzcv = value >> 28 & 15

    def emu_start(self, begin, until, timeout=0, count=0):
        if not count:
            raise UcError(UC_ERR_ARG, 'only a number of instructions')
        pc = begin
        while count and pc != until:
            memory, at = self._at(pc, 4, UC_ERR_FETCH_UNMAPPED)
            word = int.from_bytes(memory[at:at + 4], 'little')
            run = _DECODED.get(word)
            if run is None:
                run = _DECODED[word] = decode(word)
            try:
                target = run(self, pc)
            except TypeError:  # (an address or a condition)
                raise UcError(UC_ERR_EXCEPTION, f'{word:08x} at {pc:#x} needs an unknown value') from None
            if target is not None and target != until:
                self._at(target, 4, UC_ERR_FETCH_UNMAPPED)  # (Unicorn reports it at the branch too)
            self.pc = pc = pc + 4 if target is None else target
            count -= 1


_DECODED = {}


def bits(w, low, count):
    return w >> low & ((1 << count) - 1)


def signed(value, width):
    return value - (1 << width) if value >> (width - 1) & 1 else value


def add(a, b, carry, width):
    """The sum and its NZCV flags."""
    total = a + b + carry
    r = total & MASK[width]
    return r, r >> (width - 1) << 3 | (not r) << 2 | (total != r) << 1 | ((a ^ r) & (b ^ r)) >> (width - 1)


def _condition(cond):
    """The NZCV values for which a condition holds, as a mask of 16 bits."""
    mask = 0
    for flags in range(16):
        n, z, c, v = flags >> 3, flags >> 2 & 1, flags >> 1 & 1, flags & 1
        holds = (z, c, n, v, c and not z, n == v, n == v and not z, True)[cond >> 1]
        mask |= (bool(holds) != (cond & 1 == 1 and cond != 15)) << flags
    return mask


CONDITIONS = [_condition(cond) for cond in range(16)]


def shifted(value, kind, amount, width):
    value &= MASK[width]
    if kind == 0:
        return value << amount & MASK[width]
    if kind == 1:
        return value >> amount
    if kind == 2:
        return signed(value, width) >> amount & MASK[width]
    return (value >> amount | value << (width - amount)) & MASK[width]


def extended(value, option, shift):
    size = 8 << (option & 3)
    value &= (1 << size) - 1
    return (signed(value, size) if option & 4 else value) << shift


def bitmask(n, imms, immr, width):
    """The constant of a logical instruction (DecodeBitMasks)."""
    length = (n << 6 | ~imms & 0x3F).bit_length() - 1
    if length < 1 or 1 << length > width:
        return None
    size = 1 << length
    ones, rotate = (imms & (size - 1)) + 1, immr & (size - 1)
    if ones == size:
        return None
    element = (1 << ones) - 1
    element = (element >> rotate | element << (size - rotate)) & ((1 << size) - 1)
    return sum(element << at for at in range(0, width, size))


def decode(w):
    """The function that runs instruction w: f(machine, pc) returns the next address, or None for pc + 4."""
    for mask, value, make in GROUPS:
        if w & mask == value:
            run = make(w)
            if run is not None:
                return run
    raise UcError(UC_ERR_INSN_INVALID, f'{w:08x} is not in the interpreter')


# Every maker takes the instruction and returns None for a form that is not handled.

def pc_relative(w):
    d, imm = _to_x(w), signed(bits(w, 5, 19) << 2 | bits(w, 29, 2), 21)
    if w >> 31:
        def run(m, pc):
            m.x[d] = (pc & ~0xFFF) + (imm << 12) & MASK[64]
    else:
        def run(m, pc):
            m.x[d] = pc + imm & MASK[64]
    return run


def _to_x(w):
    return w & 31 if w & 31 != 31 else DISCARD


def _computes(d, value, flags=False):
    """Writes value(x, nzcv) to register d, or its (result, NZCV) pair when flags is set; unknown when an operand is."""
    def run(m, pc):
        try:
            result = value(m.x, m.nzcv)
        except TypeError:  # (arithmetic with None)
            result = (None, None) if flags else None
        if flags:
            m.x[d], m.nzcv = result
        else:
            m.x[d] = result
    return run


def _sum(w, d, n, operand):
    """ADD, SUB and their flag-setting forms; operand(x) gives the second value."""
    width, minus = 64 if w >> 31 else 32, bits(w, 30, 1)
    mask = MASK[width]
    if bits(w, 29, 1):
        return _computes(d, lambda x, f: add(x[n] & mask, operand(x) & mask ^ (mask if minus else 0), minus, width), True)
    return _computes(d, (lambda x, f: x[n] - operand(x) & mask) if minus else lambda x, f: x[n] + operand(x) & mask)


def sum_immediate(w):
    imm = bits(w, 10, 12) << 12 * bits(w, 22, 1)
    d, n = w & 31, bits(w, 5, 5)
    d = (DISCARD if bits(w, 29, 1) else SP) if d == 31 else d
    return _sum(w, d, SP if n == 31 else n, lambda x: imm)


def sum_shifted(w):
    width, kind, r, amount = 64 if w >> 31 else 32, bits(w, 22, 2), bits(w, 16, 5), bits(w, 10, 6)
    if kind == 3 or amount >= width:
        return None
    return _sum(w, _to_x(w), bits(w, 5, 5), (lambda x: x[r]) if not amount else
                lambda x: shifted(x[r], kind, amount, width))


def sum_extended(w):
    option, shift, r = bits(w, 13, 3), bits(w, 10, 3), bits(w, 16, 5)
    if shift > 4:
        return None
    d, n = w & 31, bits(w, 5, 5)
    d = (DISCARD if bits(w, 29, 1) else SP) if d == 31 else d
    return _sum(w, d, SP if n == 31 else n, lambda x: extended(x[r], option, shift))


def _logical(w, d, operand):
    width, kind, n = 64 if w >> 31 else 32, bits(w, 29, 2), bits(w, 5, 5)
    mask = MASK[width]
    if kind == 3:
        def value(x, f):
            r = x[n] & operand(x) & mask
            return r, r >> (width - 1) << 3 | (not r) << 2
        return _computes(d, value, True)
    return _computes(d, (lambda x, f: x[n] & operand(x) & mask) if kind == 0 else
                     (lambda x, f: (x[n] | operand(x)) & mask) if kind == 1 else
                     lambda x, f: (x[n] ^ operand(x)) & mask)


def logical_immediate(w):
    width = 64 if w >> 31 else 32
    imm = bitmask(bits(w, 22, 1), bits(w, 10, 6), bits(w, 16, 6), width)
    if imm is None:
        return None
    return _logical(w, _to_x(w) if w & 31 != 31 or bits(w, 29, 2) == 3 else SP, lambda x: imm)


def logical_shifted(w):
    width, kind, r, amount = 64 if w >> 31 else 32, bits(w, 22, 2), bits(w, 16, 5), bits(w, 10, 6)
    if amount >= width:
        return None
    flip = MASK[width] if bits(w, 21, 1) else 0
    return _logical(w, _to_x(w), lambda x: shifted(x[r], kind, amount, width) ^ flip)


def move_wide(w):
    width, kind, shift, d = 64 if w >> 31 else 32, bits(w, 29, 2), 16 * bits(w, 21, 2), _to_x(w)
    if kind == 1 or shift >= width:
        return None
    imm = bits(w, 5, 16) << shift
    if kind == 3:
        keep = MASK[width] ^ 0xFFFF << shift
        return _computes(d, lambda x, f: x[w & 31] & keep | imm)
    constant = imm if kind else imm ^ MASK[width]
    return _computes(d, lambda x, f: constant)


def bitfield(w):
    width, kind, low, high = 64 if w >> 31 else 32, bits(w, 29, 2), bits(w, 16, 6), bits(w, 10, 6)
    if kind == 3 or bits(w, 22, 1) != w >> 31 or low >= width or high >= width:
        return None
    d, n = _to_x(w), bits(w, 5, 5)
    count, down, up = (high - low + 1, low, 0) if high >= low else (high + 1, 0, width - low)
    field, mask = (1 << count) - 1, MASK[width]

    if kind == 1:
        return _computes(d, lambda x, f: x[w & 31] & mask & ~(field << up) | (x[n] >> down & field) << up)
    return _computes(d, (lambda x, f: (x[n] >> down & field) << up) if kind else
                     lambda x, f: signed(x[n] >> down & field, count) << up & mask)


def extract(w):
    width, low = 64 if w >> 31 else 32, bits(w, 10, 6)
    if bits(w, 22, 1) != w >> 31 or low >= width:
        return None
    n, r, mask = bits(w, 5, 5), bits(w, 16, 5), MASK[width]
    return _computes(_to_x(w), lambda x, f: ((x[n] & mask) << width | x[r] & mask) >> low & mask)


def conditional_compare(w):
    width, n, second = 64 if w >> 31 else 32, bits(w, 5, 5), bits(w, 16, 5)
    subtract, immediate, holds, otherwise = bits(w, 30, 1), bits(w, 11, 1), CONDITIONS[bits(w, 12, 4)], w & 15
    mask = MASK[width]

    def value(x, f):
        if not holds >> f & 1:
            return 0, otherwise
        b = second if immediate else x[second] & mask
        return add(x[n] & mask, b ^ mask if subtract else b, subtract, width)
    return _computes(DISCARD, value, True)


def conditional_select(w):
    n, r, holds = bits(w, 5, 5), bits(w, 16, 5), CONDITIONS[bits(w, 12, 4)]
    increase, mask = bits(w, 10, 1), MASK[64 if w >> 31 else 32]
    flip = mask if bits(w, 30, 1) else 0
    return _computes(_to_x(w), lambda x, f: (x[n] if holds >> f & 1 else (x[r] ^ flip) + increase) & mask)


def two_sources(w):
    width, kind, n, r = 64 if w >> 31 else 32, bits(w, 10, 6), bits(w, 5, 5), bits(w, 16, 5)
    if kind not in (2, 3, 8, 9, 10, 11):
        return None
    mask = MASK[width]

    def value(x, f):
        a, b = x[n] & mask, x[r] & mask
        if kind >= 8:
            return shifted(a, kind - 8, b % width, width)
        if not b:
            return 0
        if kind == 2:
            return a // b
        a, b = signed(a, width), signed(b, width)
        return abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1) & mask
    return _computes(_to_x(w), value)


def three_sources(w):
    kind, minus = bits(w, 21, 3), bits(w, 15, 1)
    n, r, a, mask = bits(w, 5, 5), bits(w, 16, 5), bits(w, 10, 5), MASK[64 if w >> 31 else 32]
    if kind and not w >> 31 or kind not in (0, 1, 2, 5, 6) or kind in (2, 6) and minus:
        return None

    def value(x, f):
        b, c = x[n], x[r]
        if kind in (1, 5):    # SMADDL, UMADDL: 32 x 32 bits
            b, c = b & MASK[32], c & MASK[32]
            if kind == 1:
                b, c = signed(b, 32), signed(c, 32)
        elif kind in (2, 6):  # SMULH, UMULH: the high half
            return (signed(b, 64) * signed(c, 64) if kind == 2 else b * c) >> 64 & mask
        return x[a] + (-b * c if minus else b * c) & mask
    return _computes(_to_x(w), value)


def branch(w):
    offset, link = 4 * signed(w & 0x3FFFFFF, 26), w >> 31

    def run(m, pc):
        if link:
            m.x[30] = pc + 4
        return pc + offset
    return run


def branch_condition(w):
    offset, holds = 4 * signed(bits(w, 5, 19), 19), CONDITIONS[w & 15]
    return lambda m, pc: pc + offset if holds >> m.nzcv & 1 else None


def branch_zero(w):
    offset, t, mask, other = 4 * signed(bits(w, 5, 19), 19), w & 31, MASK[64 if w >> 31 else 32], bits(w, 24, 1)
    return lambda m, pc: pc + offset if bool(m.x[t] & mask) == other else None


def branch_bit(w):
    offset, t, bit, other = 4 * signed(bits(w, 5, 14), 14), w & 31, w >> 31 << 5 | bits(w, 19, 5), bits(w, 24, 1)
    return lambda m, pc: pc + offset if m.x[t] >> bit & 1 == other else None


def branch_register(w):
    n, kind = bits(w, 5, 5), bits(w, 21, 2)
    if kind == 3:
        return None

    def run(m, pc):
        target = m.x[n] & MASK[64]
        if kind == 1:
            m.x[30] = pc + 4
        return target
    return run


def _transfer(vector, load, size, extend=0):
    """Moves one value between memory and register t; a load can extend the sign to `extend` bits."""
    def run(m, address, t):
        if not load:
            m.store(address, size, None if vector else m.x[t])
            return
        value = m.load(address, size)
        if vector:
            return  # (vector registers have no value here)
        if extend and value is not None:
            value = signed(value, 8 * size) & MASK[extend]
        m.x[t if t != 31 else DISCARD] = value
    return run


def _access(w, transfers, offset, before=True, back=False):
    """Loads or stores at rn + offset(x), or at rn when before is false; back writes the address to rn."""
    n = bits(w, 5, 5)
    n = SP if n == 31 else n

    def run(m, pc):
        start = m.x[n]
        moved = start + offset(m.x) & MASK[64]
        address = moved if before else start
        for at, t, transfer in transfers:
            transfer(m, address + at & MASK[64], t)
        if back:
            m.x[n] = moved
    return run


def load_store(w):
    size, vector, kind = 1 << (w >> 30), bits(w, 26, 1), bits(w, 22, 2)
    if vector:
        load, extend = kind & 1, 0
        if kind & 2:
            if size != 1:
                return None
            size = 16
    else:
        load, extend = kind != 0, (0, 0, 64, 32)[kind]
        if kind == 3 and size > 2 or kind == 2 and size == 8:
            return None
    transfers = [(0, w & 31, _transfer(vector, load, size, extend))]
    if bits(w, 24, 1):
        offset = bits(w, 10, 12) * size
        return _access(w, transfers, lambda x: offset)
    mode = bits(w, 10, 2)
    if not bits(w, 21, 1):
        offset = signed(bits(w, 12, 9), 9)
        return None if mode == 2 else _access(w, transfers, lambda x: offset, before=mode != 1, back=mode != 0)
    option, r = bits(w, 13, 3), bits(w, 16, 5)
    if mode != 2 or not option & 2:
        return None
    shift = size.bit_length() - 1 if bits(w, 12, 1) else 0
    return _access(w, transfers, lambda x: extended(x[r], option, shift))


def load_store_pair(w):
    kind, vector, mode, load = w >> 30, bits(w, 26, 1), bits(w, 23, 2), bits(w, 22, 1)
    if kind == 3 or not vector and kind == 1 and (not load or mode == 0):
        return None
    size = 4 << kind if vector else 8 if kind == 2 else 4
    transfer = _transfer(vector, load, size, 64 if not vector and kind == 1 else 0)
    offset = signed(bits(w, 15, 7), 7) * size
    return _access(w, [(0, w & 31, transfer), (size, bits(w, 10, 5), transfer)], lambda x: offset,
                   before=mode != 1, back=mode in (1, 3))


def load_literal(w):
    kind, vector, offset, t = w >> 30, bits(w, 26, 1), 4 * signed(bits(w, 5, 19), 19), w & 31
    if kind == 3:
        return None
    size = 4 << kind if vector else 8 if kind == 1 else 4
    transfer = _transfer(vector, 1, size, 64 if not vector and kind == 2 else 0)
    return lambda m, pc: transfer(m, pc + offset, t)


def load_acquire(w):
    size, load = 1 << (w >> 30), bits(w, 22, 1)
    return _access(w, [(0, w & 31, _transfer(0, load, size))], lambda x: 0)


def vector_element(w):
    """LD1 and ST1 of one element, without an address update."""
    kind, size = bits(w, 13, 3), bits(w, 10, 2)
    if bits(w, 21, 1) or kind not in (0, 2, 4) or kind == 2 and size & 1 or kind == 4 and bits(w, 10, 3) not in (0, 1, 4):
        return None
    return _access(w, [(0, 0, _transfer(1, bits(w, 22, 1), {0: 1, 2: 2, 4: 4 << size}[kind]))], lambda x: 0)


def vector_to_x(w):
    return _computes(_to_x(w), lambda x, f: None)


def vector_number(w):
    """Conversions between floating-point and integer registers: only those to an integer register matter."""
    return vector_to_x(w) if bits(w, 16, 3) in (0, 1, 4, 5, 6) else nothing(w)


def vector_flags(w):
    return _computes(DISCARD, lambda x, f: (None, None), True)


def nothing(w):
    return lambda m, pc: None


# (mask, value, maker), the more specific first
GROUPS = (
    (0x1F000000, 0x10000000, pc_relative),
    (0x1F800000, 0x11000000, sum_immediate),
    (0x1F200000, 0x0B000000, sum_shifted),
    (0x1FE00000, 0x0B200000, sum_extended),
    (0x1F800000, 0x12000000, logical_immediate),
    (0x1F000000, 0x0A000000, logical_shifted),
    (0x1F800000, 0x12800000, move_wide),
    (0x1F800000, 0x13000000, bitfield),
    (0x7FA00000, 0x13800000, extract),
    (0x3FE00410, 0x3A400000, conditional_compare),
    (0x3FE00800, 0x1A800000, conditional_select),
    (0x7FE00000, 0x1AC00000, two_sources),
    (0x7F000000, 0x1B000000, three_sources),
    (0x7C000000, 0x14000000, branch),
    (0xFF000010, 0x54000000, branch_condition),
    (0x7E000000, 0x34000000, branch_zero),
    (0x7E000000, 0x36000000, branch_bit),
    (0xFF9FFC1F, 0xD61F0000, branch_register),
    (0x3A000000, 0x38000000, load_store),
    (0x3A000000, 0x28000000, load_store_pair),
    (0x3B000000, 0x18000000, load_literal),
    (0x3FBFFC00, 0x089FFC00, load_acquire),
    (0xBF800000, 0x0D000000, vector_element),
    (0xBFE0EC00, 0x0E002C00, vector_to_x),    # SMOV, UMOV
    (0x7F20FC00, 0x1E200000, vector_number),
    (0x7F200000, 0x1E000000, vector_number),  # (fixed-point)
    (0xFF203C00, 0x1E202000, vector_flags),   # FCMP
    (0xFF200C00, 0x1E200400, vector_flags),   # FCCMP
    (0x0E000000, 0x0E000000, nothing),        # the other floating-point and vector instructions
    (0xFFFFF01F, 0xD503201F, nothing),        # NOP and other hints
)
