"""tools/compare_shots.py flags a frame with a local defect and not ordinary run-to-run noise."""
from pathlib import Path
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import compare_shots


def make(path, extra=''):
    # a gradient scene; extra draws on top of it (drawbox)
    vf = 'geq=r=X/8:g=Y/5:b=128' + (',' + extra if extra else '')
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=1920x1080:d=1',
                    '-vf', vf, '-frames:v', '1', str(path)], check=True)


@unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg required')
class CompareShotsTests(unittest.TestCase):
    def test_flags_a_missing_texture_not_noise(self):
        with tempfile.TemporaryDirectory() as folder:
            a, a2, b, out = (Path(folder)/n for n in ('a', 'a2', 'b', 'out'))
            for d in (a, a2, b): d.mkdir()
            for f in (1000, 2000):
                make(a/f'frame-{f:05d}.png')
                make(a2/f'frame-{f:05d}.png', 'drawbox=x=100:y=100:w=8:h=8:c=white:t=fill')  # (a little noise)
            make(b/'frame-01000.png', 'drawbox=x=100:y=100:w=8:h=8:c=white:t=fill')
            make(b/'frame-02000.png', 'drawbox=x=600:y=300:w=200:h=200:c=black:t=fill')  # a black patch
            text = io.StringIO()
            with redirect_stdout(text):
                code = compare_shots.main([str(a), str(b), '--floor', str(a2), '--out', str(out)])
            lines = text.getvalue().splitlines()
            self.assertEqual(code, 1, text.getvalue())
            self.assertNotIn('CHECK', next(l for l in lines if l.startswith(' 1000')))
            self.assertIn('CHECK', next(l for l in lines if l.startswith(' 2000')))
            self.assertTrue((out/'cmp-02000.png').is_file())

    def test_identical_runs_pass(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder)/'a', Path(folder)/'b'
            a.mkdir(); b.mkdir()
            make(a/'frame-00400.png'); make(b/'frame-00400.png')
            text = io.StringIO()
            with redirect_stdout(text):
                code = compare_shots.main([str(a), str(b), '--floor', str(b)])
            self.assertEqual(code, 0, text.getvalue())
            self.assertIn('1.0000', text.getvalue())


if __name__ == '__main__':
    unittest.main()
