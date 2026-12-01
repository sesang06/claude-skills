"""Copy scenes to <scene>-landscape.tsx/.meta, swapping only VIEW_W/VIEW_H (1080x1920 -> 1920x1080).
usage: python viewswap.py <scene path relative to src/scenes, without .tsx> ...
Prints the scene=landscape-scene pairs for mkland.py."""
import sys, os, re, shutil
SC = r'C:\Users\sesan\WebstormProjects\examples\examples\anniversary\src\scenes'
pairs = []
for name in sys.argv[1:]:
    src = os.path.join(SC, name + '.tsx'); dst = os.path.join(SC, name + '-landscape.tsx')
    if os.path.exists(dst): raise SystemExit('exists ' + dst)
    s = open(src, encoding='utf-8').read()
    pat = re.compile(r'const VIEW_W = 1080;(\s*)const VIEW_H = 1920;')
    assert len(pat.findall(s)) == 1, name
    s = pat.sub(lambda m: f'// Landscape (1920x1080) copy of {os.path.basename(name)}.tsx.\nconst VIEW_W = 1920;{m.group(1)}const VIEW_H = 1080;', s)
    open(dst, 'w', encoding='utf-8', newline='').write(s)
    if os.path.exists(src[:-4] + '.meta'): shutil.copy2(src[:-4] + '.meta', dst[:-4] + '.meta')
    pairs.append(f'{name}={name}-landscape')
print(' '.join(pairs))
