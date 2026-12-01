"""usage: python inspect_seq.py <prproj> <sequence name>  -- list video/audio track items with media, in/out."""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'landscape_all.py'), encoding='utf-8').read()
src = src.split('# ---------------------------------------------------------------- modes')[0]
TITLE = sys.argv[2]
sys.argv = [sys.argv[0], 'x', sys.argv[1], 'NUL']
exec(src)
def find(title):
    return next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == title and seq_of_item(e) is not None), None)
seq = seq_of_item(find(TITLE))
print('dims', seq_dims(seq))
for tg in seq.findall('TrackGroups/TrackGroup'):
    g = ref(tg.find('Second'))
    if g is None or g.tag not in ('VideoTrackGroup', 'AudioTrackGroup'): continue
    for ti, tr in enumerate(g.findall('TrackGroup/Tracks/Track')):
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            e = ref(it)
            if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
            st = item_start(e); en = int(e.findtext('ClipTrackItem/TrackItem/End')) / TICKS
            sub = ref(e.find('ClipTrackItem/SubClip')); cl = ref(sub.find('Clip')) if sub is not None else None
            ip = int(cl.findtext('InPoint') or 0) / TICKS if cl is not None and cl.findtext('InPoint') else 0
            op = int(cl.findtext('OutPoint') or 0) / TICKS if cl is not None and cl.findtext('OutPoint') else 0
            fp = '?'
            if g.tag == 'VideoTrackGroup':
                d, fp, mcu, _ = item_media(e)
                if text_layers(e): fp = '<text>'
            else:
                s = ref(cl.find('.//Source')) if cl is not None else None
                for m in (s.iter('Media') if s is not None else []):
                    me = ref(m)
                    if me is not None and me.find('FilePath') is not None: fp = me.find('FilePath').text; break
            mot = next((co for co in components(e) if co is not None and co.findtext('MatchName') == 'AE.ADBE Motion'), None)
            mt = ''
            if mot is not None:
                ps = params(mot); mt = f"pos={get_static(pget(ps,'위치'))} sc={get_static(pget(ps,'비율 조정'))}{' kf' if keyframes(pget(ps,'비율 조정')) or keyframes(pget(ps,'위치')) else ''}"
            print(f"{g.tag[0]}{ti+1} {st:7.2f}-{en:7.2f} in {ip:7.2f} out {op:7.2f} {os.path.basename(str(fp))[:60]} {mt}")
