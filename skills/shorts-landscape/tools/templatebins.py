"""usage: templatebins.py <템플릿.prproj> [--dry]

One-off bin cleanup for F:\\영상 편집\\템플릿\\템플릿.prproj (2026-11-15).
1. Media that point at another long-form project's copies (…\\게임의 랜덤 소스\\…) are relinked to the original
   file in F:\\youtube_source when it exists with the same size (path map json gives the origin).
2. Items that then point at a file another item already holds are removed when no sequence uses them.
3. The imported youtube_source / 짚톡 bins are regrouped by kind at the root:
   브금 / 효과음 / 모션 오버레이 / 채널, plus _스타일 and the sequences.
Backup: F:\\숏츠 편집\\_백업\\템플릿 before-templatebins[-k].prproj
"""
import sys, os, json, shutil, copy, uuid, unicodedata
here = r'F:\숏츠 편집\_가로전환_도구'
PRJ = sys.argv[1]; DRY_ = '--dry' in sys.argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
DRY = DRY_  # landscape_all redefines DRY
N = lambda s: unicodedata.normalize('NFC', s or '')

RUID = next(u for u, e in pis.items() if e.tag == 'RootProjectItem')
par = {}
for u, e in pis.items():
    for it in e.findall('ProjectItemContainer/Items/Item'): par[it.attrib['ObjectURef']] = u
def children(u): return [byuid[i.attrib['ObjectURef']] for i in pis[u].findall('ProjectItemContainer/Items/Item') if i.attrib['ObjectURef'] in byuid]  # incl. StyleProjectItem
def detach(uid):
    p = par.pop(uid, None)
    if p is None: return
    lst = pis[p].find('ProjectItemContainer/Items')
    for it in lst.findall('Item'):
        if it.attrib['ObjectURef'] == uid: lst.remove(it)
    for i, it in enumerate(lst.findall('Item')): it.set('Index', str(i))
def attach(p, uid):
    lst = pis[p].find('ProjectItemContainer/Items')
    ET.SubElement(lst, 'Item', {'Index': str(len(lst.findall('Item'))), 'ObjectURef': uid}); par[uid] = p
shape = next(e for e in pis.values() if e.tag == 'BinProjectItem')
def get_bin(pu, name):
    b = next((c for c in children(pu) if c.tag == 'BinProjectItem' and nm(c) == name), None)
    if b is None:
        b = copy.deepcopy(shape); b.set('ObjectUID', str(uuid.uuid4())); b.find('ProjectItem/Name').text = name
        props = b.find('ProjectItem/Node/Properties')
        for x in list(props):
            if x.tag in ('AutoCloned', 'Column.PropertyText.Label'): props.remove(x)
        for x in list(b.find('ProjectItemContainer/Items')): b.find('ProjectItemContainer/Items').remove(x)
        root.append(b); pis[b.attrib['ObjectUID']] = b; byuid[b.attrib['ObjectUID']] = b
        attach(pu, b.attrib['ObjectUID'])
    return b.attrib['ObjectUID']
def path_of(names):
    cur = RUID
    for n in names:
        cur = next((c.attrib['ObjectUID'] for c in children(cur) if c.tag == 'BinProjectItem' and nm(c) == n), None)
        if cur is None: return None
    return cur

# used media (sequences, nested)
used = set()
def used_media(seq, seen):
    for el in seq_graph(seq):
        for s in el.iter():
            u = s.attrib.get('ObjectURef'); t = byuid.get(u) if u else None
            if t is None: continue
            if t.tag == 'Media': used.add(t.attrib['ObjectUID'])
            if t.tag == 'Sequence' and t is not seq and id(t) not in seen: seen.add(id(t)); used_media(t, seen)
for e in list(pis.values()):
    s = seq_of_item(e) if e.tag == 'ClipProjectItem' else None
    if s is not None: used_media(s, set())

# 1. relink copies inside another project's folder back to the original
origin = {}
for mp in [r'F:\영상 편집\게임의 랜덤\게임의 랜덤 소스 경로맵.json']:
    for a, b in json.load(open(mp, encoding='utf-8')).items(): origin[N(b).lower()] = a
YT = r'F:\youtube_source'
def find_original(p):
    seen = set()
    while N(p).lower() in origin and p not in seen: seen.add(p); p = origin[N(p).lower()]
    if p.lower().startswith(YT.lower()): return p
    # fall back: same name + size anywhere in 00_자주쓰는
    for d, _, fs in os.walk(os.path.join(YT, '00_자주쓰는')):
        if os.path.basename(p) in fs: return os.path.join(d, os.path.basename(p))
    return None
DIR = os.path.dirname(os.path.abspath(PRJ))
def relink(me, newp):
    for tag in ('FilePath', 'ActualMediaFilePath'):
        if me.find(tag) is not None: me.find(tag).text = newp
    for rp in me.findall('RelativePath'): rp.text = os.path.relpath(newp, DIR) if os.path.splitdrive(newp)[0] == os.path.splitdrive(DIR)[0] else newp
    if me.find('Title') is not None: me.find('Title').text = os.path.basename(newp)
    for tag in ('MediaFileHistory0', 'MediaFileHistory1', 'MediaFileHistory2', 'CCFileModTime', 'OfflineReason'):  # state hashes may hold data other objects share
        for x in me.findall(tag): me.remove(x)
    for x in list(me.iter()):
        for tag in ('ConformedAudioPath', 'PeakFilePath'):
            for y in x.findall(tag): x.remove(y)
items = [e for e in pis.values() if e.tag == 'ClipProjectItem' and seq_of_item(e) is None]
for e in items:
    me = media_of(e); fp = me.findtext('FilePath') if me is not None else None
    if not fp or not os.path.normcase(fp).startswith(os.path.normcase(r'F:\영상 편집')): continue
    o = find_original(fp)
    if o and os.path.exists(o) and os.path.exists(fp) and os.path.getsize(o) == os.path.getsize(fp):
        print(f'  다시 연결 {nm(e)}: {fp} -> {o}'); relink(me, o)
    else:
        print(f'  !! 원본 못 찾음 {nm(e)}: {fp}')

# 2. duplicates: same file held by several items -> keep one (prefer a used one), drop unused others
byfile = {}
for e in items:
    me = media_of(e); fp = me.findtext('FilePath') if me is not None else None
    if fp: byfile.setdefault(os.path.normcase(N(fp)), []).append(e)
removed = 0
keep_of = {}
for fp, es in byfile.items():
    if len(es) < 2: continue
    es.sort(key=lambda e: (media_of(e).attrib['ObjectUID'] not in used, not os.path.normcase(fp).startswith(os.path.normcase(YT)) ))
    keep_of[fp] = es[0]
    for e in es[1:]:
        if media_of(e).attrib['ObjectUID'] in used: continue
        detach(e.attrib['ObjectUID']); root.remove(e); del pis[e.attrib['ObjectUID']]; removed += 1
print(f'  중복 항목 지움 {removed}개')

# 3. regroup
YTB = path_of(['youtube_source'])
plan = [  # (현재 경로, 새 상위, 새 이름)
    (['youtube_source', '브금'], '브금', '자주쓰는'),
    (['youtube_source', 'audio'], '브금', 'OpenTracks TOP100'),
    (['youtube_source', '덕디_무료BGM'], '브금', '덕디 무료BGM'),
    (['youtube_source', '효과음 01'], '효과음', '자주쓰는'),
    (['youtube_source', '덕디_무료효과음'], '효과음', '덕디 무료효과음'),
    (['youtube_source', 'OX_체크_동그라미_Freeticon'], '모션 오버레이', 'OX 체크 동그라미'),
    (['youtube_source', '화살표_애니메이션'], '모션 오버레이', '화살표 애니메이션'),
    (['youtube_source', '채널_인트로아웃트로'], '채널', '인트로 아웃트로'),
    (['sesang06-짚톡-모음'], '채널', '짚톡 모음'),
]
for cur, top, new in plan:
    u = path_of(cur)
    if u is None: sys.exit(f'빈 없음: {"/".join(cur)}')
    detach(u); attach(get_bin(RUID, top), u); pis[u].find('ProjectItem/Name').text = new
    print(f'  {"/".join(cur)} -> {top}/{new}')
# loose root clips: 아웃트로 -> 채널/인트로 아웃트로
for c in children(RUID):
    if c.tag == 'ClipProjectItem' and seq_of_item(c) is None:
        tgt = path_of(['채널', '인트로 아웃트로']) if '아웃트로' in nm(c) else get_bin(RUID, '기타')
        detach(c.attrib['ObjectUID']); attach(tgt, c.attrib['ObjectUID']); print(f'  루트 {nm(c)} -> {nm(pis[tgt])}')
# leftover items of _라이브러리 브금 (OpenTracks links) -> 브금/OpenTracks TOP100 ; then drop empty bins
def drain(names, dest):
    u = path_of(names)
    if u is None: return
    for c in children(u):
        if c.tag == 'ClipProjectItem': detach(c.attrib['ObjectUID']); attach(dest, c.attrib['ObjectUID']); print(f'  {"/".join(names)}/{nm(c)} -> {nm(pis[dest])}')
drain(['_라이브러리', '브금'], path_of(['브금', 'OpenTracks TOP100']))
def prune(u):
    for c in children(u):
        if c.tag == 'BinProjectItem': prune(c.attrib['ObjectUID'])
    if u != RUID and pis[u].tag == 'BinProjectItem' and not children(u):
        print(f'  빈 빈 지움 {nm(pis[u])}'); detach(u); root.remove(pis[u]); del pis[u]
prune(RUID)
# root order: _스타일, sequences, 브금, 효과음, 모션 오버레이, 채널, rest
rank = {'_스타일': 0, '브금': 2, '효과음': 3, '모션 오버레이': 4, '채널': 5}
lst = pis[RUID].find('ProjectItemContainer/Items'); its = lst.findall('Item')
def rk(it):
    t = byuid.get(it.attrib['ObjectURef'])
    if t is None: return 9
    if t.tag != 'ClipProjectItem' and t.tag != 'BinProjectItem': return 8
    if t.tag == 'ClipProjectItem' and seq_of_item(t) is not None: return 1
    return rank.get(nm(t), 8)
its = [x for _, x in sorted(enumerate(its), key=lambda p: (rk(p[1]), p[0]))]
for x in list(lst): lst.remove(x)
for i, x in enumerate(its): x.set('Index', str(i)); lst.append(x)

if DRY: print('(dry run)'); sys.exit(0)
BAK = r'F:\숏츠 편집\_백업'; stem = '템플릿 before-templatebins'
bak, k = os.path.join(BAK, stem + '.prproj'), 1
while os.path.exists(bak): k += 1; bak = os.path.join(BAK, f'{stem}-{k}.prproj')
shutil.copy2(PRJ, bak); print('백업', bak)
data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(PRJ, 'wb') as f: f.write(data)
print('저장', PRJ)
