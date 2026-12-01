"""usage: textdump.py <prproj> <sequence> [track-index ...] -- dump text-layer params of graphic clips."""
import sys, os, base64, re
here = os.path.dirname(os.path.abspath(__file__))
PRJ, SEQ = sys.argv[1], sys.argv[2]
TRACKS = {int(a) for a in sys.argv[3:]}
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None))
for tg in seq.findall('TrackGroups/TrackGroup'):
    g = ref(tg.find('Second'))
    if g is None or g.tag != 'VideoTrackGroup': continue
    for ti, tr in enumerate(g.findall('TrackGroup/Tracks/Track')):
        if TRACKS and ti + 1 not in TRACKS: continue
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            e = ref(it)
            if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
            print(f'--- V{ti+1} {item_start(e):.2f} item ObjectID={e.attrib.get("ObjectID")}')
            for co in components(e):
                if co is None: continue
                print('  component', co.findtext('MatchName'), co.findtext('DisplayName'), 'ID', co.attrib.get('ObjectID'))
                for k, pp in params(co).items():
                    v = get_static(pp)
                    kf = keyframes(pp)
                    txt = ''
                    for sub in pp.iter():
                        if sub.tag in ('StartKeyframeValue', 'Value') and sub.text and len(sub.text) > 40:
                            try:
                                b = base64.b64decode(sub.text)
                                strs = re.findall(rb'(?:[\x20-\x7e]|[\xea-\xed][\x80-\xbf]{2}){3,}', b)
                                txt = ' | '.join(s.decode('utf-8', 'replace') for s in strs[:12])
                            except Exception: pass
                    print(f'    {k[:40]:40} {str(v)[:60]:60} {"kf" if kf else ""} {txt[:200]}')
