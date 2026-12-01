"""usage: specsurvey.py <prproj> [number-range lo hi]
Compare every '<title> (가로)' sequence against the 186 (가로) reference spec:
  - longform title graphic (text layer pos ~ (0.5, 146/1080), scale 30, clip motion identity)
  - game-title graphics (text layer pos (51/1920, 240/1080), clip motion identity)
  - caption blobs (FormattedTextData) vertical offset float == 0 after CAP_PAT
  - sequence frame size 1920x1080
Prints one line per sequence with deviations."""
import sys, os, json, base64, struct
here = os.path.dirname(os.path.abspath(__file__))
PRJ = sys.argv[1]
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 999
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
CAP = bytes.fromhex('0c000800000004000a000000')
def near2(a, b, t=0.003): return abs(a - b) < t
bad_total = 0
for t in titles:
    num, name = t.split(' ', 1)
    if not (lo <= int(num.split('-')[0]) <= hi): continue
    pi = next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name + ' (가로)' and seq_of_item(e) is not None), None)
    if pi is None:
        print(num, 'NO (가로)'); continue
    seq = seq_of_item(pi)
    issues = []
    ncap = ncapbad = ntitle = ngame = 0
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None: continue
        if g.tag == 'DataTrackGroup':
            for tr in g.findall('TrackGroup/Tracks/Track'):
                for it in ref(tr).findall('.//TrackItems/TrackItem'):
                    stack, seen = [ref(it)], set()
                    while stack:
                        el = stack.pop()
                        if el is None or id(el) in seen: continue
                        seen.add(id(el))
                        for sub in el.iter():
                            if sub.tag == 'FormattedTextData' and sub.text:
                                b = base64.b64decode(sub.text); i = b.find(CAP)
                                ncap += 1
                                if i >= 0 and abs(struct.unpack_from('<f', b, i + len(CAP))[0]) > 1e-6: ncapbad += 1
                            if 'ObjectRef' in sub.attrib and sub is not el:
                                stack.append(byid.get(sub.attrib['ObjectRef']))
        elif g.tag == 'VideoTrackGroup':
            for tr in g.findall('TrackGroup/Tracks/Track'):
                for it in ref(tr).findall('.//TrackItems/TrackItem'):
                    e = ref(it)
                    if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                    tl = text_layers(e)
                    if not tl: continue
                    mot = next((co for co in components(e) if co is not None and co.findtext('MatchName') == 'AE.ADBE Motion'), None)
                    mident = True
                    if mot is not None:
                        mp = params(mot)
                        mident = get_static(pget(mp, '위치')) == '0.5:0.5' and abs(float(get_static(pget(mp, '비율 조정'))) - 100) < 1e-6
                    for ps in tl:
                        x, y = pt(get_static(pget(ps, '위치'))); sc = float(get_static(pget(ps, '비율 조정')))
                        if near2(x, 0.5) and near2(y, 146 / 1080) and abs(sc - 30) < 0.5:
                            ntitle += 1
                            if not mident: issues.append(f'title@{item_start(e):.0f}s motion')
                        elif near2(x, 51 / 1920) and near2(y, 240 / 1080):
                            ngame += 1
                            if not mident: issues.append(f'game@{item_start(e):.0f}s motion')
                        elif near2(x, 0.5, 0.01) and y < 0.25 and sc < 60:
                            issues.append(f'title? @{item_start(e):.0f}s pos=({x:.3f},{y:.3f}) sc={sc:.0f}')
                        else:
                            issues.append(f'text@{item_start(e):.0f}s pos=({x:.3f},{y:.3f}) sc={sc:.0f}')
    d = seq_dims(seq)
    if d != (1920, 1080): issues.append(f'size {d}')
    if ncapbad: issues.append(f'caption offset!=0: {ncapbad}/{ncap}')
    if ntitle != 1: issues.append(f'title count {ntitle}')
    bad_total += bool(issues)
    print(num, name[:24], f'cap {ncap} title {ntitle} game {ngame}', '| OK' if not issues else '| ' + '; '.join(issues[:6]) + (f' (+{len(issues)-6})' if len(issues) > 6 else ''))
print('sequences with deviations:', bad_total)
