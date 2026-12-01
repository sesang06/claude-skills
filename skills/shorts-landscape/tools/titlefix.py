"""Give long-form titles the 186 (가로) title look (semi-transparent black rounded background box).

usage: python titlefix.py <in.prproj> <out.prproj> <template.prproj> [lo hi] [--dry]
  template.prproj must contain '노가다를 없애는 게임의 보상 설계법 (가로)' (the user-made reference).
For every '<title> (가로)' sequence numbered lo..hi, the title text layer (layer position (0.5, 146/1080)) gets the
root fields of the reference title blob that carry the background: 17 (colour), 18 (enabled), 20 (size),
34 (corner radius). Text, runs, fonts and colours of the title itself are untouched. The blob is rebuilt with
fb.build(), stored with a new BinaryHash; orphaned hashes are re-hydrated from the input file.
"""
import sys, os, gzip, re, base64, uuid, json, copy
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DRY = '--dry' in sys.argv
IN, OUT, TPL = args[0], args[1], args[2]
lo = int(args[3]) if len(args) > 3 else 0
hi = int(args[4]) if len(args) > 4 else 999
BG_FIELDS = (17, 18, 20, 34)
REF = '노가다를 없애는 게임의 보상 설계법 (가로)'
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]

def load(path):
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', path, 'NUL']
    exec(src, g)
    sys.argv = saved
    return g

def title_param(g, seqname):
    ref, pis, nm, seq_of_item = g['ref'], g['pis'], g['nm'], g['seq_of_item']
    pi = next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == seqname and seq_of_item(e) is not None), None)
    if pi is None: return []
    seq = seq_of_item(pi)
    out = []
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'VideoTrackGroup': continue
        for tr in gg.findall('TrackGroup/Tracks/Track'):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                for co in g['components'](e):
                    if co is None: continue
                    ps = g['params'](co)
                    pos = g['pget'](ps, '위치'); st = g['pget'](ps, '소스 텍스트')
                    if pos is None or st is None: continue
                    x, y = g['pt'](g['get_static'](pos))
                    if abs(x - 0.5) < 0.003 and abs(y - 146 / 1080) < 0.003:
                        out.append(st)
    return out

def blobmap(raw):
    d = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): d.setdefault(m.group(1), m.group(2).strip())
    return d

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

sys.stdout.reconfigure(encoding='utf-8')
# reference fields
gt = load(TPL)
tblobs = blobmap(gzip.open(TPL).read().decode('utf-8'))
rp = title_param(gt, REF)[0].find('StartKeyframeValue')
ref_tree = fb.parse(base64.b64decode((rp.text or '').strip() or tblobs[rp.attrib['BinaryHash']]))
ref_root = ref_tree.fields[0]
BG = {k: copy.deepcopy(ref_root.fields[k]) for k in BG_FIELDS}
print('reference background fields:', {k: v for k, v in BG.items()})

g = load(IN)
raw_in = gzip.open(IN).read().decode('utf-8')
blobs = blobmap(raw_in)
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
changed = 0
for t in titles:
    num, name = t.split(' ', 1)
    if not (lo <= int(num.split('-')[0]) <= hi): continue
    params = title_param(g, name + ' (가로)')
    if not params: continue
    for st in params:
        sv = st.find('StartKeyframeValue')
        data = (sv.text or '').strip() or blobs.get(sv.attrib.get('BinaryHash'))
        b = base64.b64decode(data)
        tree = fb.parse(b)
        root = tree.fields[0]
        if all(k in root.fields and fb.equal(root.fields[k], BG[k]) for k in BG_FIELDS):
            print(num, 'already has the background'); continue
        if st.find('Keyframes') is not None and (st.findtext('Keyframes') or '').strip():
            print(num, '!! text keyframes present, skipped'); continue
        for k in BG_FIELDS: root.fields[k] = copy.deepcopy(BG[k])
        nb = fb.build(tree)
        assert fb.equal(fb.parse(nb), tree)
        sv.text = base64.b64encode(nb).decode()
        sv.set('BinaryHash', new_hash(len(nb)))
        changed += 1
        print(num, name[:22], 'title background added', len(b), '->', len(nb))
print('changed', changed)
if not DRY and changed:
    ET = g['ET']
    data = '<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(g['root'], encoding='unicode')
    # re-hydrate hashes whose data-bearing element was replaced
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
    with gzip.open(OUT, 'wb') as f: f.write(data.encode('utf-8'))
    print('WROTE', OUT)
