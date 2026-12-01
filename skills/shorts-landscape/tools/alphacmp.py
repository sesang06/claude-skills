"""usage: alphacmp.py <portrait dir> <landscape dir> [step] -- alpha coverage per frame, flags mismatches."""
import sys, os, warnings
warnings.filterwarnings('ignore')
from PIL import Image
P, L = sys.argv[1], sys.argv[2]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 30
def cov(path):
    if not os.path.exists(path): return None
    try: a = Image.open(path).getchannel('A').resize((64, 64))
    except Exception: return -1  # unreadable/corrupt
    return sum(1 for v in a.getdata() if v > 20)
n = len(os.listdir(P)); bad = 0
for f in range(0, n, step):
    a, b = cov(os.path.join(P, f'{f:06d}.png')), cov(os.path.join(L, f'{f:06d}.png'))
    flag = '  <-- corrupt' if -1 in (a, b) else '' if a is not None and b is not None and (a == 0) == (b == 0) and (a == 0 or 0.5 < b / a < 2) else '  <-- mismatch'
    bad += bool(flag)
    if flag or f % (step * 10) == 0: print(f, a, b, flag)
print('frames', n, 'mismatches', bad)
