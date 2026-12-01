"""Apply the '노가다를 없애는 게임의 보상 설계법 (가로)' long-form text layout to every other '(가로)' sequence.
usage: python fixlongform.py <in.prproj> <out.prproj> [--dry]

- long-form title graphic (clip Motion at the relayout's top-left title spot): clip Motion and vector motion
  reset to identity; the layer with style '제목' becomes one line (line breaks -> spaces), top-center at
  y=146px, scale 30% (same on-screen size), style '롱폼 제목'.
- game-title mention graphic (clip Motion at the relayout's label spot): identity; layers with style
  '게임설명' go to (51, 240)px, style '롱폼 게임제목'.
Template leftovers outside the frame are left alone. Run graphicframe.py afterwards for the 1920x1080 frame."""
import sys, os, gzip, base64, re, uuid
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
IN, MY_OUT = argv[0], argv[1]
MY_DRY = '--dry' in argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', IN, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(IN).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
REF = '노가다를 없애는 게임의 보상 설계법 (가로)'
TITLE_POS = f'0.5:{146 / 1080}'
LABEL_POS = f'{51 / 1920}:{240 / 1080}'

import unicodedata
stylename = {e.attrib['ObjectUID']: unicodedata.normalize('NFC', e.findtext('ProjectItem/Name') or '') for e in root if e.tag == 'StyleProjectItem'}
style_uid = {v: k for k, v in stylename.items()}
# the long-form styles were renamed '롱폼 …' -> '가로 …' in the project; accept either
T_STYLE = next(n for n in ('롱폼 제목', '가로 제목') if n in style_uid)
L_STYLE = next(n for n in ('롱폼 게임제목', '가로 게임제목') if n in style_uid)
TITLE_STYLES = ('제목', '롱폼 제목', '세로 제목', '가로 제목')
LABEL_STYLES = ('게임설명', '롱폼 게임제목', '세로 게임제목', '가로 게임제목')

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

def safe_params(co):
    out = {}
    for p in co.findall('Component/Params/Param'):
        pp = ref(p)
        if pp is None: continue
        n = pp.find('Name'); pid = pp.find('ParameterID')
        out[(n.text if n is not None and n.text else '') + '#' + (pid.text if pid is not None else '')] = pp
    return out

def style_of(co):
    ps = co.find('Component/ParentStyle')
    return stylename.get(ps.attrib.get('ObjectURef')) if ps is not None else None

def set_style(co, name):
    comp_el = co.find('Component')
    pss = comp_el.findall('ParentStyle')
    for p in pss[1:]: comp_el.remove(p)
    ps = pss[0] if pss else ET.SubElement(comp_el, 'ParentStyle')
    ps.attrib.clear(); ps.set('ObjectURef', style_uid[name])

def identity(e):
    for match in ('AE.ADBE Motion', 'AE.ADBE Graphic Group'):
        co = next((c for c in components(e) if c is not None and c.findtext('MatchName') == match), None)
        if co is None: continue
        ps = safe_params(co)
        set_static(pget(ps, '위치'), '0.5:0.5'); set_static(pget(ps, '비율 조정'), '100.'); set_static(pget(ps, '기준점'), '0.5:0.5')

def one_line(pp):
    v = pp.find('StartKeyframeValue')
    b = base64.b64decode((v.text or '').strip() or blobs[v.attrib['BinaryHash']])
    n = b.count(b'\r')
    if n:
        b = b.replace(b'\r', b' ')
        v.text = base64.b64encode(b).decode(); v.set('BinaryHash', new_hash(len(b)))
    return n

tot_t = tot_l = 0
for pi in sorted(pis.values(), key=lambda e: nm(e) or ''):
    title = nm(pi) or ''
    if pi.tag != 'ClipProjectItem' or not title.endswith(' (가로)') or title == REF: continue
    seq = seq_of_item(pi)
    if seq is None: continue
    nt = nl = 0
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'VideoTrackGroup': continue
        for tr in g.findall('TrackGroup/Tracks/Track'):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                texts = [c for c in components(e) if c is not None and c.findtext('MatchName') == 'AE.ADBE Text']
                if not texts: continue
                mot = next((c for c in components(e) if c is not None and c.findtext('MatchName') == 'AE.ADBE Motion'), None)
                mp = get_static(pget(safe_params(mot), '위치')) if mot is not None else ''
                if mp.startswith('0.178'):
                    tl = [c for c in texts if style_of(c) in TITLE_STYLES]
                    if not tl: continue
                    identity(e)
                    for c in tl:
                        ps = safe_params(c)
                        one_line(pget(ps, '소스 텍스트'))
                        set_static(pget(ps, '위치'), TITLE_POS)
                        set_static(pget(ps, '비율 조정'), '30.'); set_static(pget(ps, '가로 비율'), '30.')
                        set_style(c, T_STYLE)
                    nt += 1
                elif mp.startswith('0.1119'):
                    ll = [c for c in texts if style_of(c) in LABEL_STYLES]
                    if not ll: continue
                    identity(e)
                    for c in ll:
                        set_static(pget(safe_params(c), '위치'), LABEL_POS)
                        set_style(c, L_STYLE)
                    nl += 1
    tot_t += nt; tot_l += nl
    print(f'{title}: titles {nt}, game titles {nl}')
print('total titles', tot_t, 'game titles', tot_l)
if not MY_DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(MY_OUT, 'wb') as fh: fh.write(data)
    print('WROTE', MY_OUT)
