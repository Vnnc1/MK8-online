"""Scale the MK8 scene buffers excluded by the upstream 16:9 2D/compressible heuristic.

The 720x405 to 1920x1080 scene uses an unflagged R16F depth copy and a two-layer
B10G11R11 light array. Leaving them at native size while depth/normals scale
clips the lighting pass to the top-left part of its attachments. Keep these
observed, single-level buffers on the scene's scale; do not scale arbitrary
arrays, shadow cubes, multisample resources or CPU-uploaded colour textures.
"""

OLD = '''    if (getenv("LARECOMP_NO_SCALE")) return false;
    if (t->target != 1 || t->samples > 1 || !(t->flags & 8) || t->width < 32 || t->height < 16) return false;'''

NEW = '''    if (getenv("LARECOMP_NO_SCALE")) return false;
    // MK8 4.0.1 character preview: a single-layer D16 shadow array. Race cascades stay native.
    if (t->target == 4 && t->format == 0x32)
        return t->width == 1536 && t->height == 1536 && t->depth == 1 && t->levels == 1 && t->samples <= 1 && t->flags == 8;
    // MK8 4.0.1 scene depth copy / two-layer light accumulation (toolchain/scene_scale.py).
    // Guest dynamic resolution rounds the two dimensions independently.
    // Two players render separate 8:9 scenes before composition (#441).
    bool scene = t->height >= 405 && t->height <= 1080 && t->levels == 1 && t->samples <= 1;
    bool split = scene && t->width >= 360 && t->width <= 960 && abs((int)t->width * 9 - (int)t->height * 8) < 9;
    bool wide = scene && t->width >= 720 && t->width <= 1920 && abs((int)t->width * 9 - (int)t->height * 16) < 16;
    if (split || wide) {
        if (split && t->target == 1 && t->depth == 1 && (t->flags & 8)) return true;
        if (t->target == 1 && t->depth == 1 && t->flags == 0 && t->format == 0x05)
            return true;
        if (t->target == 4 && t->depth == 2 && t->flags == 8 && t->format == 0x3f)
            return true;
    }
    if (t->target != 1 || t->samples > 1 || !(t->flags & 8) || t->width < 32 || t->height < 16) return false;'''


SCALE = '''// Only the preview shadow is a scalable D16 array. Keep it square, between 1536 and 3072.
static float mk8_target_scale(const NvnTexture *t, float axis) {
    if (t->target != 4 || t->format != 0x32) return axis;
    return g_rs_y < 1 ? 1 : g_rs_y > 2 ? 2 : g_rs_y;
}

'''


def prepare(runtime):
    path = runtime / 'nvn/vulkan/textures.c'
    text = path.read_text(encoding='utf-8')
    first_write = 'bool renderer_texture_first_write(NvnTexture *t) {'
    # Use the same scale for allocation and the resize check, including resolution changes in F1.
    for old, new in ((OLD, NEW), (first_write, SCALE + first_write),
                     ('b->scalable ? g_rs_x : 1', 'b->scalable ? mk8_target_scale(t, g_rs_x) : 1'),
                     ('b->scalable ? g_rs_y : 1', 'b->scalable ? mk8_target_scale(t, g_rs_y) : 1'),
                     ('b->sx != g_rs_x || b->sy != g_rs_y',
                      'b->sx != mk8_target_scale(t, g_rs_x) || b->sy != mk8_target_scale(t, g_rs_y)')):
        if text.count(old) != 1:
            raise ValueError(f'Scene texture scaling boundary changed upstream: {old[:60]}')
        text = text.replace(old, new)
    path.write_text(text, encoding='utf-8')
