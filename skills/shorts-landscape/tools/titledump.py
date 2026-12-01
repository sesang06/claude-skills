"""usage: titledump.py <prproj> <outdir> <seq title> ...   -- write each title blob to <outdir>/<n>.bin and a hexdump."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
PRJ0, OUTDIR = sys.argv[1], sys.argv[2]
NAMES = sys.argv[3:]
src = open(os.path.join(here, 'titlecmp.py'), encoding='utf-8').read().split("refb = title_blob")[0]
sys.argv = ['x', PRJ0]
exec(src)
os.makedirs(OUTDIR, exist_ok=True)
def hexdump(b, w=16):
    return '\n'.join(f'{i:04x}  {b[i:i+w].hex(" "):47}  {"".join(chr(c) if 32 <= c < 127 else "." for c in b[i:i+w])}' for i in range(0, len(b), w))
for n in NAMES:
    r = title_blob(n + ' (가로)')
    if r is None: print('none', n); continue
    b = r[0]
    num = n[:20].replace(' ', '_')
    open(os.path.join(OUTDIR, num + '.bin'), 'wb').write(b)
    open(os.path.join(OUTDIR, num + '.hex.txt'), 'w', encoding='utf-8').write(hexdump(b))
    print(n, len(b))
