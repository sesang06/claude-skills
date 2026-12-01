"""usage: labeltrack.py <prproj> <number> <track index 1-based> -- timing fields of a track's items + StyleProjectItems."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
PRJ, NUM, TI = sys.argv[1], sys.argv[2], int(sys.argv[3])
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
name = next(t.split(' ', 1)[1] for t in titles if t.split(' ', 1)[0] == NUM)
pi = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name + ' (가로)' and seq_of_item(e) is not None)
seq = seq_of_item(pi)
for tg in seq.findall('TrackGroups/TrackGroup'):
    gg = ref(tg.find('Second'))
    if gg is None or gg.tag != 'VideoTrackGroup': continue
    trs = gg.findall('TrackGroup/Tracks/Track')
    print('video tracks', len(trs))
    T = ref(trs[TI - 1])
    s = ET.tostring(T, encoding='unicode')
    print(s[:3000])
    for it in T.findall('.//TrackItems/TrackItem'):
        e = ref(it)
        if e is None: continue
        sub = ref(e.find('ClipTrackItem/SubClip')); cl = ref(sub.find('Clip')) if sub is not None else None
        print(e.tag, e.findtext('ClipTrackItem/TrackItem/Start'), e.findtext('ClipTrackItem/TrackItem/End'),
              cl.findtext('Clip/InPoint') if cl is not None else None, cl.findtext('Clip/OutPoint') if cl is not None else None,
              sub.find('MasterClip').attrib if sub is not None else None)
for x in root:
    if x.tag == 'StyleProjectItem': print('style', x.attrib.get('ObjectUID'), x.findtext('ProjectItem/Name'))
