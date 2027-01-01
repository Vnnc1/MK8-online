"""Exercise the prepared native texture-scaling decision with scene/resource fixtures."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
from native import DEFAULT_COMPILER, cc, compiler_env
import scene_scale


class SceneScaleTests(unittest.TestCase):
    def test_rejects_changed_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/'nvn/vulkan/textures.c'
            path.parent.mkdir(parents=True)
            path.write_text('changed')
            with self.assertRaises(ValueError):
                scene_scale.prepare(root)

    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_scene_buffers_scale_together_without_scaling_unrelated_resources(self):
        original = (ROOT/'upstream/smm2recomp/recomp/runtime/nvn/vulkan/textures.c').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/'nvn/vulkan/textures.c'
            path.parent.mkdir(parents=True)
            path.write_text(original, encoding='utf-8')
            scene_scale.prepare(root)
            harness = r'''
int main(int argc, char **argv) {
    (void)argv;
    NvnTexture scene={1,0,8,1920,1080,1,1,0x34};
    NvnTexture copy={1,0,0,1920,1080,1,1,0x05};
    NvnTexture light={4,0,8,1920,1080,2,1,0x3f};
    NvnTexture preview={4,0,8,1536,1536,1,1,0x32};
    if(argc>1) {
        if(tex_scalable(&scene)||tex_scalable(&copy)||tex_scalable(&light)||tex_scalable(&preview)) return 1;
        scene.width=copy.width=light.width=960;
        return tex_scalable(&scene)||tex_scalable(&copy)||tex_scalable(&light);
    }
    assert(tex_scalable(&scene));
    if(!tex_scalable(&copy)||!tex_scalable(&light)) return 1;
    const unsigned sizes[][2]={{720,405},{953,536},{960,540},{1440,810},{1746,982},{1499,843},{1546,870},
                               {960,1080},{480,540},{800,900},{477,536}};
    for(unsigned i=0;i<sizeof sizes/sizeof sizes[0];i++) {
        NvnTexture s=scene, c=copy, l=light;
        s.width=c.width=l.width=sizes[i][0];
        s.height=c.height=l.height=sizes[i][1];
        assert(tex_scalable(&s));
        assert(tex_scalable(&c));
        assert(tex_scalable(&l));
    }
    NvnTexture t=light; t.target=8; assert(!tex_scalable(&t));
    t=light; t.flags=0; assert(!tex_scalable(&t));
    t=light; t.depth=6; assert(!tex_scalable(&t));
    t=light; t.format=0x25; assert(!tex_scalable(&t));
    t=light; t.levels=2; assert(!tex_scalable(&t));
    t=light; t.samples=4; assert(!tex_scalable(&t));
    t=light; t.width=128; t.height=72; assert(!tex_scalable(&t));
    t=light; t.width=640; t.height=360; assert(!tex_scalable(&t));
    t=light; t.width=1600; t.height=920; assert(!tex_scalable(&t));
    t=light; t.width=2048; t.height=1152; assert(!tex_scalable(&t));
    t=copy; t.format=0x25; assert(!tex_scalable(&t));
    t=copy; t.levels=2; assert(!tex_scalable(&t));
    t=copy; t.samples=4; assert(!tex_scalable(&t));
    t=copy; t.width=960; t.format=0x25; assert(!tex_scalable(&t));
    t=scene; t.width=960; t.height=1070; assert(!tex_scalable(&t));
    t=scene; t.width=960; t.levels=2; assert(!tex_scalable(&t));
    t=scene; t.width=960; t.samples=4; assert(!tex_scalable(&t));
    t=scene; t.width=240; t.height=270; assert(!tex_scalable(&t));
    t=light; t.width=960; t.depth=6; assert(!tex_scalable(&t));
    assert(tex_scalable(&preview));
    t=preview; t.depth=2; assert(!tex_scalable(&t));
    t.width=t.height=1024; assert(!tex_scalable(&t)); // Mario Kart Stadium
    t=preview; t.width=1024; assert(!tex_scalable(&t));
    t=preview; t.target=8; assert(!tex_scalable(&t));
    t=preview; t.flags=0; assert(!tex_scalable(&t));
    t=preview; t.levels=2; assert(!tex_scalable(&t));
    t=preview; t.samples=4; assert(!tex_scalable(&t));
    g_rs_y=0.75f; assert(mk8_target_scale(&preview,0.75f)==1);
    g_rs_y=1.5f; assert(mk8_target_scale(&preview,2)==1.5f);
    g_rs_y=4; assert(mk8_target_scale(&preview,4)==2);
    assert(mk8_target_scale(&scene,3)==3 && mk8_target_scale(&light,3)==3);
    return 0;
}
'''
            for label, text, expected in [('before',original,1),('after',path.read_text(encoding='utf-8'),0)]:
                decision=text[text.index('static bool tex_scalable('):text.index('bool renderer_texture_first_write(')]
                if label=='before':
                    decision+='\n#define mk8_target_scale(t, axis) (axis)\n'
                source=root/(label+'.c')
                source.write_text('''
#undef NDEBUG
#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
static float g_rs_y;
typedef struct { unsigned target,samples,flags,width,height,depth,levels,format; } NvnTexture;
'''+decision+harness, encoding='utf-8')
                exe=root/(label+'.exe')
                result=subprocess.run([*cc(),'-O1',source,'-o',exe],
                                      capture_output=True,text=True,env=compiler_env())
                self.assertEqual(result.returncode,0,result.stderr)
                env={k:v for k,v in os.environ.items() if k!='LARECOMP_NO_SCALE'}
                result=subprocess.run([exe],env=env,capture_output=True,text=True,timeout=20)
                self.assertEqual(result.returncode,expected,result.stderr)
                subprocess.run([exe,'disabled'],env=dict(env,LARECOMP_NO_SCALE='1'),check=True,timeout=20)


if __name__ == '__main__':
    unittest.main()
