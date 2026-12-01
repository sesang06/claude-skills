"""Create src/projects/<p>-landscape.ts/.meta from <p>.ts/.meta (originals untouched).
usage: python mkland.py <project> [scene=landscape-scene ...]
  scene=landscape-scene : replace the import '../scenes/<scene>?scene' by '../scenes/<landscape-scene>?scene'
Scenes that need no layout change are reused as-is. The meta gets size 1920x1080.
"""
import sys, os, json, re
ANN = r'C:\Users\sesan\WebstormProjects\examples\examples\anniversary'
p = sys.argv[1]
reps = dict(a.split('=', 1) for a in sys.argv[2:])
src_ts = os.path.join(ANN, 'src', 'projects', p + '.ts')
dst_ts = os.path.join(ANN, 'src', 'projects', p + '-landscape.ts')
src_meta = src_ts[:-3] + '.meta'; dst_meta = dst_ts[:-3] + '.meta'
for f in (dst_ts, dst_meta):
    if os.path.exists(f): raise SystemExit('exists: ' + f)
ts = open(src_ts, encoding='utf-8').read()
for a, b in reps.items():
    pat = f"'../scenes/{a}?scene'"
    assert pat in ts, pat
    ts = ts.replace(pat, f"'../scenes/{b}?scene'")
ts = f'// Landscape (1920x1080) copy of {p}.ts for long-form use; the original project is unchanged.\n' + ts
open(dst_ts, 'w', encoding='utf-8', newline='\n').write(ts)
meta = json.load(open(src_meta, encoding='utf-8'))
meta['shared']['size'] = {'x': 1920, 'y': 1080}
json.dump(meta, open(dst_meta, 'w', encoding='utf-8', newline='\n'), indent=2)
print('wrote', dst_ts, dst_meta, 'fps', meta.get('rendering', {}).get('fps'), 'rs', meta.get('rendering', {}).get('resolutionScale'))
