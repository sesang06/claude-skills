"""usage: labeldump.py <prproj> <number> -- closure of the first game-title label item of '<title> (가로)':
every object reachable from the track item (tag, id), plus references that leave the closure."""
import sys, os, json, re
here = os.path.dirname(os.path.abspath(__file__))
PRJ, NUM = sys.argv[1], sys.argv[2]
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
name = next(t.split(' ', 1)[1] for t in titles if t.split(' ', 1)[0] == NUM)
pi = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name + ' (가로)' and seq_of_item(e) is not None)
seq = seq_of_item(pi)
label = None
for tg in seq.findall('TrackGroups/TrackGroup'):
    gg = ref(tg.find('Second'))
    if gg is None or gg.tag != 'VideoTrackGroup': continue
    for tr in gg.findall('TrackGroup/Tracks/Track'):
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            e = ref(it)
            if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
            for ps in text_layers(e):
                x, y = pt(get_static(pget(ps, '위치')))
                if near(x, 51 / 1920, 0.003) and near(y, 240 / 1080, 0.003) and label is None: label = (e, ref(tr))
e, track = label
print('track item', e.tag, e.attrib, 'track', track.tag, track.attrib)
stack, seen, order, ext = [e], set(), [], []
STOP = {'ClipProjectItem', 'BinProjectItem', 'RootProjectItem', 'Sequence', 'Project', 'VideoClipTrack', 'VideoTrackGroup'}
while stack:
    el = stack.pop()
    if id(el) in seen: continue
    seen.add(id(el)); order.append(el)
    for s in el.iter():
        if s is el: continue
        t = byid.get(s.attrib['ObjectRef']) if 'ObjectRef' in s.attrib else byuid.get(s.attrib['ObjectURef']) if 'ObjectURef' in s.attrib else None
        if t is None: continue
        if t.tag in STOP: ext.append((el.tag, s.tag, t.tag)); continue
        stack.append(t)
import collections
print('closure', len(order), collections.Counter(x.tag for x in order))
print('external refs', collections.Counter(ext))
hashes = [s.attrib['BinaryHash'] for x in order for s in x.iter() if 'BinaryHash' in s.attrib]
print('binary hashes', len(hashes))
for x in order[:6]:
    s = ET.tostring(x, encoding='unicode')
    print('-----', x.tag); print(re.sub(r'>[A-Za-z0-9+/=]{80,}<', '>…<', s)[:1500])
