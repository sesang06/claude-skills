"""Long-form title / game-title layers in '노가다를 없애는 게임의 보상 설계법 (가로)' + text styles.
usage: python fix186.py <in.prproj> <out.prproj> [--dry]

- title (V5): the line break becomes a space (one line); clip Motion and the graphic's vector motion are reset
  to identity so the graphic's frame is the 1920x1080 frame (center guides line up); the text layer itself is
  placed top-center with the same on-screen size as before (scale 50 x 60% -> 30%).
- game-title mentions (V4): same identity reset; text layer at the same on-screen x, ~60px higher.
- new text styles '롱폼 제목' / '롱폼 게임제목' (copies of the existing '제목' / '게임설명' styles) and the
  layers above are linked to them."""
import sys, os, gzip, base64, re, uuid, copy
here = os.path.dirname(os.path.abspath(__file__))
IN, MY_OUT = sys.argv[1], sys.argv[2]
MY_DRY = '--dry' in sys.argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', IN, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(IN).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())

SEQ = '노가다를 없애는 게임의 보상 설계법 (가로)'
TITLE_Y = 146 / 1080          # first-line anchor, where the first line already was
LABEL_POS = (51 / 1920, 195 / 1080)

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

def set_blob(pp, b):
    v = pp.find('StartKeyframeValue')
    v.text = base64.b64encode(b).decode()
    v.set('BinaryHash', new_hash(len(b)))

def get_blob(pp):
    v = pp.find('StartKeyframeValue')
    return base64.b64decode((v.text or '').strip() or blobs[v.attrib['BinaryHash']])

def comp(e, match):
    return next((co for co in components(e) if co is not None and co.findtext('MatchName') == match), None)

def reset_identity(e):
    for match in ('AE.ADBE Motion', 'AE.ADBE Graphic Group'):
        co = comp(e, match)
        ps = params(co)
        set_static(pget(ps, '위치'), '0.5:0.5'); set_static(pget(ps, '비율 조정'), '100.')
        set_static(pget(ps, '기준점'), '0.5:0.5')

# --- styles: copy '제목' / '게임설명' StyleProjectItems with fresh ids
styles = {e.findtext('ProjectItem/Name'): e for e in root if e.tag == 'StyleProjectItem'}
def clone_style(src_name, new_name):
    if new_name in styles: return styles[new_name]
    s = styles[src_name]
    c_old = byid[s.find('Component').attrib['ObjectRef']]
    c_new = copy.deepcopy(c_old); c_new.set('ObjectID', new_id())
    newp = []
    for p in c_new.findall('.//Params/Param'):
        pp = copy.deepcopy(byid[p.attrib['ObjectRef']]); pp.set('ObjectID', new_id()); p.set('ObjectRef', pp.attrib['ObjectID'])
        v = pp.find('StartKeyframeValue')
        if v is not None and v.attrib.get('BinaryHash') and not (v.text or '').strip():
            v.text = blobs[v.attrib['BinaryHash']]  # carry the data so the copy is self-contained
        newp.append(pp)
    for x in c_new.iter():
        if x.tag.endswith('PrivateData') and x.attrib.get('BinaryHash') and not (x.text or '').strip():
            x.text = blobs.get(x.attrib['BinaryHash'], '')
    s_new = copy.deepcopy(s); s_new.set('ObjectUID', str(uuid.uuid4()))
    s_new.find('ProjectItem/Name').text = new_name
    s_new.find('Component').set('ObjectRef', c_new.attrib['ObjectID'])
    register([c_new] + newp + [s_new])
    add_to_bin(parent[s.attrib['ObjectUID']], [s_new])
    styles[new_name] = s_new
    print('style', new_name, '<-', src_name)
    return s_new
st_title = clone_style('제목', '롱폼 제목')
st_game = clone_style('게임설명', '롱폼 게임제목')

def link_style(text_comp, style):
    comp_el = text_comp.find('Component')
    pss = comp_el.findall('ParentStyle')
    for p in pss[1:]: comp_el.remove(p)
    ps = pss[0] if pss else ET.SubElement(comp_el, 'ParentStyle')
    ps.attrib.clear(); ps.set('ObjectURef', style.attrib['ObjectUID'])

seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None))
g = next(ref(tg.find('Second')) for tg in seq.findall('TrackGroups/TrackGroup') if ref(tg.find('Second')).tag == 'VideoTrackGroup')
tracks = g.findall('TrackGroup/Tracks/Track')
def items(ti):
    return [ref(it) for it in ref(tracks[ti]).findall('.//TrackItems/TrackItem') if ref(it) is not None and ref(it).find('ClipTrackItem/TrackItem/End') is not None]

for e in items(4):  # V5 title
    t = comp(e, 'AE.ADBE Text'); tp = params(t)
    b = bytearray(get_blob(pget(tp, '소스 텍스트')))
    n = b.count(b'\r')
    b = bytes(b).replace(b'\r', b' ')
    set_blob(pget(tp, '소스 텍스트'), b)
    reset_identity(e)
    set_static(pget(tp, '위치'), f'0.5:{TITLE_Y}')
    set_static(pget(tp, '비율 조정'), '30.'); set_static(pget(tp, '가로 비율'), '30.')
    inst = t.find('Component/InstanceName')
    link_style(t, st_title)
    print(f'title {item_start(e):.2f}: line breaks -> space {n}, top-center')

for e in items(3):  # V4 game-title mentions
    t = comp(e, 'AE.ADBE Text'); tp = params(t)
    reset_identity(e)
    set_static(pget(tp, '위치'), f'{LABEL_POS[0]}:{LABEL_POS[1]}')
    link_style(t, st_game)
    print(f'game title {item_start(e):.2f}: {t.findtext("Component/InstanceName")}')

if not MY_DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(MY_OUT, 'wb') as fh: fh.write(data)
    print('WROTE', MY_OUT)
