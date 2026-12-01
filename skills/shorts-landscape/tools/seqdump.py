"""usage: seqdump.py <prproj> <sequence name> [t0 t1]  -- video items in [t0,t1]: track, time, media, components,
text layers (text, pos, scale), keyframed params (name: keyframes as time:value)."""
import sys, os, gzip, re, base64
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
PRJ, SEQ = sys.argv[1], sys.argv[2]
T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; T1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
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
    try:
        t = fb.parse(base64.b64decode(d)); v = t.fields[0].fields.get(0)
        return ''.join(r.fields[0].s for r in v.items if 0 in r.fields) if isinstance(v, fb.Vec) else '?'
    except Exception as ex: return f'<{ex}>'
pi = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None)
seq = seq_of_item(pi)
print('dims', seq_dims(seq))
for tg in seq.findall('TrackGroups/TrackGroup'):
    gg = ref(tg.find('Second'))
    if gg is None or gg.tag != 'VideoTrackGroup': continue
    for ti, tr in enumerate(gg.findall('TrackGroup/Tracks/Track')):
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            e = ref(it)
            if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
            st = item_start(e); en = int(e.findtext('ClipTrackItem/TrackItem/End')) / TICKS
            if en < T0 or st > T1: continue
            dims, fp, mcu, sub = item_media(e)
            sc = ref(sub.find('Clip')) if sub is not None else None
            inp = int(sc.findtext('Clip/InPoint') or 0) / TICKS if sc is not None else 0
            print(f'V{ti+1} {st:6.2f}-{en:6.2f} in={inp:.2f} {os.path.basename(fp) if fp else "?"} dims={dims}')
            for co in components(e):
                if co is None: continue
                mn = co.findtext('MatchName') or co.findtext('Component/MatchName') or co.tag
                ps = params(co)
                st_ = pget(ps, '소스 텍스트')
                extra = ''
                if st_ is not None and st_.find('StartKeyframeValue') is not None:
                    extra = ' TEXT=' + repr(text_of(st_.find('StartKeyframeValue'))[:60])
                stat = []; kfs = []
                for k, pp in ps.items():
                    name = k.split('#')[0]
                    if not name: continue
                    if keyframes(pp): kfs.append(f'{name}: ' + ' '.join(f'{int(x.split(",")[0])/TICKS:.2f}:{x.split(",")[1]}' for x in keyframes(pp)[:60]))
                    elif name in ('위치', '비율 조정', '불투명도', '회전', '기준점', '크기', '모양 크기', '자르기 왼쪽', '자르기 오른쪽', '자르기 위쪽', '자르기 아래쪽'):
                        v = get_static(pp)
                        if v is not None: stat.append(f'{name}={v}')
                print(f'     [{mn}]{extra} ' + ' '.join(stat))
                for k in kfs: print('        KF ' + k)
