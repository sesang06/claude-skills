"""usage: gamedump.py <prproj> <number>...  -- list video clips (track, start-end, file / text) of '<title> (가로)'
sequences, marking game-title labels (text layer at (51/1920, 240/1080)) with GAME."""
import sys, os, gzip, re, base64, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
PRJ, NUMS = sys.argv[1], sys.argv[2:]
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(PRJ).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
def text_of(sv):
    d = (sv.text or '').strip() or blobs.get(sv.attrib.get('BinaryHash'))
    if not d: return '?'
    t = fb.parse(base64.b64decode(d))
    v = t.fields[0].fields.get(0)
    return ''.join(r.fields[0].s for r in v.items if 0 in r.fields) if isinstance(v, fb.Vec) else '?'
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
for t in titles:
    num, name = t.split(' ', 1)
    if num not in NUMS: continue
    pi = next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name + ' (가로)' and seq_of_item(e) is not None), None)
    if pi is None: continue
    seq = seq_of_item(pi)
    print('=====', num, name)
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'VideoTrackGroup': continue
        for ti, tr in enumerate(gg.findall('TrackGroup/Tracks/Track')):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                st = item_start(e); en = int(e.findtext('ClipTrackItem/TrackItem/End')) / TICKS
                dims, fp, mcu, sub = item_media(e)
                desc = os.path.basename(fp) if fp else ''
                for ps in text_layers(e):
                    x, y = pt(get_static(pget(ps, '위치')))
                    sv = pget(ps, '소스 텍스트').find('StartKeyframeValue')
                    tag = 'GAME ' if near(x, 51 / 1920, 0.003) and near(y, 240 / 1080, 0.003) else ''
                    if tag or not desc: desc += f' {tag}[{text_of(sv)[:40]!r} @({x:.3f},{y:.3f})]' if sv is not None else ''
                print(f'  V{ti+1} {st:6.2f}-{en:6.2f} {desc}')
