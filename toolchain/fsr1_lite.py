"""FSR 1 in one pass, drawn straight into the window, on integrated GPUs (runtime only).

AMD's FSR 1 runs as two full-screen passes at the window's size (EASU, RCAS) and a third one copies the result to the
window. That is about 570 operations and 18 texture reads for each pixel of the screen, whatever the game's own
resolution is. On an Intel UHD 620 it took 3.7 ms of every frame in a 1280x720 window and 8.4 ms at 1920x1080, half
of a 60 FPS frame, so dynamic resolution and the Medium and Light presets lowered the game's image to pay for the
filter that enlarges it.

The replacement takes 0.7 and 1.6 ms there. It reads the enlarged image and its four neighbours one source pixel away,
averages the centre along the edge where there is one (the stair steps EASU removes) and sharpens with RCAS's limit,
taken from green. The result may pass its neighbours by at most 4%, so strong edges get no halo. Against AMD's two
passes on six race images the structural similarity is 0.97 to 0.98.

MK8_FSR1_LITE=0 keeps AMD's passes and =1 uses this one on any GPU. Dedicated GPUs keep AMD's by default: there the
two passes cost a tenth of a millisecond.
"""
import json

HEAD = '''#version 450
layout(set = 0, binding = 0) uniform sampler2D t;
layout(push_constant) uniform P { layout(offset = 32) vec4 r; vec4 g; vec4 b; vec4 texel; } pc;
layout(location = 0) in vec2 uv;
layout(location = 0) out vec4 o;
'''
FILTER = '''vec3 tap(vec2 p) { return textureLod(t, p, 0.0).rgb; }
vec3 enlarge() {
  vec2 s = pc.texel.xy;
  //    b
  //  d e f
  //    h
  vec3 e = tap(uv), b = tap(uv - vec2(0.0, s.y)), h = tap(uv + vec2(0.0, s.y));
  vec3 d = tap(uv - vec2(s.x, 0.0)), f = tap(uv + vec2(s.x, 0.0));
  vec2 slope = vec2(f.g - d.g, h.g - b.g);
  float q = dot(slope, slope);
  if (q > 0.002) {
    // the way there and back is the slope itself on a clean edge and longer on a line or a corner, which stay sharp
    vec2 way = abs(vec2(f.g, h.g) - vec2(e.g, e.g)) + abs(vec2(d.g, b.g) - vec2(e.g, e.g));
    float k = clamp(q / max(dot(way, way), 1e-5), 0.0, 1.0);
    vec2 along = vec2(-slope.y, slope.x) * inversesqrt(q) * s;
    e = mix(e, (tap(uv - along) + tap(uv + along)) * 0.5, k * k * 0.6667);
  }
  vec3 mn = min(min(b, d), min(f, h)), mx = max(max(b, d), max(f, h));
  vec3 lo = min(mn, e), hi = max(mx, e);
  float lobe = clamp(min(lo.g / max(4.0 * mx.g, 1e-4), (1.0 - hi.g) / max(4.0 - 4.0 * mn.g, 1e-4)), 0.0, 0.1875) * -0.75;
  return clamp(((b + d + f + h) * lobe + e) / (4.0 * lobe + 1.0), max(lo - 0.04, 0.0), min(hi + 0.04, 1.0));
}
'''
PLAIN = 'void main() { o = vec4(enlarge(), 1.0); }\n'
COLOURS = '''void main() {
  vec4 c = vec4(enlarge(), 1.0);
  o = vec4(dot(pc.r, c), dot(pc.g, c), dot(pc.b, c), 1.0);
}
'''


def source(filtered):
    return HEAD + FILTER + (COLOURS if filtered else PLAIN)


def literal(glsl):
    return '\n'.join('               ' + json.dumps(line + '\n') for line in glsl.splitlines())


SHADER = '    if (!strcmp(name, "easu.frag")) {\n'
SHADER_NEW = ''.join(f'''    if (!strcmp(name, "{name}")) {{  // MK8 (toolchain/fsr1_lite.py)
        *stage = STAGE_FRAGMENT;
        return
{literal(source(filtered))};
    }}
''' for name, filtered in (('mk8_fsr1_lite.frag', False), ('mk8_fsr1_lite_filter.frag', True))) + SHADER

# The present pipeline: one more variant, and the source's pixel size after the colour filter's rows.
CACHE = '    static struct { VkFormat f; bool filter; VkPipeline p; } cache[8];\n'
CACHE_NEW = ('    static struct { VkFormat f; bool filter, lite; VkPipeline p; } cache[16];  // MK8 (toolchain/fsr1_lite.py)\n'
             '    const bool lite = mk8_fsr1_lite_draw;\n')
LOOKUP = '    for (int i = 0; i < 8; i++) if (cache[i].p && cache[i].f == fmt && cache[i].filter == filter) return cache[i].p;\n'
LOOKUP_NEW = ('    for (int i = 0; i < 16; i++)\n'
              '        if (cache[i].p && cache[i].f == fmt && cache[i].filter == filter && cache[i].lite == lite) return cache[i].p;\n')
RANGE = '{VK_SHADER_STAGE_FRAGMENT_BIT, 32, 48}};\n'
RANGE_NEW = '{VK_SHADER_STAGE_FRAGMENT_BIT, 32, 64}};\n'
MODULE = '         .module = filter ? filter_frag : vk_builtin_shader("present.frag"), .pName = "main"}};\n'
MODULE_NEW = ('         .module = lite ? vk_builtin_shader(filter ? "mk8_fsr1_lite_filter.frag" : "mk8_fsr1_lite.frag")\n'
              '                 : filter ? filter_frag : vk_builtin_shader("present.frag"), .pName = "main"}};\n')
STORE = '    for (int i = 0; i < 8; i++) if (!cache[i].p) { cache[i].f = fmt; cache[i].filter = filter; cache[i].p = p; break; }\n'
STORE_NEW = ('    for (int i = 0; i < 16; i++)\n'
             '        if (!cache[i].p) { cache[i].f = fmt; cache[i].filter = filter; cache[i].lite = lite; cache[i].p = p; break; }\n')
PIPELINE = 'static VkPipeline present_pipeline(VkFormat fmt, bool *want) {\n'
PIPELINE_NEW = '''// MK8 (toolchain/fsr1_lite.py): integrated GPUs enlarge the image in the draw that puts it in the window
static bool mk8_fsr1_lite_draw;  // the present being drawn does (one thread presents)
static bool mk8_fsr1_lite(void) {
    static int on = -1;
    if (on < 0) {
        const char *e = getenv("MK8_FSR1_LITE");
        on = e && *e ? atoi(e) != 0 : g_vk.props.deviceType == VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU;
        if (on) LOG("[mk8] FSR 1 in one pass for integrated GPUs (MK8_FSR1_LITE=0: AMD's two passes)\\n");
    }
    return on;
}

''' + PIPELINE

# The passes before the present: nothing to do for a plain enlargement, SMAA alone when it is on.
NATIVE = '    if (!smaa && !fsr && !mk8_temporal_requested()) {\n'
NATIVE_NEW = '''    const bool lite = fsr && mk8_fsr1_lite();  // MK8 (toolchain/fsr1_lite.py)
    mk8_fsr1_lite_draw = lite;
    if (lite && !smaa && !mk8_temporal_requested()) {
        mk8_graphics_result("fsr1", b->width, b->height, ow, oh);
        return v;
    }
''' + NATIVE
TEMPORAL = '      if (fsr4) { vk_full_barrier(cb); vk_frame_resume(); return fsr4; } }\n'
TEMPORAL_NEW = '      if (fsr4) { mk8_fsr1_lite_draw = false; vk_full_barrier(cb); vk_frame_resume(); return fsr4; } }\n'
PASSES = ('    if (fsr) {\n'
          '        float iw = (float)b->width, ih = (float)b->height;\n')
PASSES_NEW = PASSES.replace('if (fsr) {', 'if (fsr && !lite) {')

DRAW = '    VkPipeline p = present_pipeline(vk_frame_format(), &filter);\n'
DRAW_NEW = DRAW + '    const bool lite = mk8_fsr1_lite_draw;  // MK8 (toolchain/fsr1_lite.py)\n    mk8_fsr1_lite_draw = false;\n'
PUSH = '    if (filter) vkCmdPushConstants(cb, present_layout, VK_SHADER_STAGE_FRAGMENT_BIT, 32, sizeof cf, cf);\n'
PUSH_NEW = PUSH + '''    if (lite) {
        const float texel[4] = {1.0f / b->width, 1.0f / b->height, 0, 0};
        vkCmdPushConstants(cb, present_layout, VK_SHADER_STAGE_FRAGMENT_BIT, 80, sizeof texel, texel);
    }
'''
MARK = '    vkCmdBeginRendering(cb, &ri);\n    VkDescriptorSet ds = vk_alloc_set(post_set_layout);\n'
MARK_NEW = '    gp_mark(cb, "post pass %s %ux%u", fs, dst->width, dst->height);  // MK8 (toolchain/fsr1_lite.py)\n' + MARK
EDITS = ((PIPELINE, PIPELINE_NEW), (CACHE, CACHE_NEW), (LOOKUP, LOOKUP_NEW), (RANGE, RANGE_NEW), (MODULE, MODULE_NEW),
         (STORE, STORE_NEW), (NATIVE, NATIVE_NEW), (TEMPORAL, TEMPORAL_NEW), (PASSES, PASSES_NEW), (DRAW, DRAW_NEW),
         (PUSH, PUSH_NEW), (MARK, MARK_NEW))


def prepare(runtime):
    for name, edits in (('nvn/vulkan/shaders.c', ((SHADER, SHADER_NEW),)), ('nvn/vulkan/exec.c', EDITS)):
        path = runtime/name
        text = path.read_text(encoding='utf-8')
        for old, new in edits:
            if text.count(old) != 1:
                raise ValueError(f'One-pass FSR 1 boundary changed in {name}: {old.strip()[:70]}')
            text = text.replace(old, new)
        path.write_text(text, encoding='utf-8')
