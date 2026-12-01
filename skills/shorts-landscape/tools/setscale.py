"""usage: python setscale.py <in.prproj> <out.prproj> <sequence name> <media file name> <scale%>
Sets a static Motion scale on every video track item of the sequence that shows the given media file."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
IN, OUTP, SEQ, MEDIA, SCALE = sys.argv[1:6]
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', IN, OUTP]
exec(src)
seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None))
k = 0
for tg in seq.findall('TrackGroups/TrackGroup'):
    g = ref(tg.find('Second'))
    if g is None or g.tag != 'VideoTrackGroup': continue
    for tr in g.findall('TrackGroup/Tracks/Track'):
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            e = ref(it)
            if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
            d, fp, mcu, sub = item_media(e)
            if not fp or os.path.basename(fp) != MEDIA: continue
            ps = params(ensure_motion(e)); set_static(pget(ps, '비율 조정'), SCALE); k += 1
print('items', k)
data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(OUTP, 'wb') as f: f.write(data)
print('WROTE', OUTP)
