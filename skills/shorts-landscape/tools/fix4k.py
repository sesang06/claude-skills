"""Fit 186-style title and game labels in 4K '(가로)' sequences (e.g. 018, 3840x2160).

usage: python fix4k.py <in.prproj> <out.prproj> [--dry]
The title/label look is authored for 1920x1080: text layer scale 30 in a 1920x1080 graphic. In a 3840x2160
sequence the graphic must have a 3840x2160 frame (else it is drawn 1:1 and lands off place) and the text layer
scale doubles so the text keeps the same share of the frame. Positions are frame-normalised and stay.
  - label/title clips whose graphic master clip frame is not the sequence frame get a cloned master with it
  - the clip item FrameRect is set to the sequence frame
  - text layer '비율 조정' of the title and label layers: x (W/1920), once (skipped when already scaled)
"""
import sys, os, gzip, re
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
IN, MY_OUT = argv[0], argv[1]
MY_DRY = '--dry' in argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', IN, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw_in = gzip.open(IN).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw_in): blobs.setdefault(m.group(1), m.group(2).strip())

def chain_objs(mc):
    own = {mc.attrib['ObjectUID']}
    stack, seen = [mc], set()
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el))
        if el.tag == 'Media': own.add(el.attrib['ObjectUID'])
        for s2 in el.iter():
            if s2 is el: continue
            t = byid.get(s2.attrib['ObjectRef']) if 'ObjectRef' in s2.attrib else byuid.get(s2.attrib.get('ObjectURef')) if 'ObjectURef' in s2.attrib else None
            if t is not None and t.tag in ('VideoClip', 'AudioClip', 'VideoMediaSource', 'AudioMediaSource', 'Media', 'VideoStream'): stack.append(t)
    return own

def chain_elems(mc):
    """every element of the master clip's media chain (ObjectID and ObjectUID objects)"""
    out, stack, seen = [], [mc], set()
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el)); out.append(el)
        for s2 in el.iter():
            if s2 is el: continue
            t = byid.get(s2.attrib['ObjectRef']) if 'ObjectRef' in s2.attrib else byuid.get(s2.attrib.get('ObjectURef')) if 'ObjectURef' in s2.attrib else None
            if t is not None and t.tag in ('VideoClip', 'AudioClip', 'VideoMediaSource', 'AudioMediaSource', 'Media', 'VideoStream'): stack.append(t)
    return out

def kind(ps):
    x, y = pt(get_static(pget(ps, '위치')))
    if near(x, 0.5, 0.003) and near(y, 146 / 1080, 0.003): return 'title'
    if near(x, 51 / 1920, 0.003) and near(y, 240 / 1080, 0.003): return 'label'
    return None

BASE = {'title': 30.0, 'label': 100.0}   # text layer scale of the 186 title / labels (1920x1080)
changed = 0
for pi in [e for e in pis.values() if e.tag == 'ClipProjectItem' and (nm(e) or '').endswith(' (가로)') and seq_of_item(e) is not None]:
    seq = seq_of_item(pi)
    W, H = seq_dims(seq)
    if W == 1920: continue
    k = W / 1920
    want = f'0,0,{W},{H}'
    reframed = {}
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'VideoTrackGroup': continue
        for tr in gg.findall('TrackGroup/Tracks/Track'):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                layers = [(ps, kind(ps)) for ps in text_layers(e) if kind(ps)]
                if not layers: continue
                sub = ref(e.find('ClipTrackItem/SubClip'))
                mcu = sub.find('MasterClip').attrib['ObjectURef']
                mc = byuid[mcu]
                frames = {(x.text or '').strip() for el in chain_elems(mc) for x in el.iter('FrameRect')}
                if any(f and f != want for f in frames):
                    if mcu not in reframed:
                        clones, idmap, uidmap = clone_graph([mc], chain_objs(mc))
                        for c in clones:
                            for x in c.iter('FrameRect'):
                                if (x.text or '').strip() != want: x.text = want
                        register(clones)
                        reframed[mcu] = (uidmap, idmap); changed += 1
                    print(f'{nm(pi)[:24]} master re-framed to {want}')
                    uidmap, idmap = reframed[mcu]
                    sub.find('MasterClip').set('ObjectURef', uidmap[mcu])
                    for x in sub.iter():
                        if 'ObjectRef' in x.attrib and x.attrib['ObjectRef'] in idmap: x.set('ObjectRef', idmap[x.attrib['ObjectRef']])
                fr = e.find('FrameRect')
                if fr is not None: fr.text = want
                for ps, kd in layers:
                    sp = pget(ps, '비율 조정')
                    v = float(get_static(sp))
                    if abs(v - BASE[kd]) > 1e-3: continue   # not the 1920 value: already scaled
                    set_static(sp, f'{v * k:g}.' if float(v * k).is_integer() else f'{v * k:g}')
                    changed += 1
                    print(f'{nm(pi)[:24]} {kd} @{item_start(e):.1f}s scale {v:g} -> {v * k:g}')
print('layers rescaled', changed)
if not MY_DRY and changed:
    data = '<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')
    have = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', data))
    orph = set(re.findall(r'BinaryHash="([^"]+)"', data)) - have
    fixed = set()
    def sub_(m):
        h = m.group(3)
        if h in orph and h not in fixed and h in blobs:
            fixed.add(h); return f'<{m.group(1)}{m.group(2)}BinaryHash="{h}">{blobs[h]}</{m.group(1)}>'
        return m.group(0)
    data = re.sub(r'<(\w+)([^<>]*?)BinaryHash="([^"]+)"(\s*/>|>\s*</\w+>)', sub_, data)
    print('orphans', len(orph), 'rehydrated', len(fixed))
    ET.fromstring(data.encode('utf-8'))
    with gzip.open(MY_OUT, 'wb') as fh: fh.write(data.encode('utf-8'))
    print('WROTE', MY_OUT)
