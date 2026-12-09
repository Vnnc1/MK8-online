"""Compare window captures of two builds frame by frame (visual regression check for renderer changes).

    python3 tools/compare_shots.py A_DIR B_DIR [--floor A2_DIR] [--out DIFF_DIR]

Each directory holds one run's captures (run_race.sh: frame-NNNNN.png, LARECOMP_WINDOW_SHOT). Frames present in both
are compared at 960x540:
  - SSIM over the whole image (ffmpeg's ssim filter),
  - block differences: both images averaged down to 192x108 blocks (one block = 1/192 of the width), the mean absolute
    RGB difference per block; the largest block and the number of blocks over 24 (of 255) show local defects (a
    missing texture, a black view, a wrong colour) that a whole-image score averages away.
Races are not frame-exact across runs (load times, item luck), so B's numbers mean little alone. --floor gives a
second run of A: A against A2 is the noise of two identical builds, and a frame of B is flagged when it differs from
A clearly more than that (SSIM more than 0.02 below the floor's lowest, or its largest block over 1.5x the floor's
largest and over 40). --out writes A | B | difference (x4) per frame.

Needs only python3 and ffmpeg.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

W, H = 960, 540         # compared size
BW, BH = 192, 108       # blocks
BLOCK_BAD = 24          # mean absolute difference (0-255) for a block to count as changed
FRAME = re.compile(r'(\d+)\.png$')


def frames(folder):
    out = {}
    for p in Path(folder).glob('*.png'):
        m = FRAME.search(p.name)
        if m: out[int(m.group(1))] = p
    return out


def ssim(a, b):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostdin', '-i', str(a), '-i', str(b), '-lavfi',
                        f'[0]scale={W}:{H},format=rgb24[a];[1]scale={W}:{H},format=rgb24[b];[a][b]ssim', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'SSIM .*All:([0-9.]+)', r.stderr)
    if not m: raise RuntimeError(f'ffmpeg ssim failed for {a} / {b}:\n{r.stderr[-1500:]}')
    return float(m.group(1))


def blocks(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(path), '-vf', f'scale={BW}:{BH}:flags=area,format=rgb24',
                        '-f', 'rawvideo', '-'], capture_output=True)
    if r.returncode or len(r.stdout) != BW * BH * 3: raise RuntimeError(f'ffmpeg could not read {path}: {r.stderr[-500:]!r}')
    return r.stdout


def block_diff(a, b):
    pa, pb = blocks(a), blocks(b)
    diffs = [(abs(pa[i] - pb[i]) + abs(pa[i + 1] - pb[i + 1]) + abs(pa[i + 2] - pb[i + 2])) / 3 for i in range(0, len(pa), 3)]
    return max(diffs), sum(d > BLOCK_BAD for d in diffs)


def compare(a, b):
    worst, changed = block_diff(a, b)
    return {'ssim': ssim(a, b), 'worst': worst, 'changed': changed}


def side_by_side(a, b, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', str(a), '-i', str(b), '-lavfi',
                    f'[0]scale={W}:{H},format=rgb24,split[a][a2];[1]scale={W}:{H},format=rgb24,split[b][b2];'
                    '[a2][b2]blend=all_mode=difference,lutrgb=r=val*4:g=val*4:b=val*4[d];[a][b][d]hstack=3', str(out)],
                   check=True)


def flagged(row, floor):
    if floor is None: return False
    return row['ssim'] < floor['ssim'] - 0.02 or (row['worst'] > 40 and row['worst'] > 1.5 * floor['worst'])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('a'); ap.add_argument('b')
    ap.add_argument('--floor', help='a second run of A (noise of identical builds)')
    ap.add_argument('--out', help='folder for A | B | difference images')
    args = ap.parse_args(argv)
    fa, fb = frames(args.a), frames(args.b)
    ff = frames(args.floor) if args.floor else {}
    common = sorted(set(fa) & set(fb))
    if not common:
        print('no frame captured in both runs', file=sys.stderr)
        return 2
    if args.out: Path(args.out).mkdir(parents=True, exist_ok=True)
    rows, floors = [], []
    for f in common:
        row = compare(fa[f], fb[f])
        floor = compare(fa[f], ff[f]) if f in ff else None
        rows.append((f, row, floor))
        if floor: floors.append(floor)
        if args.out: side_by_side(fa[f], fb[f], Path(args.out)/f'cmp-{f:05d}.png')
    # The floor: the worst A-vs-A2 frame (any frame may hold a crowd of karts one run has and the other not)
    floor_all = ({'ssim': min(x['ssim'] for x in floors), 'worst': max(x['worst'] for x in floors)} if floors else None)
    print('frame   ssim(A,B)  worst block  blocks>%d   | ssim(A,A2)  worst  blocks   flag' % BLOCK_BAD)
    bad = 0
    for f, row, floor in rows:
        flag = flagged(row, floor_all)
        bad += flag
        fl = f"| {floor['ssim']:.4f}     {floor['worst']:5.1f}  {floor['changed']:6d}" if floor else '|'
        print(f"{f:5d}   {row['ssim']:.4f}     {row['worst']:5.1f}        {row['changed']:6d}     {fl}   {'CHECK' if flag else ''}")
    if floor_all:
        print(f"floor (A vs A2, worst frame): ssim {floor_all['ssim']:.4f}, worst block {floor_all['worst']:.1f}")
        print(f'{bad} of {len(rows)} frames differ from A clearly more than a second run of A does')
    else:
        print('no floor run: the numbers above include the ordinary run-to-run differences')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
