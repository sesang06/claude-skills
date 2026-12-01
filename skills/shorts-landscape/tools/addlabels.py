"""Add 186-style game-title labels (Korean release names) over game footage in '(가로)' sequences.

usage: python addlabels.py <in.prproj> <out.prproj> <reference.prproj> [--dry] [--only=NNN,NNN]
  reference.prproj must contain '노가다를 없애는 게임의 보상 설계법 (가로)' with its game labels (the template).
  gametitles.json maps a footage file name -> Korean title. Only mapped files get a label.

Rules (user, 2026-10-18, after the labels they made in 154-186):
  - one label per stretch of game footage; consecutive clips of the same game share one label
  - when footage overlaps on several tracks, the topmost mapped clip decides the title
  - stretches shorter than 0.5 s are ignored
  - sequences that already have labels are left as they are
  - labels go on a track above every game clip, below the long-form title, free over all label stretches
The template label (track item + its graphic master clip) is imported once from the reference; every label is
a clone of it with its own text blob (fb.py), Start/End and clip Out point. Orphaned hashes are re-hydrated.
"""
import sys, os, gzip, re, base64, uuid, json, copy
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
DRY = '--dry' in sys.argv
ONLY = set(opt['only'].split(',')) if 'only' in opt else None
IN, OUT, REFP = args[0], args[1], args[2]
REF = '노가다를 없애는 게임의 보상 설계법 (가로)'
TITLES = json.load(open(os.path.join(here, 'gametitles.json'), encoding='utf-8'))
MIN_LEN, MERGE_GAP = 0.5, 0.05
sys.stdout.reconfigure(encoding='utf-8')
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]

def load(path):
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', path, 'NUL']; exec(src, g); sys.argv = saved
    raw = gzip.open(path).read().decode('utf-8')
    g['blobs'] = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): g['blobs'].setdefault(m.group(1), m.group(2).strip())
    return g

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

def is_label(g, e):
    for ps in g['text_layers'](e):
        x, y = g['pt'](g['get_static'](g['pget'](ps, '위치')))
        if g['near'](x, 51 / 1920, 0.003) and g['near'](y, 240 / 1080, 0.003): return ps
    return None

def is_title(g, e):
    for ps in g['text_layers'](e):
        x, y = g['pt'](g['get_static'](g['pget'](ps, '위치')))
        if abs(x - 0.5) < 0.003 and abs(y - 146 / 1080) < 0.003: return True
    return False

def video_tracks(g, seq):
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = g['ref'](tg.find('Second'))
        if gg is not None and gg.tag == 'VideoTrackGroup':
            return [g['ref'](t) for t in gg.findall('TrackGroup/Tracks/Track')]
    return []

def items_of(g, track):
    out = []
    for it in track.findall('.//TrackItems/TrackItem'):
        e = g['ref'](it)
        if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
        st = int(e.findtext('ClipTrackItem/TrackItem/Start') or 0); en = int(e.findtext('ClipTrackItem/TrackItem/End'))
        out.append((st, en, e, it))
    return out

# ---------------- template from the reference
gr = load(REFP)
rpi = next(e for e in gr['pis'].values() if e.tag == 'ClipProjectItem' and gr['nm'](e) == REF and gr['seq_of_item'](e) is not None)
tmpl = None
for tr in video_tracks(gr, gr['seq_of_item'](rpi)):
    for st, en, e, it in items_of(gr, tr):
        if tmpl is None and is_label(gr, e) is not None: tmpl = e
assert tmpl is not None
STOP = {'ClipProjectItem', 'BinProjectItem', 'RootProjectItem', 'Sequence', 'Project', 'VideoClipTrack', 'VideoTrackGroup'}
closure, stack, seen = [], [tmpl], set()
while stack:
    el = stack.pop()
    if id(el) in seen: continue
    seen.add(id(el)); closure.append(el)
    for s in el.iter():
        if s is el: continue
        t = gr['byid'].get(s.attrib['ObjectRef']) if 'ObjectRef' in s.attrib else gr['byuid'].get(s.attrib['ObjectURef']) if 'ObjectURef' in s.attrib else None
        if t is not None and t.tag not in STOP: stack.append(t)
lp = is_label(gr, tmpl)
sv0 = gr['pget'](lp, '소스 텍스트').find('StartKeyframeValue')
T_LABEL = fb.parse(base64.b64decode((sv0.text or '').strip() or gr['blobs'][sv0.attrib['BinaryHash']]))
T_RUNS = T_LABEL.fields[0].fields[0].items
print('template label', repr(''.join(r.fields[0].s for r in T_RUNS)), 'runs', len(T_RUNS), 'closure', len(closure))
ref_blobs = gr['blobs']
del gr

g = load(IN)
ref, byid, byuid, ET, root, TICKS = g['ref'], g['byid'], g['byuid'], g['ET'], g['root'], g['TICKS']

# ---------------- import the template closure once
idmap, uidmap, imported = {}, {}, []
for el in closure:
    if 'ObjectID' in el.attrib: idmap[el.attrib['ObjectID']] = g['new_id']()
    else:
        u = el.attrib['ObjectUID']
        if el.tag == 'StyleProjectItem' and u in byuid: uidmap[u] = u; continue   # same style already in this project
        uidmap[u] = str(uuid.uuid4())
for el in closure:
    if el.tag == 'StyleProjectItem' and uidmap.get(el.attrib.get('ObjectUID')) == el.attrib.get('ObjectUID'): continue
    c = copy.deepcopy(el)
    if 'ObjectID' in c.attrib: c.set('ObjectID', idmap[el.attrib['ObjectID']])
    else: c.set('ObjectUID', uidmap[el.attrib['ObjectUID']])
    for s in c.iter():
        if s is c: continue
        if 'ObjectRef' in s.attrib and s.attrib['ObjectRef'] in idmap: s.set('ObjectRef', idmap[s.attrib['ObjectRef']])
        if 'ObjectURef' in s.attrib and s.attrib['ObjectURef'] in uidmap: s.set('ObjectURef', uidmap[s.attrib['ObjectURef']])
        h = s.attrib.get('BinaryHash')
        if h and not (s.text or '').strip() and h not in g['blobs'] and h in ref_blobs: s.text = ref_blobs[h]
    imported.append(c)
missing = [s.attrib.get('ObjectRef') or s.attrib.get('ObjectURef') for c in imported for s in c.iter() if s is not c and
           (('ObjectRef' in s.attrib and s.attrib['ObjectRef'] not in idmap.values() and s.attrib['ObjectRef'] not in byid) or
            ('ObjectURef' in s.attrib and s.attrib['ObjectURef'] not in uidmap.values() and s.attrib['ObjectURef'] not in byuid))]
assert not missing, missing
style_note = [el.tag + (' (reused)' if uidmap.get(el.attrib.get('ObjectUID')) == el.attrib.get('ObjectUID') else ' (imported)') for el in closure if el.tag == 'StyleProjectItem']
g['register'](imported)   # in root and the id maps, so clone_graph can follow refs
TMPL = imported[0]
assert TMPL.tag == 'VideoClipTrackItem'

def make_label(text, st, en):
    """clone the imported template item; returns the new track item element"""
    clones, _, _ = g['clone_graph']([TMPL], set())
    g['register'](clones)
    e = clones[0]
    ti = e.find('ClipTrackItem/TrackItem')
    s_el = ti.find('Start')
    if st:
        if s_el is None:
            s_el = ET.Element('Start'); ti.insert(0, s_el)
        s_el.text = str(st)
    elif s_el is not None: ti.remove(s_el)
    ti.find('End').text = str(en)
    cl = ref(ref(e.find('ClipTrackItem/SubClip')).find('Clip'))
    ip = int(cl.findtext('Clip/InPoint') or 0)
    cl.find('Clip/OutPoint').text = str(ip + en - st)
    ps = is_label(g, e)
    sv = g['pget'](ps, '소스 텍스트').find('StartKeyframeValue')
    nt = copy.deepcopy(T_LABEL)
    runs = nt.fields[0].fields[0].items
    runs[0].fields[0] = fb.Str(text); del runs[1:]
    nb = fb.build(nt)
    assert fb.equal(fb.parse(nb), nt)
    sv.text = base64.b64encode(nb).decode(); sv.set('BinaryHash', new_hash(len(nb)))
    # hashed params other than the text: keep the hash, drop duplicated data (re-hydrated once at write)
    for c in clones:
        for s in c.iter():
            if s is not sv and 'BinaryHash' in s.attrib and (s.text or '').strip(): s.text = None
    return e

def add_track(seq):
    """append an empty video track (clone of the top track, items removed) to the sequence's video track group"""
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'VideoTrackGroup': continue
        lst = gg.find('TrackGroup/Tracks')
        last = ref(lst.findall('Track')[-1])
        n = len(lst.findall('Track'))
        nxt = gg.find('TrackGroup/NextTrackID')
        c = copy.deepcopy(last); c.set('ObjectUID', str(uuid.uuid4()))
        ct = c.find('ClipTrack')
        ct.find('Track/ID').text = nxt.text
        nxt.text = str(int(nxt.text) + 1)
        for path in ('Track/Index', 'ClipItems/Index', 'TransitionItems/Index'): ct.find(path).text = str(n)
        props = ct.find('Track/Node/Properties')
        if props is not None:
            if props.find('MZ.SourceTrackNumber') is not None: props.find('MZ.SourceTrackNumber').text = str(n)
            if props.find('MZ.SourceTrackState') is not None: props.find('MZ.SourceTrackState').text = '0'
        for part in ('ClipItems', 'TransitionItems'):
            el = ct.find(part); ti = el.find('TrackItems')
            if ti is not None: el.remove(ti)
        g['register']([c])
        ET.SubElement(lst, 'Track', {'Index': str(n), 'ObjectURef': c.attrib['ObjectUID']})
        return c
    raise RuntimeError('no video track group')

total, report = 0, []
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
for t in titles:
    num, name = t.split(' ', 1)
    if ONLY and num not in ONLY: continue
    for pi in [e for e in g['pis'].values() if e.tag == 'ClipProjectItem' and g['nm'](e) == name + ' (가로)' and g['seq_of_item'](e) is not None]:
        if name + ' (가로)' == REF: continue
        seq = g['seq_of_item'](pi)
        tracks = video_tracks(g, seq)
        occ = [items_of(g, tr) for tr in tracks]
        if any(is_label(g, e) is not None for its in occ for _, _, e, _ in its):
            report.append(f'{num} {name[:20]}: has labels, skipped'); continue
        title_tr = next((i for i, its in enumerate(occ) for _, _, e, _ in its if is_title(g, e)), None)
        games = []   # (start, end, track, title)
        unmapped = set()
        for i, its in enumerate(occ):
            for st, en, e, it in its:
                dims, fp, mcu, sub = g['item_media'](e)
                if not fp or fp == '<nested>': continue
                b = os.path.basename(fp.replace('\\', '/'))
                if b in TITLES: games.append((st, en, i, TITLES[b]))
        if not games:
            report.append(f'{num} {name[:20]}: no mapped game footage'); continue
        # topmost mapped clip per elementary segment
        cuts = sorted({x for st, en, _, _ in games for x in (st, en)})
        segs = []
        for a, b in zip(cuts, cuts[1:]):
            cover = [x for x in games if x[0] <= a and x[1] >= b]
            if not cover: continue
            top = max(cover, key=lambda x: x[2])
            if segs and segs[-1][2] == top[3] and a - segs[-1][1] <= MERGE_GAP * TICKS: segs[-1][1] = b
            else: segs.append([a, b, top[3], top[2]])
        segs = [s for s in segs if (s[1] - s[0]) / TICKS >= MIN_LEN]
        if not segs: report.append(f'{num} {name[:20]}: game stretches too short'); continue
        top_game = max(x[2] for x in games)
        def free(i):
            return all(not (st < s[1] and en > s[0]) for st, en, _, _ in occ[i] for s in segs)
        cands = [i for i in range(len(tracks) - 1, top_game, -1) if i != title_tr and (title_tr is None or i < title_tr)]
        target = next((i for i in cands if free(i)), None)
        added = ''
        if target is None:   # no free track: add one on top (labels sit at the left, the title at the top centre)
            tracks.append(add_track(seq)); target = len(tracks) - 1; added = ' (new track)'
        lst = tracks[target].find('.//TrackItems')
        if lst is None:   # empty track: ClipItems has no TrackItems list yet
            ci = tracks[target].find('ClipTrack/ClipItems')
            lst = ET.Element('TrackItems', {'Version': '1'}); ci.insert(0, lst)
        for s in segs:
            e = make_label(s[2], s[0], s[1])
            ET.SubElement(lst, 'TrackItem', {'Index': '0', 'ObjectRef': e.attrib['ObjectID']})
        entries = sorted(lst.findall('TrackItem'), key=lambda x: int(ref(x).findtext('ClipTrackItem/TrackItem/Start') or 0))
        for x in list(lst): lst.remove(x)
        for i, x in enumerate(entries): x.set('Index', str(i)); lst.append(x)
        total += len(segs)
        report.append(f'{num} {name[:20]}: V{target+1}{added} ' + ', '.join(f'{s[0]/TICKS:.1f}-{s[1]/TICKS:.1f} {s[2]}' for s in segs))
print('\n'.join(report))
print('labels added', total, '| style', style_note)
if not DRY and total:
    data = '<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')
    blobs = dict(ref_blobs); blobs.update(g['blobs'])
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
