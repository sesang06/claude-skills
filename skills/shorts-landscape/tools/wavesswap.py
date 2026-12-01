"""Landscape copies of the waves scenes: literal 1080x1920 sizes (multi-line width/height props and
LineMaterial resolution) swapped to 1920x1080. Prints scene=landscape pairs for mkland.py."""
import os, re, shutil
SC = r'C:\Users\sesan\WebstormProjects\examples\examples\anniversary\src\scenes'
pairs = []
for name in ['waves/GerstnerWaveScene', 'waves/SSRWaterScene', 'waves/SineWaveScene', 'waves/SuperpositionScene']:
    src = os.path.join(SC, name + '.tsx'); dst = os.path.join(SC, name + '-landscape.tsx')
    if os.path.exists(dst): raise SystemExit('exists ' + dst)
    s = open(src, encoding='utf-8').read()
    s, a = re.subn(r'width=\{1080\}(\s*)height=\{1920\}', r'width={1920}\1height={1080}', s)
    s, b = re.subn(r'resolution\.set\(1080, 1920\)', 'resolution.set(1920, 1080)', s)
    open(dst, 'w', encoding='utf-8', newline='').write(f'// Landscape (1920x1080) copy of {os.path.basename(name)}.tsx.\n' + s)
    if os.path.exists(src[:-4] + '.meta'): shutil.copy2(src[:-4] + '.meta', dst[:-4] + '.meta')
    print(f'# {name}: rect {a}, resolution {b}', file=__import__('sys').stderr)
    pairs.append(f'{name}={name}-landscape')
print(' '.join(pairs))
