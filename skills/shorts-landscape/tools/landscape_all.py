"""Landscape (1920x1080) copies of shorts sequences inside a Premiere project (2026 format).

usage:
  python landscape_all.py clone <in.prproj> <out.prproj> [--titles a.json] [--dry]
      For every short title (export_list.json, or the given list) that has no '<title> (가로)' sequence
      yet, clone the sequence graph, resize it to 1920x1080 and re-lay out clips, graphics and captions.
  python landscape_all.py swap <in.prproj> <out.prproj> <swaps.json> [--dry]
      swaps.json: {"<title>": {"<old clip file name>": "<new media path>"}}. In '<title> (가로)', every
      track item using the old clip is re-pointed to a new project item for the new (landscape) media
      and set to 100% / centered.
Original sequences, clips and media are never modified.
"""
import sys, os, gzip, copy, uuid, json, base64, struct, re
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
FLAGS = [a for a in sys.argv[1:] if a.startswith('--')]
DRY = '--dry' in FLAGS
MODE, SRC, OUT = ARGS[0], ARGS[1], ARGS[2]
TICKS = 254016000000
BS = chr(92)
PW, PH, LW, LH = 1080, 1920, 1920, 1080
SUFFIX = ' (가로)'

root = ET.fromstring(gzip.open(SRC).read())
byid = {e.attrib['ObjectID']: e for e in root if 'ObjectID' in e.attrib}
byuid = {e.attrib['ObjectUID']: e for e in root if 'ObjectUID' in e.attrib}
def ref(el):
    if el is None: return None
    r = el.attrib.get('ObjectRef'); u = el.attrib.get('ObjectURef')
    return byid.get(r) if r else byuid.get(u)
def nm(e):
    n = e.find('ProjectItem/Name'); return n.text if n is not None else None
pis = {u: e for u, e in byuid.items() if e.tag in ('ClipProjectItem', 'BinProjectItem', 'RootProjectItem')}
parent = {}
for u, e in pis.items():
    c = e.find('ProjectItemContainer')
    if c is not None:
        for it in c.findall('Items/Item'): parent[it.attrib['ObjectURef']] = u

def seq_of_item(pi):
    mc = ref(pi.find('MasterClip'))
    if mc is None: return None
    for c in mc.findall('Clips/Clip'):
        cl = ref(c)
        src = ref(cl.find('.//Source')) if cl is not None else None
        if src is not None and src.tag == 'VideoSequenceSource': return ref(src.find('.//Sequence'))
    return None

def media_of(pi):
    mc = ref(pi.find('MasterClip'))
    for c in mc.findall('Clips/Clip'):
        cl = ref(c); s = ref(cl.find('.//Source')) if cl is not None else None
        if s is None: continue
        for m in s.iter('Media'):
            me = ref(m)
            if me is not None and me.find('FilePath') is not None: return me
    return None

SHARED_TAGS = {'ClipProjectItem', 'BinProjectItem', 'RootProjectItem', 'StyleProjectItem', 'MasterClip', 'Media', 'Sequence', 'Project'}
next_id = max(int(k) for k in byid) + 1
def new_id():
    global next_id
    next_id += 1
    return str(next_id - 1)

def clone_graph(start_list, own_uids):
    idmap, uidmap, order, stack, seen = {}, {}, [], list(start_list), set()
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el))
        if 'ObjectID' in el.attrib: idmap[el.attrib['ObjectID']] = new_id()
        else: uidmap[el.attrib['ObjectUID']] = str(uuid.uuid4())
        order.append(el)
        for sub in el.iter():
            t = None
            if 'ObjectRef' in sub.attrib: t = byid.get(sub.attrib['ObjectRef'])
            elif 'ObjectURef' in sub.attrib:
                t = byuid.get(sub.attrib['ObjectURef'])
                if t is not None and t.attrib['ObjectUID'] not in own_uids and t.tag in SHARED_TAGS: t = None
            if t is not None and id(t) not in seen: stack.append(t)
    clones = []
    for el in order:
        c = copy.deepcopy(el)
        if 'ObjectID' in c.attrib: c.set('ObjectID', idmap[el.attrib['ObjectID']])
        else: c.set('ObjectUID', uidmap[el.attrib['ObjectUID']])
        for sub in c.iter():
            if sub is c: continue
            if 'ObjectRef' in sub.attrib and sub.attrib['ObjectRef'] in idmap: sub.set('ObjectRef', idmap[sub.attrib['ObjectRef']])
            if 'ObjectURef' in sub.attrib and sub.attrib['ObjectURef'] in uidmap: sub.set('ObjectURef', uidmap[sub.attrib['ObjectURef']])
        clones.append(c)
    return clones, idmap, uidmap

def register(clones):
    root.extend(clones)
    for c in clones:
        if 'ObjectID' in c.attrib: byid[c.attrib['ObjectID']] = c
        else: byuid[c.attrib['ObjectUID']] = c

def add_to_bin(bin_uid, items):
    lst = pis[bin_uid].find('ProjectItemContainer/Items')
    for c in items:
        ET.SubElement(lst, 'Item', {'Index': str(len(lst.findall('Item'))), 'ObjectURef': c.attrib['ObjectUID']})

# ---------------------------------------------------------------- params helpers
def kf_parts(text): return text.split(',')
def get_static(pp):
    sk = pp.find('StartKeyframe')
    return sk.text.split(',')[1] if sk is not None and sk.text else None
def set_static(pp, value):
    sk = pp.find('StartKeyframe')
    parts = sk.text.split(','); parts[1] = value; sk.text = ','.join(parts)
    kf = pp.find('Keyframes')
    if kf is not None: pp.remove(kf)
    for tag in ('IsTimeVarying',):
        x = pp.find(tag)
        if x is not None: x.text = 'false'
    cv = pp.find('CurrentValue')
    if cv is not None and ':' not in value: cv.text = value.rstrip('.') if value.endswith('.') else value
def keyframes(pp):
    kf = pp.find('Keyframes')
    return [k for k in kf.text.split(';') if k] if kf is not None and kf.text else []
def map_param(pp, fn_val, kind):
    """Apply fn_val to static value and to every keyframe value. kind 'scalar' or 'point'."""
    sk = pp.find('StartKeyframe')
    if sk is not None and sk.text:
        p = sk.text.split(','); p[1] = fn_val(p[1]); sk.text = ','.join(p)
    kf = pp.find('Keyframes')
    if kf is not None and kf.text:
        out = []
        for k in kf.text.split(';'):
            if not k: continue
            p = k.split(','); p[1] = fn_val(p[1]); out.append(','.join(p))
        kf.text = ';'.join(out) + (';' if kf.text.endswith(';') else '')

def chain_of(item):
    return ref(item.find('ClipTrackItem/ComponentOwner/Components'))
def components(item):
    ch = chain_of(item)
    if ch is None: return []
    return [ref(c) for c in ch.findall('ComponentChain/Components/Component')]
def params(co):
    out = {}
    for p in co.findall('Component/Params/Param'):
        pp = ref(p)
        if pp is None: continue
        n = pp.find('Name'); pid = pp.find('ParameterID')
        out[(n.text if n is not None and n.text else '') + '#' + (pid.text if pid is not None else '')] = pp
    return out
def pget(ps, name):
    return next((v for k, v in ps.items() if k.split('#')[0] == name), None)

# Motion template: taken from any existing Motion component (fresh copies get new ObjectIDs)
MOTION_TEMPLATE = None
for e in root:
    if e.tag == 'VideoFilterComponent' and e.findtext('MatchName') == 'AE.ADBE Motion' and len(e.findall('Component/Params/Param')) == 11:
        MOTION_TEMPLATE = e; break
assert MOTION_TEMPLATE is not None

def ensure_motion(item):
    """Return the Motion component of item, inserting a default one if the chain uses implicit motion."""
    for co in components(item):
        if co is not None and co.findtext('MatchName') == 'AE.ADBE Motion': return co
    ch = chain_of(item)
    if ch is None: return None
    comp = copy.deepcopy(MOTION_TEMPLATE); comp.set('ObjectID', new_id())
    newparams = []
    for p in comp.findall('Component/Params/Param'):
        src = byid[p.attrib['ObjectRef']]
        c = copy.deepcopy(src); c.set('ObjectID', new_id()); p.set('ObjectRef', c.attrib['ObjectID']); newparams.append(c)
    register([comp] + newparams)
    ps = params(comp)
    set_static(pget(ps, '위치'), '0.5:0.5'); set_static(pget(ps, '비율 조정'), '100.')
    set_static(pget(ps, '기준점'), '0.5:0.5'); set_static(pget(ps, '회전'), '0.')
    set_static(pget(ps, '폭 비율 조정'), '100.')
    for tag in ('DefaultMotion', 'DefaultMotionComponentID'):
        x = ch.find(tag)
        if x is not None: ch.remove(x)
    cc = ch.find('ComponentChain')
    if cc is None: cc = ET.SubElement(ch, 'ComponentChain', {'Version': '3'})
    lst = cc.find('Components')
    if lst is None: lst = ET.SubElement(cc, 'Components', {'Version': '1'})
    old = list(lst.findall('Component'))
    for c in old: lst.remove(c)
    ET.SubElement(lst, 'Component', {'Index': '0', 'ObjectRef': comp.attrib['ObjectID']})
    for i, c in enumerate(old):
        c.set('Index', str(i + 1)); lst.append(c)
    return comp

# ---------------------------------------------------------------- item inspection
def item_start(e): return int(e.findtext('ClipTrackItem/TrackItem/Start') or 0) / TICKS
def item_media(e):
    sub = ref(e.find('ClipTrackItem/SubClip'))
    if sub is None: return None, None, None, None
    mcu = sub.find('MasterClip').attrib.get('ObjectURef') if sub.find('MasterClip') is not None else None
    cl = ref(sub.find('Clip'))
    src = ref(cl.find('.//Source')) if cl is not None else None
    if src is not None and src.tag == 'VideoSequenceSource':
        return (PW, PH), '<nested>', mcu, sub
    me = None
    if src is not None:
        for m in src.iter('Media'):
            me = ref(m)
            if me is not None and me.find('FilePath') is not None: break
    if me is None or me.find('FilePath') is None: return None, None, mcu, sub
    fp = me.find('FilePath').text
    dims = None
    vs = ref(me.find('VideoStream')) if me.find('VideoStream') is not None else None
    fr = vs.find('FrameRect').text if vs is not None and vs.find('FrameRect') is not None else None
    if fr:
        x0, y0, x1, y1 = [int(float(v)) for v in fr.split(',')]
        dims = (x1 - x0, y1 - y0)
    if not os.path.splitext(fp)[1]: dims = None  # graphics
    return dims, fp, mcu, sub

def text_layers(e):
    out = []
    for co in components(e):
        if co is None: continue
        ps = params(co)
        if pget(ps, '소스 텍스트') is not None and pget(ps, '위치') is not None:
            out.append(ps)
    return out

VIDEO_EXT = ('.mp4', '.mkv', '.mov', '.webm', '.m4v', '.avi', '.gif', '.mxf')
def near(a, b, tol=0.002): return abs(a - b) < tol
def pt(v): x, y = v.split(':'); return float(x), float(y)

TITLE_POS = (0.49738560244441032, 0.154693603515625)
LABEL_POS = (0.044525146484375, 0.2660980224609375)
# the pilot moved labels with vector motion 0.5 -> 0.87037 (sequence-normalized), i.e. +711 px
LABEL_SHIFT = 0.87037038803100586 - 0.5

def relayout(seq, report):
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None: continue
        if g.tag == 'DataTrackGroup':
            for tr in g.findall('TrackGroup/Tracks/Track'):
                n = 0
                for it in ref(tr).findall('.//TrackItems/TrackItem'):
                    n += fix_caption(ref(it))
                if n: report.append(f'captions moved down: {n}')
            continue
        if g.tag != 'VideoTrackGroup': continue
        allitems = []
        for ti, tr in enumerate(g.findall('TrackGroup/Tracks/Track')):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                allitems.append((ti, e))
        full = []
        for ti, e in allitems:
            if text_layers(e): continue
            r = portrait_rect(e)
            if r and r['dw'] >= 0.8 * PW:
                full.append((item_start(e), int(e.findtext('ClipTrackItem/TrackItem/End')) / TICKS, r['py0'], r['dh'], e))
        for ti, e in allitems:
            r = relayout_item(e, full)
            if r: report.append(f'V{ti+1} {item_start(e):6.2f} {r}')

CAP_PAT = bytes.fromhex('0c000800000004000a000000')
CAP_Y = 0.30
def fix_caption(e):
    n = 0
    stack, seen = [e], set()
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el))
        for sub in el.iter():
            if sub.tag == 'FormattedTextData' and sub.text:
                b = bytearray(base64.b64decode(sub.text))
                i = b.find(CAP_PAT)
                if i >= 0:
                    j = i + len(CAP_PAT)
                    v = struct.unpack_from('<f', b, j)[0]
                    if 0 < v < CAP_Y:
                        struct.pack_into('<f', b, j, CAP_Y)
                        sub.text = base64.b64encode(bytes(b)).decode()
                        if 'BinaryHash' in sub.attrib: del sub.attrib['BinaryHash']
                        n += 1
            if 'ObjectRef' in sub.attrib and sub is not el:
                t = byid.get(sub.attrib['ObjectRef'])
                if t is not None: stack.append(t)
    return n

def portrait_rect(e):
    dims, fp, mcu, sub = item_media(e)
    if not dims: return None
    w, h = dims
    mot = next((co for co in components(e) if co is not None and co.findtext('MatchName') == 'AE.ADBE Motion'), None)
    py0, s0 = 0.5, 100.0
    if mot is not None:
        ps = params(mot); sc = pget(ps, '비율 조정'); pos = pget(ps, '위치')
        s0 = float(keyframes(sc)[0].split(',')[1]) if keyframes(sc) else float(get_static(sc))
        py0 = pt((keyframes(pos)[0].split(',')[1]) if keyframes(pos) else get_static(pos))[1]
    return dict(w=w, h=h, fp=fp, sub=sub, s0=s0, py0=py0, dw=w * s0 / 100, dh=h * s0 / 100)

def has_partner(e, py0, dh, full):
    st, en = item_start(e), int(e.findtext('ClipTrackItem/TrackItem/End')) / TICKS
    for s2, e2, p2, h2, o in full:
        if o is e or h2 >= 0.8 * PH: continue
        if min(en, e2) - max(st, s2) > 0.2 and (py0 < 0.5) != (p2 < 0.5) and abs(py0 - p2) > 0.25:
            return True
    return False

def relayout_item(e, full):
    texts = text_layers(e)
    if texts: return relayout_text(e, texts)
    r = portrait_rect(e)
    if not r: return None
    w, h, fp, sub, s0, py0, dw, dh = r['w'], r['h'], r['fp'], r['sub'], r['s0'], r['py0'], r['dw'], r['dh']
    name = os.path.basename(fp) if fp else (sub.findtext('Name') if sub is not None else '?')
    if dw < 0.8 * PW:
        return None  # overlays (stickers etc.) keep their normalized placement
    aspect = w / h
    is_video = fp != '<nested>' and fp.lower().endswith(VIDEO_EXT)
    cx, cy = 0.5, 0.5
    if dh < 0.8 * PH and abs(py0 - 0.5) > 0.12 and has_partner(e, py0, dh, full):
        # one panel of a vertically stacked portrait layout -> left/right half
        cx = 0.25 if py0 < 0.5 else 0.75
        s1 = min((LW / 2 - 40) / w, (LH - 80) / h) * 100; kind = 'half-' + ('L' if cx < 0.5 else 'R')
    elif is_video and (aspect >= 1.5 or dh >= 0.8 * PH and dw >= PW):
        s1 = max(LW / w, LH / h) * 100; kind = 'cover'
    elif aspect >= 1.2:
        s1 = min(LW * 0.9 / w, LH * 0.9 / h) * 100; kind = 'contain'
    else:
        s1 = LH / h * 100; kind = 'fit-height'
    f = s1 / s0
    mot = ensure_motion(e)
    ps = params(mot); sc = pget(ps, '비율 조정'); pos = pget(ps, '위치')
    animated = bool(keyframes(sc) or keyframes(pos))
    set_static(pos, f'{cx}:{cy}')  # pans of portrait crops are dropped; framing is recomputed
    if not keyframes(sc) or kind.startswith('half'):
        set_static(sc, f'{s1:.4f}')
    else:
        lo = s1 if kind == 'cover' else 0  # never zoom out past cover
        map_param(sc, lambda v: f'{max(float(v) * f, lo):.4f}', 'scalar')
    return f'{kind}{" (anim)" if animated else ""} {name} {w}x{h} @y{py0:.2f}: {s0:.1f}% -> {s1:.1f}%'

def relayout_text(e, texts):
    vis = []
    for ps in texts:
        x, y = pt(get_static(pget(ps, '위치')))
        if 0 <= x <= 1.05: vis.append((ps, x, y))
    if not vis: return None
    mot = ensure_motion(e)
    mps = params(mot)
    # portrait motion before the change
    px, py = pt(get_static(pget(mps, '위치'))); ps0 = float(get_static(pget(mps, '비율 조정')))
    names = []
    if any(near(x, TITLE_POS[0]) and near(y, TITLE_POS[1]) for _, x, y in vis):
        tscale = next(float(get_static(pget(ps, '비율 조정'))) for ps, x, y in vis if near(x, TITLE_POS[0]))
        set_static(pget(mps, '비율 조정'), f'{60 * 50 / tscale:.4f}')
        set_static(pget(mps, '위치'), '0.17812499403953552:0.34537038207054138')
        return 'title -> top-left'
    if all(near(x, LABEL_POS[0]) and near(y, LABEL_POS[1]) for _, x, y in vis):
        set_static(pget(mps, '비율 조정'), '100.')
        set_static(pget(mps, '위치'), '0.1119791641831398:0.47222220897674561')
        for ps, x, y in vis:
            set_static(pget(ps, '위치'), f'{x + LABEL_SHIFT}:{y}')
        return 'label -> under title'
    # generic emphasis text: map portrait layout onto the landscape frame
    K = LW / PW  # 1.7778: motion scale that makes the 1080x1920 layer span the landscape width
    set_static(pget(mps, '비율 조정'), f'{K * 100:.4f}')
    set_static(pget(mps, '위치'), '0.5:0.5')
    out = []
    for ps, x, y in vis:
        u = LW / 1920
        L = (x * PW, y * PH)                                       # portrait layer coords
        S = (px * PW + ps0 / 100 * (L[0] - PW / 2), py * PH + ps0 / 100 * (L[1] - PH / 2))  # portrait screen
        Sl = [LW / 2 + (S[0] - PW / 2) * K, LH / 2 + (S[1] - PH / 2) * K]  # landscape screen (follows the footage)
        Sl[0] = min(max(Sl[0], 60 * u), 1500 * u); Sl[1] = min(max(Sl[1], 110 * u), 880 * u)
        Ll = (PW / 2 + (Sl[0] - LW / 2) / K, PH / 2 + (Sl[1] - LH / 2) / K)  # landscape layer coords
        nx, ny = (Ll[0] + (LW - PW) / 2) / LW, (Ll[1] - (PH - LH) / 2) / LH
        set_static(pget(ps, '위치'), f'{nx}:{ny}')
        tsp = pget(ps, '비율 조정'); ts = float(get_static(tsp))
        set_static(tsp, f'{ts * ps0 / 100 * 0.75:.4f}')
        out.append(f'({x:.3f},{y:.3f})->({nx:.3f},{ny:.3f})')
    return 'emphasis text ' + ' '.join(out)

def seq_dims(seq):
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is not None and g.tag == 'VideoTrackGroup':
            fr = g.find('.//FrameRect')
            x0, y0, x1, y1 = [int(v) for v in fr.text.split(',')]
            return x1 - x0, y1 - y0
def set_dims(w, h):
    global PW, PH, LW, LH
    PW, PH = w, h
    LW, LH = (1920, 1080) if (w, h) == (1088, 1920) else (h, w)
def resize(clones):
    hits = {}
    src, dst = f'0,0,{PW},{PH}', f'0,0,{LW},{LH}'
    for c in clones:
        for x in c.iter():
            if x.text and x.text.strip() == src and len(list(x)) == 0:
                x.text = dst; hits[x.tag] = hits.get(x.tag, 0) + 1
    return hits

# ---------------------------------------------------------------- modes
def find_seq_item(title):
    return next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == title and seq_of_item(e) is not None), None)

def do_clone(title):
    pi_v = find_seq_item(title)
    if pi_v is None: print('!! not found', title); return
    if find_seq_item(title + SUFFIX) is not None: print('-- exists', title + SUFFIX); return
    mc_v = ref(pi_v.find('MasterClip')); seq_v = seq_of_item(pi_v)
    set_dims(*seq_dims(seq_v))
    own = {pi_v.attrib['ObjectUID'], mc_v.attrib['ObjectUID'], seq_v.attrib['ObjectUID']}
    clones, idmap, uidmap = clone_graph([pi_v], own)
    seq_c = pi_c = None
    for c in clones:
        if c.tag == 'ClipProjectItem': c.find('ProjectItem/Name').text = title + SUFFIX; pi_c = c
        elif c.tag == 'MasterClip' and c.find('Name') is not None: c.find('Name').text = title + SUFFIX
        elif c.tag == 'Sequence':
            seq_c = c
            if c.find('Name') is not None: c.find('Name').text = title + SUFFIX
    hits = resize(clones)
    register(clones)
    report = []
    relayout(seq_c, report)
    add_to_bin(parent[pi_v.attrib['ObjectUID']], [pi_c])
    print(f'== {title}{SUFFIX}: objects {len(clones)} size {hits}')
    for r in report: print('    ', r)

def new_media_item(pi_o, new_path, bin_uid):
    mc_o = ref(pi_o.find('MasterClip')); me_o = media_of(pi_o)
    own = {pi_o.attrib['ObjectUID'], mc_o.attrib['ObjectUID'], me_o.attrib['ObjectUID']}
    clones, idmap, uidmap = clone_graph([pi_o], own)
    pi_n = None
    for c in clones:
        if c.tag == 'ClipProjectItem': c.find('ProjectItem/Name').text = os.path.basename(new_path); pi_n = c
        if c.tag == 'MasterClip' and c.find('Name') is not None: c.find('Name').text = os.path.basename(new_path)
        if c.tag == 'Media':
            for tag in ('FilePath', 'ActualMediaFilePath'):
                if c.find(tag) is not None: c.find(tag).text = new_path
            for rp in c.findall('RelativePath'):  # Media can carry several (project- and file-relative)
                rp.text = '.' + BS + os.path.relpath(new_path, os.path.dirname(os.path.abspath(OUT if OUT != "NUL" else SRC)))
            if c.find('Title') is not None: c.find('Title').text = os.path.basename(new_path)
            if c.find('FileKey') is not None: c.find('FileKey').text = str(uuid.uuid4())
            for tag in ('MediaFileHistory0', 'MediaFileHistory1', 'MediaFileHistory2', 'ModificationState',
                        'ContentAndMetadataState', 'CCFileModTime', 'OfflineReason'):
                for x in c.findall(tag): c.remove(x)
        for x in list(c.iter()):
            for tag in ('ConformedAudioPath', 'PeakFilePath'):
                for y in x.findall(tag): x.remove(y)
    # stream metadata must describe the new file or Premiere marks the media offline
    if os.path.splitext(new_path)[1]:
        import subprocess
        kv = dict(l.split('=', 1) for l in subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,codec_tag_string',
             '-of', 'default=nw=1', new_path], capture_output=True, text=True).stdout.splitlines() if '=' in l)
        w, h, tag = kv['width'], kv['height'], kv['codec_tag_string']
        is_seq = new_path.lower().endswith('.png')
        for c in clones:
            if c.tag == 'VideoStream' and c.find('FrameRect') is not None:
                c.find('FrameRect').text = f'0,0,{w},{h}'
                if not is_seq:  # PNG sequence -> movie file
                    for x in c.findall('IsNumberedStills'): c.remove(x)
                    if c.find('CodecType') is not None and len(tag) == 4:
                        c.find('CodecType').text = str(int.from_bytes(tag.encode('latin-1'), 'big'))
    register(clones)
    add_to_bin(bin_uid, [pi_n])
    return uidmap  # old uid -> new uid (pi, masterclip, media, ...)

def seq_graph(seq):
    """All objects reachable from seq without crossing shared UID objects (except Media refs are reported)."""
    stack, seen, out = [seq], set(), []
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el)); out.append(el)
        for sub in el.iter():
            t = None
            if 'ObjectRef' in sub.attrib: t = byid.get(sub.attrib['ObjectRef'])
            elif 'ObjectURef' in sub.attrib and sub is not el:
                t = byuid.get(sub.attrib['ObjectURef'])
                if t is not None and t.tag in SHARED_TAGS: t = None
            if t is not None: stack.append(t)
    return out

PORTRAIT = '--portrait' in FLAGS  # swap inside the original short; keep its motion (same frame size)
def do_swap(title, mapping):
    pi_l = find_seq_item(title if PORTRAIT else title + SUFFIX)
    if pi_l is None: print('!! no landscape seq', title); return
    seq_l = seq_of_item(pi_l)
    bin_uid = parent[pi_l.attrib['ObjectUID']]
    for old_name, new_path in mapping.items():
        cands = [e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == old_name and media_of(e) is not None]
        if not cands: print('!! clip not found', title, old_name); continue
        olds = {}
        for pi_o in cands:
            olds[ref(pi_o.find('MasterClip')).attrib['ObjectUID']] = pi_o
        # which of the candidates does the landscape sequence use?
        graph = seq_graph(seq_l)
        # media sources shared with the portrait short must not be edited in place (it would change the short):
        # give the landscape side its own copies first (bug found 2026-10-18, see unshare.py)
        pi_p = find_seq_item(title) if not PORTRAIT else None
        if pi_p is not None:
            ids_p = {id(e) for e in seq_graph(seq_of_item(pi_p))}
            for el in [e for e in graph if id(e) in ids_p and e.tag in ('VideoMediaSource', 'AudioMediaSource')]:
                c = copy.deepcopy(el); c.set('ObjectID', new_id()); register([c])
                for x in graph:
                    if x.tag in ('VideoClip', 'AudioClip') and id(x) not in ids_p:
                        for so in x.iter('Source'):
                            if so.attrib.get('ObjectRef') == el.attrib['ObjectID']: so.set('ObjectRef', c.attrib['ObjectID'])
            graph = seq_graph(seq_l)
            graph = [e for e in graph if id(e) not in ids_p]
        used = {sub.attrib['ObjectURef'] for el in graph for sub in el.iter('MasterClip') if 'ObjectURef' in sub.attrib}
        hit = [u for u in olds if u in used]
        if not hit: print('!! not used in seq', title, old_name); continue
        for mcu in hit:
            pi_o = olds[mcu]
            uidmap = new_media_item(pi_o, new_path, bin_uid)
            n = 0
            for el in graph:
                for sub in el.iter():
                    u = sub.attrib.get('ObjectURef')
                    if u in uidmap and byuid.get(u) is not None and byuid[u].tag in ('MasterClip', 'Media'):
                        sub.set('ObjectURef', uidmap[u]); n += 1
            # reset motion of the track items that now show the new media
            k = 0
            for tg in seq_l.findall('TrackGroups/TrackGroup'):
                g = ref(tg.find('Second'))
                if g is None or g.tag != 'VideoTrackGroup': continue
                for tr in g.findall('TrackGroup/Tracks/Track'):
                    for it in ref(tr).findall('.//TrackItems/TrackItem'):
                        e = ref(it); sub = ref(e.find('ClipTrackItem/SubClip')) if e is not None else None
                        if sub is None or sub.find('MasterClip') is None: continue
                        if sub.find('MasterClip').attrib.get('ObjectURef') != uidmap[mcu]: continue
                        if PORTRAIT: k += 1; continue
                        mot = ensure_motion(e); ps = params(mot)
                        import subprocess
                        nw = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width',
                                                 '-of', 'csv=p=0', new_path], capture_output=True, text=True).stdout.strip())
                        set_static(pget(ps, '비율 조정'), f'{100 * 1920 / nw:.4f}'); set_static(pget(ps, '위치'), '0.5:0.5')
                        k += 1
            print(f'== swap {title}: {old_name} -> {os.path.basename(new_path)} refs {n} items {k}')

if MODE == 'clone':
    lst = json.load(open(next((f.split('=', 1)[1] for f in FLAGS if f.startswith('--titles=')), os.path.join(HERE, 'export_list.json')), encoding='utf-8'))
    titles = [t.split(' ', 1)[1] if re.match(r'^\d{3}(-\d+)? ', t) else t for t in lst]
    for t in titles: do_clone(t)
elif MODE == 'swap':
    sw = json.load(open(ARGS[3], encoding='utf-8'))
    for t, m in sw.items(): do_swap(t, m)
else:
    raise SystemExit('mode?')

if not DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(OUT, 'wb') as f: f.write(data)
    print('WROTE', OUT)
