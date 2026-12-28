"""Draw the 3D scene in a few sizes instead of a new one every frame (runtime/mk8/graphics/scene_steps.c).

f_70006f7f2c (main, MK8 4.0.1) sizes the scene of each view and multiplies it by the scale of the game's own load
controller, which moves a little every frame while the GPU is near 90% of a 60 fps frame. The console draws another
size into the same memory; the Vulkan backend creates new images for every target, thousands per minute on the PCs in
that range. One line after the load of that scale hands it to mk8_scene_step, which returns it in steps of a twentieth. The
controller itself is untouched. The generated unit is verified by its SHA-256 and changed only in the build copy.

The helper also lowers the scene, down to the game's own minimum, while frames come late because of the GPU. For that
prepare() makes the renderer add up its waits.
"""

from guest_source import verified_bytes

UNIT = 'main_160.c'
SHA256 = 'c3ed97a44df70f1949d8260c9b155c1dd82fdc01072dce6ff3ebbc6927b5b02d'
ENTRY = 'void f_70006f7f2c(Cpu *c) {\n'
LOAD = '    { uint64_t ea = c->x[10] + 0x28ull; c->v[4] = LD32(ea); }\n'
USE = '    c->v[5] = (uint32_t)c->x[8];\n    fp_op_s(c, FOP_MUL, 5, 5, 4);\n'
HOOK = '    c->v[4] = mk8_scene_step(c->x[10], (uint32_t)c->v[4]);  // MK8 (toolchain/scene_steps.py)\n'
DECLARATION = ('uint32_t mk8_scene_step(uint64_t view, uint32_t scale);'
               '  // MK8 (toolchain/scene_steps.py): runtime/mk8/graphics/scene_steps.c\n')

WAIT = 'void vk_wait_seq(uint64_t seq) {\n'
WAIT_NEW = '_Atomic uint64_t mk8_gpu_wait_ns;  // MK8 (toolchain/scene_steps.py): time spent waiting for the GPU, never reset\n' + WAIT
WAITED = '    stat_wait_ns += SDL_GetTicksNS() - t0;\n'
WAITED_NEW = WAITED + '    atomic_fetch_add_explicit(&mk8_gpu_wait_ns, SDL_GetTicksNS() - t0, memory_order_relaxed);  // MK8 (toolchain/scene_steps.py)\n'


def prepare(runtime):
    path = runtime/'nvn/vulkan/exec.c'
    text = path.read_text(encoding='utf-8')
    for old, new in ((WAIT, WAIT_NEW), (WAITED, WAITED_NEW)):
        if text.count(old) != 1:
            raise ValueError(f'GPU wait boundary changed: {old.strip()}')
        text = text.replace(old, new)
    path.write_text(text, encoding='utf-8')


def patch(text):
    if text.count(ENTRY) != 1 or 'mk8_scene_step' in text:
        raise ValueError('Scene size boundary changed')
    start = text.index(ENTRY)
    end = text.index('\n}\n', start) + 3
    function = text[start:end]
    if function.count(LOAD + USE) != 1:
        raise ValueError('Scene size boundary changed')
    return text[:start] + DECLARATION + function.replace(LOAD + USE, LOAD + HOOK + USE) + text[end:]


def patch_unit(src, output, original=None):
    """The build copy of main_160.c with the hook; any other unit unchanged."""
    original = src if original is None else original
    if original.name != UNIT or original.parent.name != 'main':
        return src
    verified_bytes(original, SHA256, 'Scene size steps require the verified MK8 4.0.1 generated unit')
    target = output/'scene_steps'/original.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(patch(src.read_text(encoding='utf-8')), encoding='utf-8', newline='\r\n')
    return target
