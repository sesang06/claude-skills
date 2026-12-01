"""Unify and rename caption / text styles.
usage: python stylefix.py <in.prproj> <out.prproj> [--dry]

- portrait caption tracks of the numbered shorts -> the latest portrait caption style (track style +
  template copied from '노가다를 없애는 게임의 보상 설계법', i.e. '폰트 크기 조절');
- caption items (portrait shorts and every '(가로)' sequence): older font size 90.817 -> 70 (latest);
- styles renamed so portrait / landscape read at a glance; styles left without users get a '(구) ' prefix."""
import sys, os, gzip, base64, re, uuid, copy
argv = sys.argv[1:]
IN, MY_OUT = argv[0], argv[1]
MY_DRY = '--dry' in argv
here = os.path.dirname(os.path.abspath(__file__))
code = open(os.path.join(here, 'caprestore.py'), encoding='utf-8').read().split("import copy\ndef caption_tracks")[0]
sys.argv = [sys.argv[0], IN, 'NUL']
exec(code)  # root, byid, byuid, ref, nm, seqs, caption_items, blob_of, new_hash, blobs

def caption_tracks(seq):
    out = []
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'DataTrackGroup': continue
        out += [ref(tr) for tr in g.findall('TrackGroup/Tracks/Track') if ref(tr) is not None and ref(tr).find('.//CaptionDataTemplateStyle') is not None]
    return out

numbered = set()
for e in byuid.values():
    if e.tag == 'BinProjectItem':
        m = re.match(r'^\d{3} (.+)$', nm(e) or '')
        if m: numbered.add(m.group(1).rstrip('?'))
def is_short(title): return title.rstrip('?') in numbered or title in numbered

REF_P = '노가다를 없애는 게임의 보상 설계법'
ref_tr = caption_tracks(seqs[REF_P])[0]
REF_STYLE = {t: copy.deepcopy(ref_tr.find('.//' + t)) for t in ('CaptionDataTemplateStyle', 'ParentStyle')}
ts = REF_STYLE['CaptionDataTemplateStyle']
if not (ts.text or '').strip(): ts.text = blobs[ts.attrib['BinaryHash']]
ts.set('BinaryHash', new_hash(len(base64.b64decode(ts.text))))

OLD_SIZE = bytes.fromhex('2000000044a2b542e0ffffff')
NEW_SIZE = bytes.fromhex('20000000' '00008c42' 'e0ffffff')
n_tracks = n_items = 0
for title, seq in sorted(seqs.items()):
    landscape = title.endswith(' (가로)')
    if not landscape and not is_short(title): continue
    if not landscape:
        for tr in caption_tracks(seq):
            cur = tr.find('.//ParentStyle')
            if cur is not None and cur.attrib.get('ObjectURef') == REF_STYLE['ParentStyle'].attrib['ObjectURef']: continue
            for tag in ('CaptionDataTemplateStyle', 'ParentStyle'):
                holder = next((x for x in tr.iter() if any(c.tag == tag for c in x)), None)
                if holder is None: continue
                old = holder.find(tag); i = list(holder).index(old)
                holder.remove(old); holder.insert(i, copy.deepcopy(REF_STYLE[tag]))
            n_tracks += 1
    for ti, st, blk in caption_items(seq):
        b = blob_of(blk)
        if b is None or OLD_SIZE not in b: continue
        b = b.replace(OLD_SIZE, NEW_SIZE)
        for old in blk.findall('FormattedTextData'): blk.remove(old)
        f = ET.SubElement(blk, 'FormattedTextData', {'Encoding': 'base64', 'BinaryHash': new_hash(len(b))})
        f.text = base64.b64encode(b).decode()
        n_items += 1
print('portrait caption tracks restyled', n_tracks, '| caption items font 90.8 -> 70', n_items)

RENAME = {'폰트 크기 조절': '세로 자막', '가로형 텍스트 자막': '가로 자막', '제목': '세로 제목', '게임설명': '세로 게임제목',
          '롱폼 제목': '가로 제목', '롱폼 게임제목': '가로 게임제목'}
raw_after = ET.tostring(root, encoding='unicode')
seen_old = {}
for e in root:
    if e.tag != 'StyleProjectItem': continue
    n = e.find('ProjectItem/Name'); old = n.text
    users = raw_after.count(e.attrib['ObjectUID']) - 1
    if old in RENAME: n.text = RENAME[old]
    elif not old.startswith('(구)'):
        k = seen_old.get(old, 0) + 1; seen_old[old] = k
        n.text = '(구) ' + old + (f' {k}' if sum(1 for x in root if x.tag == 'StyleProjectItem' and x.findtext('ProjectItem/Name') == old) > 1 or k > 1 else '')
    print(f'style {old!r} -> {n.text!r} (refs {users})')

if not MY_DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(MY_OUT, 'wb') as fh: fh.write(data)
    print('WROTE', MY_OUT)
