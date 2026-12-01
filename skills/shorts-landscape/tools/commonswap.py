"""Landscape copies of scenes (and the shared modules that define their frame size).
usage: python commonswap.py --common=a,b,... <scene> ...
  a,b: shared module paths rel. to src/scenes without extension (e.g. hitboxes/common, common/ddaVisuals)
- <module>-landscape.tsx: *VIEW_W/*VIEW_H (=1080/1920) swapped to 1920x1080 (skipped if it exists)
- <scene>-landscape.tsx/.meta: imports of those modules re-pointed to the landscape copies,
  literal width={1080} height={1920} full-frame rects swapped, own VIEW_W/VIEW_H swapped.
Prints scene=landscape pairs for mkland.py. Edit the produced copies further for real relayouts."""
import sys, os, re, shutil
SC = r'C:\Users\sesan\WebstormProjects\examples\examples\anniversary\src\scenes'
commons = []
for a in sys.argv[1:]:
    if a.startswith('--common='): commons += [c for c in a.split('=', 1)[1].split(',') if c]
scenes = [a for a in sys.argv[1:] if not a.startswith('--')]

def swap_sizes(s):
    n = 0
    for a, b in ((r'(\b\w*VIEW_W\s*=\s*)1080\b', r'\g<1>1920'), (r'(\b\w*VIEW_H\s*=\s*)1920\b', r'\g<1>1080')):
        s, k = re.subn(a, b, s); n += k
    s2 = s.replace('width={1080} height={1920}', 'width={1920} height={1080}')
    return s2, n + (s2 != s)

def repoint(s, src_file):
    k = 0
    for c in commons:
        rel = os.path.relpath(os.path.join(SC, c), os.path.dirname(src_file)).replace(os.sep, '/')
        if not rel.startswith('.'): rel = './' + rel
        s, n = re.subn(r"(from\s+')" + re.escape(rel) + r"(')", r'\g<1>' + rel + r'-landscape\g<2>', s); k += n
    return s, k

for c in commons:
    src = os.path.join(SC, c + '.tsx'); dst = os.path.join(SC, c + '-landscape.tsx')
    if os.path.exists(dst): continue
    s = open(src, encoding='utf-8').read()
    s, n = swap_sizes(s)
    s, k = repoint(s, src)
    open(dst, 'w', encoding='utf-8', newline='').write(f'// Landscape (1920x1080) copy of {os.path.basename(c)}.tsx.\n' + s)
    print(f'# {c}-landscape: sizes {n}, imports {k}', file=sys.stderr)
pairs = []
for sc in scenes:
    src = os.path.join(SC, sc + '.tsx'); dst = os.path.join(SC, sc + '-landscape.tsx')
    if os.path.exists(dst): raise SystemExit('exists ' + dst)
    s = open(src, encoding='utf-8').read()
    s, k = repoint(s, src)
    s, n = swap_sizes(s)
    open(dst, 'w', encoding='utf-8', newline='').write(f'// Landscape (1920x1080) copy of {os.path.basename(sc)}.tsx.\n' + s)
    if os.path.exists(src[:-4] + '.meta'): shutil.copy2(src[:-4] + '.meta', dst[:-4] + '.meta')
    print(f'# {sc}-landscape: imports {k}, sizes {n}', file=sys.stderr)
    pairs.append(f'{sc}={sc}-landscape')
print(' '.join(pairs))
