"""usage: titlecmp.py <prproj> [lo hi]
For each '<title> (가로)' sequence, find the long-form title text-layer blob (text layer at (0.5,146/1080), scale 30)
and compare it with the one of the reference sequence (186): length, and which 4-byte words differ outside the
text strings. Also lists the style names found in the blobs."""
import sys, os, json, base64, struct, re, gzip
here = os.path.dirname(os.path.abspath(__file__))
PRJ = sys.argv[1]
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 999
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(PRJ).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))

def title_blob(seqname):
    pi = next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == seqname and seq_of_item(e) is not None), None)
    if pi is None: return None
    seq = seq_of_item(pi)
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'VideoTrackGroup': continue
        for tr in g.findall('TrackGroup/Tracks/Track'):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                for co in components(e):
                    if co is None: continue
                    ps = params(co)
                    pos = pget(ps, '위치'); st = pget(ps, '소스 텍스트')
                    if pos is None or st is None: continue
                    x, y = pt(get_static(pos))
                    if abs(x - 0.5) < 0.003 and abs(y - 146 / 1080) < 0.003:
                        sv = st.find('StartKeyframeValue')
                        d = (sv.text or '').strip() or blobs.get(sv.attrib.get('BinaryHash'))
                        return base64.b64decode(d), sv.attrib.get('BinaryHash')
    return None

refb = title_blob('노가다를 없애는 게임의 보상 설계법 (가로)')
print('reference blob', len(refb[0]) if refb else None)
def strings(b):
    return [m.group().decode('utf-8', 'replace') for m in re.finditer(rb'(?:[\x20-\x7e]|[\xea-\xed][\x80-\xbf]{2}){3,}', b)]
print('ref strings', strings(refb[0])[:8])
same = diff = 0
for t in titles:
    num, name = t.split(' ', 1)
    if not (lo <= int(num.split('-')[0]) <= hi): continue
    r = title_blob(name + ' (가로)')
    if r is None: print(num, 'no title blob'); continue
    b = r[0]
    print(num, name[:18], 'len', len(b), 'strings', strings(b)[:5])
