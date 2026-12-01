"""Landscape (1920x1080) copy of a Motion Canvas project, originals untouched.
usage: python autoland.py <project> [--dry]
- every scene of src/projects/<project>.ts and, recursively, every local module it imports that contains a
  portrait-size hint gets a '<name>-landscape.tsx' copy (an existing copy is reused, never overwritten);
- in the copies: VIEW_W/VIEW_H style constants, width={1080} height={1920} props, 1080 / 1920 camera aspects,
  LineMaterial resolution.set(1080, 1920) and Three canvases are swapped to 1920x1080, and imports of copied
  modules are re-pointed to their landscape copies;
- writes src/projects/<project>-landscape.ts/.meta (size 1920x1080) via the same rules as mkland.py.
Layouts that hard-code positions still need a manual pass after a test render."""
import sys, os, re, json, shutil
ANN = r'C:\Users\sesan\WebstormProjects\examples\examples\anniversary\src'
SC = os.path.join(ANN, 'scenes')
P = sys.argv[1]
DRY = '--dry' in sys.argv
HINT = re.compile(r'\b\w*(VIEW|VIEWPORT|SCREEN|FRAME|CANVAS)_?(W|WIDTH|H|HEIGHT)\s*=\s*(1080|1920)\b'
                  r'|width=\{1080\}\s*height=\{1920\}|1080\s*/\s*1920|resolution\.set\(\s*1080\s*,\s*1920\s*\)'
                  r'|\b(WIDTH|HEIGHT)\s*=\s*(1080|1920)\b')

def resolve(from_file, spec):
    base = os.path.normpath(os.path.join(os.path.dirname(from_file), spec))
    for ext in ('.tsx', '.ts'):
        if os.path.exists(base + ext): return base + ext
    return None

def swap(s):
    n = 0
    def sub(pat, rep, s):
        nonlocal n
        s, k = re.subn(pat, rep, s); n += k; return s
    s = sub(r'(\b\w*(?:VIEW|VIEWPORT|SCREEN|FRAME|CANVAS)_?(?:W|WIDTH)\s*=\s*)1080\b', r'\g<1>1920', s)
    s = sub(r'(\b\w*(?:VIEW|VIEWPORT|SCREEN|FRAME|CANVAS)_?(?:H|HEIGHT)\s*=\s*)1920\b', r'\g<1>1080', s)
    s = sub(r'(\bWIDTH\s*=\s*)1080\b', r'\g<1>1920', s)
    s = sub(r'(\bHEIGHT\s*=\s*)1920\b', r'\g<1>1080', s)
    s = sub(r'width=\{1080\}(\s*)height=\{1920\}', r'width={1920}\1height={1080}', s)
    s = sub(r'\b1080(\s*)/(\s*)1920\b', r'1920\g<1>/\g<2>1080', s)  # \2 + '1080' was read as octal \210
    s = sub(r'resolution\.set\(\s*1080\s*,\s*1920\s*\)', 'resolution.set(1920, 1080)', s)
    return s, n

# collect: scenes + local modules (recursively) that need a landscape copy
ts_path = os.path.join(ANN, 'projects', P + '.ts')
ts = open(ts_path, encoding='utf-8').read()
scenes = re.findall(r"'\.\./scenes/([^?']+)\?scene'", ts)
need, seen = set(), set()

def needs_copy(path):
    """a module needs a copy if it has a size hint itself or imports a module that needs one"""
    if path in seen: return path in need
    seen.add(path)
    s = open(path, encoding='utf-8').read()
    hit = bool(HINT.search(s))
    for spec in re.findall(r"from '(\.[^'?]+)'", s):
        dep = resolve(path, spec)
        if dep and not dep.endswith('-landscape.tsx') and needs_copy(dep): hit = True
    if hit: need.add(path)
    return hit

scene_files = []
for sc in scenes:
    f = resolve(os.path.join(SC, 'x'), './' + sc)
    scene_files.append((sc, f)); needs_copy(f)
for sc, f in scene_files: need.add(f)  # every scene gets a copy (project points at copies)

def land(path): return path[:-len(os.path.splitext(path)[1])] + '-landscape' + os.path.splitext(path)[1]
for path in sorted(need):
    dst = land(path)
    if os.path.exists(dst): print('  reuse', os.path.relpath(dst, SC)); continue
    s = open(path, encoding='utf-8').read()
    k = 0
    def rep(m):
        global k
        dep = resolve(path, m.group(2))
        if dep in need:
            k += 1; return m.group(1) + m.group(2) + '-landscape' + m.group(3)
        return m.group(0)
    s = re.sub(r"(from ')(\.[^'?]+)(')", rep, s)
    s, n = swap(s)
    print(f'  copy {os.path.relpath(dst, SC)}: imports {k}, sizes {n}')
    if not DRY:
        open(dst, 'w', encoding='utf-8', newline='').write(f'// Landscape (1920x1080) copy of {os.path.basename(path)}.\n' + s)
        meta = os.path.splitext(path)[0] + '.meta'
        if os.path.exists(meta): shutil.copy2(meta, os.path.splitext(dst)[0] + '.meta')

out_ts = os.path.join(ANN, 'projects', P + '-landscape.ts')
if os.path.exists(out_ts): print('  project exists', out_ts); raise SystemExit
nts = ts
for sc, f in scene_files: nts = nts.replace(f"'../scenes/{sc}?scene'", f"'../scenes/{sc}-landscape?scene'")
nts = f'// Landscape (1920x1080) copy of {P}.ts for long-form use; the original project is unchanged.\n' + nts
meta = json.load(open(ts_path[:-3] + '.meta', encoding='utf-8'))
meta['shared']['size'] = {'x': 1920, 'y': 1080}
if not DRY:
    open(out_ts, 'w', encoding='utf-8', newline='\n').write(nts)
    json.dump(meta, open(out_ts[:-3] + '.meta', 'w', encoding='utf-8', newline='\n'), indent=2)
print('project', P + '-landscape', 'scenes', len(scene_files), 'fps', meta.get('rendering', {}).get('fps'))
