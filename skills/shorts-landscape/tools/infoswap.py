"""Replace a stretch of Premiere graphics in a '(가로)' sequence with one rendered clip.

usage: python infoswap.py <in.prproj> <out.prproj> <sequence> <render.mp4> <t0> <t1> [--keep=a.mp4,b.gif] [--place=file:x:y:scale[:rot];...] [--dry]
  Every video item on any track except the top one that lies inside [t0, t1] is removed (with its transitions),
  except items whose file is listed in --keep (e.g. meme overlays). The render is put on V1 from the first
  removed item's start to the last removed item's end, at 100% / centred, with in point 0.
Used for 033 (가로): the memory infographic was rebuilt in Motion Canvas (gamepad-memory-landscape).
"""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
IN_, OUT_, SEQNAME, RENDER = args[0], args[1], args[2], args[3]
T0, T1 = float(args[4]), float(args[5])
KEEP = set(opt.get('keep', '').split(',')) - {''}
MY_DRY = '--dry' in sys.argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]   # helpers incl. new_media_item
sys.argv = [sys.argv[0], 'x', IN_, OUT_ if not MY_DRY else 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
EPS = 0.02

pi_l = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQNAME and seq_of_item(e) is not None)
seq = seq_of_item(pi_l)
gg = next(ref(tg.find('Second')) for tg in seq.findall('TrackGroups/TrackGroup') if ref(tg.find('Second')) is not None and ref(tg.find('Second')).tag == 'VideoTrackGroup')
tracks = [ref(t) for t in gg.findall('TrackGroup/Tracks/Track')]

removed, template, lo, hi = [], None, None, None
for ti, tr in enumerate(tracks[:-1]):          # the top track holds the long-form title
    lst = tr.find('.//TrackItems')
    if lst is None: continue
    for it in list(lst.findall('TrackItem')):
        e = ref(it)
        if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
        st = int(e.findtext('ClipTrackItem/TrackItem/Start') or 0); en = int(e.findtext('ClipTrackItem/TrackItem/End'))
        dims, fp, mcu, sub = item_media(e)
        b = os.path.basename(fp) if fp else ''
        if b in KEEP:
            if template is None and os.path.splitext(b)[1].lower() == '.mp4': template = e
            continue
        if st / TICKS < T0 - EPS or en / TICKS > T1 + EPS: continue
        removed.append((ti, st, en, b or 'graphic'))
        lst.remove(it)
        lo = st if lo is None else min(lo, st); hi = en if hi is None else max(hi, en)
    for i, x in enumerate(lst.findall('TrackItem')): x.set('Index', str(i))
# transitions that sat on removed items
ntr = 0
for ti, tr in enumerate(tracks[:-1]):
    tl = tr.find('ClipTrack/TransitionItems/TrackItems')
    if tl is None: continue
    for it in list(tl.findall('TrackItem')):
        e = ref(it)
        st = int(e.findtext('.//TrackItem/Start') or 0); en = int(e.findtext('.//TrackItem/End') or 0)
        if any(r[0] == ti and r[1] <= st and en <= r[2] for r in removed):
            tl.remove(it); ntr += 1
    for i, x in enumerate(tl.findall('TrackItem')): x.set('Index', str(i))
print(f'removed {len(removed)} items, {ntr} transitions; range {lo / TICKS:.3f}-{hi / TICKS:.3f}')
for r in removed: print(f'   V{r[0] + 1} {r[1] / TICKS:6.2f}-{r[2] / TICKS:6.2f} {r[3]}')
assert template is not None, 'need a kept mp4 item as template'

# new media item for the render, cloned from the template's project item
mc_t = byuid[ref(template.find('ClipTrackItem/SubClip')).find('MasterClip').attrib['ObjectURef']]
pi_t = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and ref(e.find('MasterClip')) is mc_t)
uidmap = new_media_item(pi_t, RENDER, parent[pi_l.attrib['ObjectUID']])
clones, _, _ = clone_graph([template], set())
for c in clones:
    for s in c.iter():
        u = s.attrib.get('ObjectURef')
        if u in uidmap and byuid.get(u) is not None and byuid[u].tag in ('MasterClip', 'Media'): s.set('ObjectURef', uidmap[u])
register(clones)
e = clones[0]
cti = e.find('ClipTrackItem')
for tag in ('HeadTransition', 'TailTransition'):
    for x in cti.findall(tag): cti.remove(x)
ti_ = cti.find('TrackItem')
if ti_.find('Start') is None: ti_.insert(0, ET.Element('Start'))
ti_.find('Start').text = str(lo); ti_.find('End').text = str(hi)
sub = ref(cti.find('SubClip'))
sub.find('Name').text = os.path.basename(RENDER)
vc = ref(sub.find('Clip'))
vc.find('Clip/InPoint').text = '0'; vc.find('Clip/OutPoint').text = str(hi - lo)
mot = ensure_motion(e); ps = params(mot)
set_static(pget(ps, '위치'), '0.5:0.5'); set_static(pget(ps, '비율 조정'), '100.'); set_static(pget(ps, '회전'), '0.')
lst = tracks[0].find('.//TrackItems')
ET.SubElement(lst, 'TrackItem', {'Index': '0', 'ObjectRef': e.attrib['ObjectID']})
entries = sorted(lst.findall('TrackItem'), key=lambda x: int(ref(x).findtext('ClipTrackItem/TrackItem/Start') or 0))
for x in list(lst): lst.remove(x)
for i, x in enumerate(entries): x.set('Index', str(i)); lst.append(x)
print(f'added {os.path.basename(RENDER)} on V1 {lo / TICKS:.3f}-{hi / TICKS:.3f}')

# --place=file:x:y:scale[:rotation]  (sequence-normalised position) for kept overlays inside the range
for spec in [x for x in opt.get('place', '').split(';') if x]:
    name, x, y, scale, *rot = spec.split(':')
    n = 0
    for tr in tracks[:-1]:
        for it in tr.findall('.//TrackItems/TrackItem'):
            k = ref(it)
            if k is None or k.find('ClipTrackItem/TrackItem/End') is None: continue
            dims, fp, mcu, sb = item_media(k)
            st = item_start(k)
            if not fp or os.path.basename(fp) != name or not (T0 - EPS <= st <= T1 + EPS): continue
            ps2 = params(ensure_motion(k))
            set_static(pget(ps2, '위치'), f'{float(x)}:{float(y)}'); set_static(pget(ps2, '비율 조정'), f'{float(scale)}')
            if rot: set_static(pget(ps2, '회전'), f'{float(rot[0])}')
            n += 1
    print(f'placed {name}: {n} items at ({x}, {y}) scale {scale}')

if not MY_DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(OUT_, 'wb') as f: f.write(data)
    print('WROTE', OUT_)
