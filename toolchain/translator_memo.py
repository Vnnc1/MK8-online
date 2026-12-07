"""Per-draw work the translation thread repeated with the same inputs, now cached exactly (not gated).

- Pipeline key cache: toolchain/pipeline_key_cache.py keeps the per-draw pipeline key until a bind that pipe_key
  reads bumps the executor's pipe_revision. The game re-binds blend, color, channel-mask, polygon, multisample and
  vertex layout state before most draws, usually with the same bytes, so in a Windows RTX 2060 eight-player race
  (2026-12-07) the key was rebuilt and hashed for nearly every draw. These binds now compare first and bump the
  revision only when the stored state changes; the state after each bind is the same, so every key is the same.
- Fragment-shader hash: draw_ hashes 512 bytes of the fragment shader's code (byte-wise FNV) whenever the shader
  differs from the previous draw's, ~3% of the thread with eight views alternating shaders. A 64-entry cache keyed
  by code address keeps the hash with a copy of the 512 bytes it was computed from; a hit requires the code to be
  byte-for-byte the same, so the hash is always the one hmix would return.
- Program lookup: get_program hashes the stage code addresses and the whole vertex shader key byte by byte and
  probes the shared program table under the lock it shares with the prefetch thread, for every draw (~6%). Each
  thread now keeps its last 8 lookups; a hit needs the same stage mask, the same code addresses and byte-identical
  keys (everything the table's key is hashed from), and returns the table's own entry. Entries are never removed
  from the table except by vk_exec_reset (in-place reboot), which bumps a generation that empties these caches.
- The runtime is built with zig, whose memcmp compares one byte per loop iteration: the two caches above compare
  with mk8_memeq (8 bytes at a time) instead.
- stage_set zero-filled its 66-row texture scale table (1 KB) for every descriptor set; rows 2-64 are only read
  when the set has binding 18, so they are now zeroed there. The table it copies is the same.
"""

RS_OLD = '    float rs[66][4] = {{1, 1, 0, 0}};  // ([65]: mirror mode, renderer.m)\n'
RS_NEW = ('    float rs[66][4];  // ([65]: mirror mode, renderer.m)\n'
          '    // MK8 (toolchain/translator_memo.py): rows 0, 1 and 65 now; rows 2-64 only when binding 18 is written\n'
          '    memset(rs[0], 0, sizeof rs[0] * 2); memset(rs[65], 0, sizeof rs[65]); rs[0][0] = rs[0][1] = 1;\n')
RS_USE_OLD = '            for (int t = 0; t < si->ntex && t < 64; t++) { rs[1 + t][0] = tex_sc[sg][t][0]; rs[1 + t][1] = tex_sc[sg][t][1]; }\n'
RS_USE_NEW = '            memset(rs[2], 0, sizeof rs[0] * 63);  // MK8 (toolchain/translator_memo.py): as zero-initialised\n' + RS_USE_OLD

MEMCMP_ANCHOR = '#include <sys/stat.h>\n'
MEMCMP_NEW = MEMCMP_ANCHOR + '''// MK8 (toolchain/translator_memo.py): equality 8 bytes at a time (zig's memcmp compares bytes one by one).
static inline bool mk8_memeq(const void *a, const void *b, size_t n) {
    const unsigned char *p = a, *q = b;
    size_t i = 0;
    for (; i + 8 <= n; i += 8) {
        uint64_t x, y;
        memcpy(&x, p + i, 8);
        memcpy(&y, q + i, 8);
        if (x != y) return false;
    }
    for (; i < n; i++)
        if (p[i] != q[i]) return false;
    return true;
}
'''

PROG_OLD = '''static Prog *get_program(NvnProgram *np, ShaderKey *vkey, ShaderKey *fkey) {  // (toolchain/prefetch_thread.py)
    pthread_mutex_lock(&mk8_tab_lock);
    Prog *p = get_program_unlocked(np, vkey, fkey);
    pthread_mutex_unlock(&mk8_tab_lock);
    return p;
}
'''
PROG_NEW = '''// MK8 (toolchain/translator_memo.py): each thread's last program lookups (same inputs: the table's own entry).
typedef struct { uint64_t code[3], gen; uint32_t mask; Prog *p; ShaderKey vkey, fkey; } Mk8ProgMemo;
static _Atomic uint64_t mk8_prog_memo_gen = 1;
static _Thread_local Mk8ProgMemo mk8_prog_memo[8];
static Prog *get_program(NvnProgram *np, ShaderKey *vkey, ShaderKey *fkey) {  // (toolchain/prefetch_thread.py)
    uint64_t gen = atomic_load(&mk8_prog_memo_gen);
    Mk8ProgMemo *m = &mk8_prog_memo[(np->stages[1].code_addr >> 6 ^ np->stages[0].code_addr >> 9) & 7];
    if (m->p && m->gen == gen && m->mask == np->stage_mask && m->code[0] == np->stages[0].code_addr &&
        m->code[1] == np->stages[1].code_addr && m->code[2] == np->stages[2].code_addr &&
        mk8_memeq(m->fkey.rt_kind, fkey->rt_kind, sizeof fkey->rt_kind) && mk8_memeq(&m->vkey, vkey, sizeof *vkey))
        return m->p;
    pthread_mutex_lock(&mk8_tab_lock);
    Prog *p = get_program_unlocked(np, vkey, fkey);
    pthread_mutex_unlock(&mk8_tab_lock);
    if (p) {
        m->p = p; m->gen = gen; m->mask = np->stage_mask;
        for (int i = 0; i < 3; i++) m->code[i] = np->stages[i].code_addr;
        m->vkey = *vkey;
        memcpy(m->fkey.rt_kind, fkey->rt_kind, sizeof fkey->rt_kind);
    }
    return p;
}
'''
RESET_OLD = '    if (prog_tab) memset(prog_tab, 0, prog_tab_capacity * sizeof *prog_tab);\n'
RESET_NEW = '    atomic_fetch_add(&mk8_prog_memo_gen, 1);  // MK8 (toolchain/translator_memo.py): program lookup caches emptied\n' + RESET_OLD

FS_ANCHOR = 'static void draw_(CmdRec *r, bool indexed) {\n'
FS_HELPER = '''// MK8 (toolchain/translator_memo.py): hmix over a fragment shader's 512 code bytes, cached by address and content.
typedef struct { uint64_t fs, hash; uint8_t code[0x200]; } Mk8FsHash;
static Mk8FsHash mk8_fs_hashes[64];
static uint64_t mk8_fs_hash(uint64_t fs) {
    const uint8_t *code = (const uint8_t *)(uintptr_t)(fs + 0x30);
    Mk8FsHash *e = &mk8_fs_hashes[(fs >> 8 ^ fs >> 16) & 63];
    if (e->fs == fs && mk8_memeq(e->code, code, sizeof e->code)) return e->hash;
    e->fs = fs;
    memcpy(e->code, code, sizeof e->code);
    e->hash = hmix(1469598103934665603ull, e->code, sizeof e->code);
    return e->hash;
}

'''
FS_OLD = '            last_hash = fs ? hmix(1469598103934665603ull, (const void *)(uintptr_t)(fs + 0x30), 0x200) : 0;\n'
FS_NEW = '            last_hash = fs ? mk8_fs_hash(fs) : 0;  // MK8 (toolchain/translator_memo.py)\n'

EDITS = [
    ('        case CMD_BIND_BLEND: { uint8_t *b = x; memcpy(s->blend[b[0] & 7], b, 8); s->pipe_revision++; return true; }\n',
     '        case CMD_BIND_BLEND: { uint8_t *b = x; if (memcmp(s->blend[b[0] & 7], b, 8)) { memcpy(s->blend[b[0] & 7], b, 8); s->pipe_revision++; } return true; }  // MK8 (toolchain/translator_memo.py)\n',
     'blend'),
    ('        case CMD_BIND_CHANNEL_MASK: memcpy(&s->channel_mask, x, 4); s->pipe_revision++; return true;\n',
     '        case CMD_BIND_CHANNEL_MASK: if (memcmp(&s->channel_mask, x, 4)) { memcpy(&s->channel_mask, x, 4); s->pipe_revision++; } return true;\n',
     'channel mask'),
    ('        case CMD_BIND_COLOR: memcpy(s->color_state, x, 4); s->pipe_revision++; return true;\n',
     '        case CMD_BIND_COLOR: if (memcmp(s->color_state, x, 4)) { memcpy(s->color_state, x, 4); s->pipe_revision++; } return true;\n',
     'color'),
    ('        case CMD_BIND_MULTISAMPLE: memcpy(s->ms, x, 0x18); s->pipe_revision++; return true;\n',
     '        case CMD_BIND_MULTISAMPLE: if (memcmp(s->ms, x, 0x18)) { memcpy(s->ms, x, 0x18); s->pipe_revision++; } return true;\n',
     'multisample'),
    ('        case CMD_BIND_POLYGON: memcpy(s->poly, x, 4); s->pipe_revision++; return true;\n',
     '        case CMD_BIND_POLYGON: if (memcmp(s->poly, x, 4)) { memcpy(s->poly, x, 4); s->pipe_revision++; } return true;\n',
     'polygon'),
    ('''        case CMD_BIND_VERTEX_ATTRIB:
            s->nattrib = (int)r->x[0] > 16 ? 16 : (int)r->x[0];
            memcpy(s->attrib, x, s->nattrib * 4);
            s->pipe_revision++;
            return true;
''', '''        case CMD_BIND_VERTEX_ATTRIB: {
            int n = (int)r->x[0] > 16 ? 16 : (int)r->x[0];
            if (n == s->nattrib && !memcmp(s->attrib, x, n * 4)) return true;  // (same layout)
            s->nattrib = n;
            memcpy(s->attrib, x, s->nattrib * 4);
            s->pipe_revision++;
            return true;
        }
''', 'vertex attributes'),
    ('''        case CMD_BIND_VERTEX_STREAM:
            s->nstream = (int)r->x[0] > 16 ? 16 : (int)r->x[0];
            memcpy(s->stream, x, s->nstream * 8);
            s->pipe_revision++;
            return true;
''', '''        case CMD_BIND_VERTEX_STREAM: {
            int n = (int)r->x[0] > 16 ? 16 : (int)r->x[0];
            if (n == s->nstream && !memcmp(s->stream, x, n * 8)) return true;  // (same streams)
            s->nstream = n;
            memcpy(s->stream, x, s->nstream * 8);
            s->pipe_revision++;
            return true;
        }
''', 'vertex streams'),
]


def patch_exec(text):
    if "translator_memo.py" in text:
        raise ValueError('Translator memo already prepared')
    for old, new, name in EDITS:
        if text.count(old) != 1:
            raise ValueError(f'Translator memo boundary changed: {name}')
        text = text.replace(old, new)
    for old, new, name in ((PROG_OLD, PROG_NEW, 'get_program'), (RESET_OLD, RESET_NEW, 'vk_exec_reset'),
                           (RS_OLD, RS_NEW, 'stage_set scale rows'), (RS_USE_OLD, RS_USE_NEW, 'stage_set binding 18'),
                           (MEMCMP_ANCHOR, MEMCMP_NEW, 'includes')):
        if text.count(old) != 1:
            raise ValueError(f'Translator memo boundary changed: {name}')
        text = text.replace(old, new)
    for old, name in ((FS_ANCHOR, 'draw_'), (FS_OLD, 'fragment shader hash')):
        if text.count(old) != 1:
            raise ValueError(f'Translator memo boundary changed: {name}')
    text = text.replace(FS_ANCHOR, FS_HELPER + FS_ANCHOR)
    return text.replace(FS_OLD, FS_NEW)


def prepare(runtime):
    path = runtime/'nvn/vulkan/exec.c'
    path.write_text(patch_exec(path.read_text(encoding='utf-8')), encoding='utf-8')
