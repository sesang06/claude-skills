"""Set every run of the long-form title in every '(가로)' sequence to one font size.

usage: python titlesize.py <in.prproj> <out.prproj> [--size=211] [--dry]
Title = text layer at (0.5, 146/1080). Each run's size (run[1][1], float) is set to --size; text, colours,
background box and everything else stay. Blob rebuilt with fb.py, new BinaryHash, orphans re-hydrated.
"""
import sys, os, gzip, re, base64, uuid, struct
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
DRY = '--dry' in sys.argv
IN_, OUT_ = args
SIZE = float(opt.get('size', 211))
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', IN_, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(IN_).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

def f32(r): return struct.unpack('<f', r.b)[0] if isinstance(r, fb.Raw) and len(r.b) == 4 else None

changed = 0
for pi in sorted([e for e in pis.values() if e.tag == 'ClipProjectItem' and (nm(e) or '').endswith(SUFFIX) and seq_of_item(e) is not None], key=nm):
    seq = seq_of_item(pi)
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'VideoTrackGroup': continue
        for tr in gg.findall('TrackGroup/Tracks/Track'):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                for ps in text_layers(e):
                    x, y = pt(get_static(pget(ps, '위치')))
                    if not (near(x, 0.5, 0.003) and near(y, 146 / 1080, 0.003)): continue
                    sv = pget(ps, '소스 텍스트').find('StartKeyframeValue')
                    d = (sv.text or '').strip() or blobs.get(sv.attrib.get('BinaryHash'))
                    tree = fb.parse(base64.b64decode(d))
                    runs = tree.fields[0].fields[0].items
                    before = [round(f32(r.fields[1].fields.get(1)) or 0, 2) for r in runs]
                    if all(abs(b - SIZE) < 1e-3 for b in before): continue
                    for r in runs: r.fields[1].fields[1] = fb.Raw(struct.pack('<f', SIZE))
                    nb = fb.build(tree)
                    assert fb.equal(fb.parse(nb), tree)
                    sv.text = base64.b64encode(nb).decode(); sv.set('BinaryHash', new_hash(len(nb)))
                    changed += 1
                    print(f'{nm(pi)[:30]}: {before} -> {SIZE:g}')
print('titles changed', changed)
if not DRY and changed:
    data = '<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')
    have = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', data))
    orph = set(re.findall(r'BinaryHash="([^"]+)"', data)) - have
    fixed = set()
    def sub(m):
        h = m.group(3)
        if h in orph and h not in fixed and h in blobs:
            fixed.add(h); return f'<{m.group(1)}{m.group(2)}BinaryHash="{h}">{blobs[h]}</{m.group(1)}>'
        return m.group(0)
    data = re.sub(r'<(\w+)([^<>]*?)BinaryHash="([^"]+)"(\s*/>|>\s*</\w+>)', sub, data)
    print('orphans', len(orph), 'rehydrated', len(fixed))
    ET.fromstring(data.encode('utf-8'))
    with gzip.open(OUT_, 'wb') as f: f.write(data.encode('utf-8'))
    print('WROTE', OUT_)
