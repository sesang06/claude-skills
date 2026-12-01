"""Normalise every text in '(가로)' sequences to the 186 (가로) reference look.

usage: python textnorm.py <in.prproj> <out.prproj> <reference.prproj> [--dry]
  reference.prproj must contain '노가다를 없애는 게임의 보상 설계법 (가로)'.

  - long-form title (text layer at (0.5, 146/1080)): rebuilt from the reference title blob; run 0 (white) gets
    the first part + one space, run 1 (yellow) the second part. Same font sizes (194.72 / 211.34), background
    box, stroke etc. as 186.
  - captions: rebuilt from the reference caption blob (new caption format: bottom position, black box) with the
    cue's text. Converts old-format captions too.
  - other text layers (emphasis words, game titles): only whitespace is normalised (no double spaces, no spaces
    around line breaks, no leading/trailing spaces, one space between runs).
Whitespace rule: runs of spaces -> one space; spaces next to a line break removed; text stripped.
"""
import sys, os, gzip, re, base64, uuid, copy, struct
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DRY = '--dry' in sys.argv
IN, OUT, REFP = args[0], args[1], args[2]
REF = '노가다를 없애는 게임의 보상 설계법 (가로)'
sys.stdout.reconfigure(encoding='utf-8')
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]

def load(path):
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', path, 'NUL']; exec(src, g); sys.argv = saved
    raw = gzip.open(path).read().decode('utf-8')
    g['blobs'] = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): g['blobs'].setdefault(m.group(1), m.group(2).strip())
    return g

def ws(s):
    s = re.sub(r'[ \t ]+', ' ', s)
    s = re.sub(r' *([\r\n]+) *', r'\1', s)
    return s.strip()

def runs(tree):
    v = tree.fields[0].fields.get(0)
    return v.items if isinstance(v, fb.Vec) else []

def items(g, seq):
    """yield ('cap', FormattedTextData el) and ('text', StartKeyframeValue el, x, y) for a sequence"""
    ref = g['ref']
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None: continue
        if gg.tag == 'DataTrackGroup':
            for tr in gg.findall('TrackGroup/Tracks/Track'):
                for it in ref(tr).findall('.//TrackItems/TrackItem'):
                    e = ref(it)
                    if e is None or e.tag != 'CaptionDataClipTrackItem': continue
                    blk = ref(e.find('BlockVector/BlockVectorItem'))
                    f = blk.find('FormattedTextData') if blk is not None else None
                    if f is not None: yield ('cap', f, None, None)
        elif gg.tag == 'VideoTrackGroup':
            for tr in gg.findall('TrackGroup/Tracks/Track'):
                for it in ref(tr).findall('.//TrackItems/TrackItem'):
                    e = ref(it)
                    if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                    for co in g['components'](e):
                        if co is None: continue
                        ps = g['params'](co)
                        pos = g['pget'](ps, '위치'); st = g['pget'](ps, '소스 텍스트')
                        if pos is None or st is None: continue
                        sv = st.find('StartKeyframeValue')
                        if sv is None: continue
                        x, y = g['pt'](g['get_static'](pos))
                        yield ('text', sv, x, y)

def blob_of(g, el):
    d = (el.text or '').strip() or g['blobs'].get(el.attrib.get('BinaryHash'))
    return base64.b64decode(d) if d else None

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

def seq_by_name(g, name):
    pi = next((e for e in g['pis'].values() if e.tag == 'ClipProjectItem' and g['nm'](e) == name and g['seq_of_item'](e) is not None), None)
    return g['seq_of_item'](pi) if pi is not None else None

# ---------------- templates from the reference sequence
gr = load(REFP)
rs = seq_by_name(gr, REF)
T_TITLE = T_CAP = None
for kind, el, x, y in items(gr, rs):
    if kind == 'cap' and T_CAP is None: T_CAP = fb.parse(blob_of(gr, el))
    if kind == 'text' and abs(x - 0.5) < 0.003 and abs(y - 146 / 1080) < 0.003: T_TITLE = fb.parse(blob_of(gr, el))
assert T_TITLE is not None and T_CAP is not None
assert len(runs(T_TITLE)) == 2 and len(runs(T_CAP)) == 1
del gr

g = load(IN)
counts = {'title': 0, 'cap': 0, 'text': 0}
seqs = sorted((g['nm'](e), e) for e in g['pis'].values() if e.tag == 'ClipProjectItem' and (g['nm'](e) or '').endswith(' (가로)') and g['seq_of_item'](e) is not None)
for name, pi in seqs:
    if name == REF: print(name, ': reference, left as is'); continue
    seq = g['seq_of_item'](pi)
    n = {'title': 0, 'cap': 0, 'text': 0}; notes = []
    for kind, el, x, y in items(g, seq):
        b = blob_of(g, el)
        if b is None: continue
        tree = fb.parse(b)
        rr = runs(tree)
        texts = [r.fields[0].s if 0 in r.fields else '' for r in rr]
        if kind == 'cap':
            text = ws(' '.join(texts))
            nt = copy.deepcopy(T_CAP); runs(nt)[0].fields[0] = fb.Str(text)
            what = 'cap'
        elif abs(x - 0.5) < 0.003 and abs(y - 146 / 1080) < 0.003:
            if len(texts) != 2:
                notes.append(f'title has {len(texts)} runs {texts!r}, skipped'); continue
            a, c = ws(texts[0]), ws(texts[1])
            nt = copy.deepcopy(T_TITLE)
            runs(nt)[0].fields[0] = fb.Str(a + ' '); runs(nt)[1].fields[0] = fb.Str(c)
            for r in runs(nt): r.fields[1].fields[1] = fb.Raw(struct.pack('<f', 211.0))  # one title size (user 2026-10-18)
            what = 'title'
        else:
            if not -0.05 <= x <= 1.05 or not ''.join(texts).strip(): continue
            new = []
            for i, t in enumerate(texts):
                s = re.sub(r'[ \t ]+', ' ', t)
                s = re.sub(r' *([\r\n]+) *', r'\1', s)
                if i == 0: s = s.lstrip()
                elif new and new[-1].endswith((' ', '\r', '\n')): s = s.lstrip(' ')
                if i == len(texts) - 1: s = s.rstrip()
                new.append(s)
            if new == texts: continue
            nt = copy.deepcopy(tree)
            for r, s in zip(runs(nt), new): r.fields[0] = fb.Str(s)
            what = 'text'
        if fb.equal(nt, tree): continue
        nb = fb.build(nt)
        assert fb.equal(fb.parse(nb), nt)
        el.text = base64.b64encode(nb).decode()
        el.set('BinaryHash', new_hash(len(nb)))
        n[what] += 1
    for k in n: counts[k] += n[k]
    print(f'{name[:30]}: title {n["title"]} captions {n["cap"]} other texts {n["text"]}' + (' | ' + '; '.join(notes) if notes else ''))
print('total', counts)
if not DRY:
    ET = g['ET']
    data = '<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(g['root'], encoding='unicode')
    blobs = g['blobs']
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
