"""Give EVERY graphic clip (shapes, text, mixed) in '(가로)' sequences its own 1920x1080 graphic frame.

usage: python graphicframe_all.py <in.prproj> <out.prproj> [--dry]

graphicframe.py only handled text graphics. Shape graphics (e.g. red highlight rectangles) copied from a short
still share the short's MasterClip/Media whose frame is 1080x1920, so in landscape they are clipped to a
1080-wide box. Content coordinates of Essential Graphics are normalised to the sequence frame and the clip
anchor is the frame centre, so re-framing the graphic to 1920x1080 keeps every layer exactly where it is and
only removes the clipping. The portrait shorts keep their original chain.
"""
import sys, os, gzip
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
IN, MY_OUT = argv[0], argv[1]
MY_DRY = '--dry' in argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', IN, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')

def chain_objs(mc):
    own = {mc.attrib['ObjectUID']}
    medias = []
    stack, seen = [mc], set()
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el))
        if el.tag == 'Media': own.add(el.attrib['ObjectUID']); medias.append(el)
        for s2 in el.iter():
            if s2 is el: continue
            t = byid.get(s2.attrib['ObjectRef']) if 'ObjectRef' in s2.attrib else byuid.get(s2.attrib.get('ObjectURef')) if 'ObjectURef' in s2.attrib else None
            if t is not None and t.tag in ('VideoClip', 'AudioClip', 'VideoMediaSource', 'AudioMediaSource', 'Media', 'VideoStream'): stack.append(t)
    return own, medias

PORTRAIT = {'0,0,1080,1920': '0,0,1920,1080', '0,0,2160,3840': '0,0,3840,2160'}
def is_portrait_graphic(medias):
    for me in medias:
        fp = me.findtext('FilePath') or ''
        if os.path.splitext(fp)[1]: return False          # real file: not a graphic
        for x in me.iter('FrameRect'):
            if (x.text or '').strip() in PORTRAIT: return True
        vs = ref(me.find('VideoStream')) if me.find('VideoStream') is not None else None
        if vs is not None and (vs.findtext('FrameRect') or '').strip() in PORTRAIT: return True
    return False

total = 0
seqs = sorted((nm(e), e) for e in pis.values() if e.tag == 'ClipProjectItem' and (nm(e) or '').endswith(' (가로)') and seq_of_item(e) is not None)
for title, pi in seqs:
    seq = seq_of_item(pi)
    W, H = seq_dims(seq)
    if W < H: print(f'{title}: portrait size {W}x{H} skipped'); continue
    want = f'0,0,{W},{H}'
    cloned = {}
    n_items = 0
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'VideoTrackGroup': continue
        for tr in gg.findall('TrackGroup/Tracks/Track'):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                sub = ref(e.find('ClipTrackItem/SubClip'))
                if sub is None or sub.find('MasterClip') is None: continue
                mcu = sub.find('MasterClip').attrib['ObjectURef']
                mc = byuid.get(mcu)
                if mc is None: continue
                if mcu not in cloned:
                    own, medias = chain_objs(mc)
                    if not medias or not is_portrait_graphic(medias):
                        cloned[mcu] = None; continue
                    clones, idmap, uidmap = clone_graph([mc], own)
                    hits = 0
                    for c in clones:
                        for x in c.iter():
                            if x.tag == 'FrameRect' and (x.text or '').strip() in PORTRAIT:
                                x.text = want; hits += 1
                    register(clones)
                    cloned[mcu] = (uidmap, idmap)
                if cloned[mcu] is None: continue
                uidmap, idmap = cloned[mcu]
                sub.find('MasterClip').set('ObjectURef', uidmap[mcu])
                for x in sub.iter():
                    if 'ObjectRef' in x.attrib and x.attrib['ObjectRef'] in idmap: x.set('ObjectRef', idmap[x.attrib['ObjectRef']])
                n_items += 1
    total += n_items
    if n_items: print(f'{title}: graphic clips re-framed {n_items} (master clips {sum(1 for v in cloned.values() if v)})')
print('total re-framed', total)
if not MY_DRY and total:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(MY_OUT, 'wb') as fh: fh.write(data)
    print('WROTE', MY_OUT)
