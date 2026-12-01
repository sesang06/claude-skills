"""Give text graphics in landscape sequences their own 1920x1080 graphic frame.
usage: python graphicframe.py <in.prproj> <out.prproj> <sequence name>... [--label-y=PX] [--dry]

Graphic clips copied from a short keep sharing the short's MasterClip/Media, whose frame is 1080x1920; the
graphic is then clipped to a 1080-wide box and its anchor / center guides sit at 540,960. For every text
graphic in the given sequences the MasterClip -> VideoClip -> Source -> Media chain is cloned (once per
master clip), the clone's frame set to 1920x1080 and the landscape track item re-pointed to it. The short
keeps the original chain. --label-y moves the game-title mention layers (style '롱폼 게임제목') to that y."""
import sys, os, gzip
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
IN, MY_OUT = argv[0], argv[1]
SEQS = [a for a in argv[2:] if not a.startswith('--')]
MY_DRY = '--dry' in argv
LABEL_Y = next((float(a.split('=')[1]) for a in argv if a.startswith('--label-y=')), None)
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', IN, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
styles = {e.attrib['ObjectUID']: e.findtext('ProjectItem/Name') for e in root if e.tag == 'StyleProjectItem'}

for title in SEQS:
    pi = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == title and seq_of_item(e) is not None)
    seq = seq_of_item(pi)
    g = next(ref(tg.find('Second')) for tg in seq.findall('TrackGroups/TrackGroup') if ref(tg.find('Second')).tag == 'VideoTrackGroup')
    cloned = {}  # old mc uid -> (uidmap, idmap)
    n_items = n_labels = 0
    for ti, tr in enumerate(g.findall('TrackGroup/Tracks/Track')):
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            e = ref(it)
            if e is None or e.find('ClipTrackItem/TrackItem/End') is None or not text_layers(e): continue
            sub = ref(e.find('ClipTrackItem/SubClip'))
            mcu = sub.find('MasterClip').attrib['ObjectURef']
            if mcu not in cloned:
                mc = byuid[mcu]
                media = None
                for x in mc.iter():
                    pass
                own = {mcu}
                # media uid(s) reachable from the master clip
                stack, seen = [mc], set()
                while stack:
                    el = stack.pop()
                    if id(el) in seen: continue
                    seen.add(id(el))
                    if el.tag == 'Media': own.add(el.attrib['ObjectUID'])
                    for s2 in el.iter():
                        if s2 is el: continue
                        t = byid.get(s2.attrib['ObjectRef']) if 'ObjectRef' in s2.attrib else byuid.get(s2.attrib.get('ObjectURef')) if 'ObjectURef' in s2.attrib else None
                        if t is not None and t.tag in ('VideoClip', 'AudioClip', 'VideoMediaSource', 'AudioMediaSource', 'Media'): stack.append(t)
                clones, idmap, uidmap = clone_graph([mc], own)
                hits = 0
                for c in clones:
                    for x in c.iter():
                        if x.tag == 'FrameRect' and (x.text or '').strip() == '0,0,1080,1920':
                            x.text = '0,0,1920,1080'; hits += 1
                register(clones)
                cloned[mcu] = (uidmap, idmap)
                print(f'  clone graphic master clip {mcu[:8]}: objects {len(clones)}, frame rects {hits}')
            uidmap, idmap = cloned[mcu]
            sub.find('MasterClip').set('ObjectURef', uidmap[mcu])
            for x in sub.iter():
                if 'ObjectRef' in x.attrib and x.attrib['ObjectRef'] in idmap: x.set('ObjectRef', idmap[x.attrib['ObjectRef']])
            n_items += 1
            for co in components(e):
                comp_el = co.find('Component') if co is not None else None
                if comp_el is None: continue
                pss = comp_el.findall('ParentStyle')
                longform = [p for p in pss if (styles.get(p.attrib.get('ObjectURef')) or '').startswith('롱폼')]
                if longform and len(pss) > 1:  # an earlier pass appended instead of replacing
                    for p in pss:
                        if p is not longform[-1]: comp_el.remove(p)
                    n_dup = globals().get('n_dup', 0) + 1; globals()['n_dup'] = n_dup
                if LABEL_Y is not None:
                    ps_el = comp_el.find('ParentStyle')
                    if ps_el is not None and styles.get(ps_el.attrib.get('ObjectURef')) == '롱폼 게임제목':
                        pos = pget(params(co), '위치'); x0 = get_static(pos).split(':')[0]
                        set_static(pos, f'{x0}:{LABEL_Y / 1080}'); n_labels += 1
    print(f'{title}: text graphics re-framed {n_items}, game-title layers moved {n_labels}, duplicate style refs cleaned {globals().get("n_dup", 0)}')

if not MY_DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(MY_OUT, 'wb') as fh: fh.write(data)
    print('WROTE', MY_OUT)
