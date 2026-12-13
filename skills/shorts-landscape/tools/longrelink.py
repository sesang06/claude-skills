"""usage: longrelink.py <prproj> --title=<제목> --num=<번호> [--dry] [--map-out=<json>] [--map-in=<json>]
                      [--keepbin=<빈이름>=<새이름>]

Long-form (F:\\영상 편집\\<폴더>\\) version of relink.py + rawrename.py, laid out like 아스트라:
  <폴더>\\<제목>.prproj
  <폴더>\\<제목> 소스\\<번호> <제목>\\{영상,오디오,이미지,자막}\\...
  <폴더>\\<제목> 소스\\_라이브러리\\{브금,효과음,...}\\...      (F:\\youtube_source, 다른 프로젝트의 _라이브러리)
Every media file the project uses (sequences and project items) that is outside '<제목> 소스' is COPIED there
(originals untouched; an identical-size file already there is reused). Recorder names follow relink.py:
  녹음 (N).m4a -> <제목> 원본 (녹음 N).m4a, 녹음 (N)_내보내기.mp3 -> <제목> 내레이션.mp3, 녹음 (N).srt -> <제목> 자막.srt
  (2nd, 3rd ... -> '내레이션 2', '자막 2'); anything else keeps its file name.
Project items are moved into bins mirroring the folders ('<번호> <제목>' > 영상/오디오/이미지/자막, '_라이브러리' > ...).
Sequences still named '녹음 (N)': the longest -> <제목>, others -> <제목> (녹음 N)[ 2...]. Bins left empty are removed.
The project is saved as <폴더>\\<제목>.prproj (무제.prproj / 무제.prin are renamed), after a backup in
F:\\숏츠 편집\\_백업\\<제목> <원래이름> before-longrelink[-k].prproj.

--map-out  write {original path: new path} of this run (to relink a sibling project to the same copies)
--map-in   no copying: media whose path is in the map are re-pointed to the mapped copy; media under
           --keepbin stay where they are (e.g. a template's imported library); other outside media are copied.
--keepbin  a root bin whose items are left alone (links and place); renamed to <새이름> if given.
           Several bins: --keepbin=_스타일|브금|효과음|모션 오버레이|채널 (projects started from 템플릿).
"""
import sys, os, re, json, shutil, gzip, copy, uuid
here = os.path.dirname(os.path.abspath(__file__))
ARGV0 = sys.argv[1:]
RFLAGS = dict((f[2:].split('=', 1) + [''])[:2] for f in ARGV0 if f.startswith('--'))
(PRJ,) = [a for a in ARGV0 if not a.startswith('--')]
RDRY = 'dry' in RFLAGS
TITLE, NUM = RFLAGS['title'], RFLAGS['num']
MAPIN = json.load(open(RFLAGS['map-in'], encoding='utf-8')) if RFLAGS.get('map-in') else None
KEEP = RFLAGS.get('keepbin', '')
KEEPBIN, KEEPNEW = (KEEP.split('=', 1) + [''])[:2] if KEEP else ('', '')
NOCOPY = 'nocopy' in RFLAGS          # never copy; outside media stay linked where they are
SEQROOT = 'seqroot' in RFLAGS        # sequences go to the root bin instead of '<번호> <제목>'

src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)  # defines root/byuid/pis/parent/nm/ref/seq_of_item/media_of/seq_graph ...
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

PDIR = os.path.dirname(os.path.abspath(PRJ))
SRCROOT = os.path.join(PDIR, f'{TITLE} 소스')
OWN = os.path.join(SRCROOT, f'{NUM} {TITLE}')
LIB = os.path.join(SRCROOT, '_라이브러리')
YT = r'F:\youtube_source'
KIND = {'영상': 'mp4 mov mkv webm avi m4v mts', '오디오': 'mp3 m4a wav aac flac ogg',
        '이미지': 'png jpg jpeg gif webp psd bmp tif tiff svg', '자막': 'srt'}
KIND = {e: k for k, v in KIND.items() for e in v.split()}

def inside(p, d): return os.path.normcase(p).startswith(os.path.normcase(d) + os.sep)
rootpi = next(e for e in pis.values() if e.tag == 'RootProjectItem')
RUID = rootpi.attrib['ObjectUID']

def children(uid):
    return [pis[i.attrib['ObjectURef']] for i in pis[uid].findall('ProjectItemContainer/Items/Item')
            if i.attrib['ObjectURef'] in pis]

KEEPBINS = [b for b in KEEPBIN.split('|') if b]   # several root bins: --keepbin=브금|효과음|... (no rename then)
if len(KEEPBINS) > 1 and KEEPNEW: sys.exit('--keepbin 여러 개일 때는 이름 바꾸기(=새이름) 불가')
keep_uids = []
for kb in KEEPBINS:
    u = next((c.attrib['ObjectUID'] for c in children(RUID) if c.tag == 'BinProjectItem' and nm(c) == kb), None)
    if not u: sys.exit(f'--keepbin 빈 없음: {kb}')
    keep_uids.append(u)
keep_uid = keep_uids[0] if keep_uids else None
def kept(uid):
    while uid in parent:
        if uid in keep_uids: return True
        uid = parent[uid]
    return False

# ---- media in use: every project item + everything sequences reach
item_media = {}   # media uid -> [project items]
for e in pis.values():
    if e.tag == 'ClipProjectItem' and e.find('MasterClip') is not None and seq_of_item(e) is None:
        me = media_of(e)
        if me is not None: item_media.setdefault(me.attrib['ObjectUID'], []).append(e)
seq_items = [e for e in pis.values() if e.tag == 'ClipProjectItem' and seq_of_item(e) is not None]
media = {}
for e in seq_items:
    for el in seq_graph(seq_of_item(e)):
        for s in el.iter():
            t = byuid.get(s.attrib.get('ObjectURef', ''))
            if t is not None and t.tag == 'Media' and t.findtext('FilePath'): media[t.attrib['ObjectUID']] = t
seq_used = set(media)
for u in item_media: media[u] = byuid[u]
from collections import Counter
path_count = Counter(m.findtext('FilePath') for m in media.values())

def dest_dir(fp):
    if inside(fp, YT):
        rel = fp[len(YT) + 1:].split(os.sep)
        sub = '브금' if any('브금' in p or 'BGM' in p for p in rel[:-1]) else '효과음' if any('효과음' in p for p in rel[:-1]) else rel[0]
        return os.path.join(LIB, sub)
    m = re.search(r'\\_라이브러리\\([^\\]+)\\', fp)
    if m: return os.path.join(LIB, m.group(1))
    return os.path.join(OWN, KIND.get(os.path.splitext(fp)[1][1:].lower(), '기타'))

taken = {}  # folder -> set of names planned/existing
def names_in(d):
    if d not in taken: taken[d] = set(os.listdir(d)) if os.path.isdir(d) else set()
    return taken[d]

def numbered(d, kind, ext):
    k = 1
    while True:
        stem = f'{TITLE} {kind}' + ('' if k == 1 else f' {k}')
        if not any(re.fullmatch(re.escape(stem) + r'\.[^.]+', f) for f in names_in(d)): return f'{stem}.{ext}'
        k += 1

def target_name(d, b):
    m = re.fullmatch(r'녹음 \((\d+)\)(?: \(\d+\))?(_내보내기)?\.(\w+)', b)
    if not m: return b
    n, exported, ext = m.group(1), m.group(2), m.group(3).lower()
    if ext == 'srt': return numbered(d, '자막', ext)
    if exported: return numbered(d, '내레이션', ext)
    return f'{TITLE} 원본 (녹음 {n}).{ext}'

def place(fp, d, name):
    stem, ext = os.path.splitext(name)
    k = 1
    while True:
        cand = name if k == 1 else f'{stem} ({k}){ext}'
        dst = os.path.join(d, cand)
        if cand not in names_in(d): return dst, 'copy'
        if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(fp): return dst, 'reuse'
        k += 1

def order(kv):  # '녹음 (207).srt' before '녹음 (207) (1).srt'
    fp = kv[1].findtext('FilePath'); return (os.path.dirname(fp), re.sub(r' \((\d+)\)(?=\.\w+$)', r'~\1', fp))

plan, missing, skipped, planned = [], [], [], {}
for uid, me in sorted(media.items(), key=order):
    fp = me.findtext('FilePath')
    if not re.match(r'^[A-Za-z]:\\', fp): continue
    its = item_media.get(uid, [])
    if keep_uid and its and all(kept(i.attrib['ObjectUID']) for i in its): continue
    if keep_uid and any(kept(i.attrib['ObjectUID']) for i in its): skipped.append(fp); continue
    if inside(fp, SRCROOT): continue
    if MAPIN is not None and fp in MAPIN:
        if path_count[fp] > 1 and uid not in seq_used: continue  # unused duplicate import: leave it
        plan.append((me, fp, MAPIN[fp], 'map')); continue
    if NOCOPY: continue
    if not os.path.exists(fp): missing.append(fp); continue
    if fp in planned: plan.append((me, fp, planned[fp], 'same')); continue  # several Media for one file
    d = dest_dir(fp)
    dst, how = place(fp, d, target_name(d, os.path.basename(fp)))
    plan.append((me, fp, dst, how)); names_in(d).add(os.path.basename(dst)); planned[fp] = dst

# ---- sequence names
raw = [e for e in seq_items if re.fullmatch(r'녹음 \(\d+\)', nm(e) or '')]
seq_plan, used_names = [], set(nm(e) for e in seq_items) - set(nm(e) for e in raw)
def seq_len(e):
    end = 0
    for el in seq_graph(seq_of_item(e)):
        v = el.findtext('ClipTrackItem/TrackItem/End')
        if v: end = max(end, int(v))
    return end
for i, e in enumerate(sorted(raw, key=seq_len, reverse=True)):
    n = re.fullmatch(r'녹음 \((\d+)\)', nm(e)).group(1)
    base = TITLE if i == 0 and TITLE not in used_names else f'{TITLE} (녹음 {n})'
    new, k = base, 1
    while new in used_names: k += 1; new = f'{base} {k}'
    used_names.add(new); seq_plan.append((e, nm(e), new, round(seq_len(e) / TICKS, 1)))

# ---- bins: where each item goes
newpath = {me.attrib['ObjectUID']: dst for me, _, dst, _ in plan}
def bin_path_for(me, at_root):
    fp = newpath.get(me.attrib['ObjectUID'], me.findtext('FilePath'))
    parts = os.path.dirname(fp).split(os.sep)
    if inside(fp, SRCROOT) or me.attrib['ObjectUID'] in newpath:  # own copy, or the mapped copy of a sibling
        srcs = [i for i, p in enumerate(parts) if p.endswith(' 소스')]  # '<제목> 소스'
        return parts[srcs[-1] + 1:] if srcs else None
    if NOCOPY and at_root and re.match(r'^[A-Za-z]:\\', fp): return [parts[-1]]  # loose import -> bin = its folder
    return None
moves = []
for e in pis.values():
    if e.tag != 'ClipProjectItem' or kept(e.attrib['ObjectUID']): continue
    if seq_of_item(e) is not None: moves.append((e, [] if SEQROOT else [f'{NUM} {TITLE}'])); continue
    me = media_of(e)
    if me is None or not me.findtext('FilePath'): continue
    bp = bin_path_for(me, parent.get(e.attrib['ObjectUID']) == RUID)
    if bp: moves.append((e, bp))

outp = os.path.join(PDIR, f'{TITLE}.prproj')
print(f'[{PRJ}] -> {outp}')
print(f'미디어 {len(media)}개, 정리할 파일 {len(plan)}개, 시퀀스 이름 {len(seq_plan)}개, 빈 이동 {len(moves)}개')
for me, fp, dst, how in plan:
    if how != 'same': print(f'  {how:5} {fp}\n        -> {dst}')
print(f'  (같은 파일을 가리키는 추가 Media {sum(h == "same" for *_, h in plan)}개는 같은 복사본으로 연결)')
for fp in missing: print(f'  없음  {fp}  (디스크에 없어 건너뜀)')
for fp in skipped: print(f'  보류  {fp}  (--keepbin 항목과 미디어를 공유해 건너뜀)')
for e, o, n, s in seq_plan: print(f'  시퀀스 {o!r} ({s}s) -> {n!r}')
from collections import Counter
for k, v in sorted(Counter(' > '.join(b) for _, b in moves).items()): print(f'  빈 {k}: {v}개')
if KEEPNEW: print(f'  빈 이름 {KEEPBIN!r} -> {KEEPNEW!r} (항목·링크 그대로)')
if RFLAGS.get('map-out'):
    json.dump({fp: dst for _, fp, dst, how in plan}, open(RFLAGS['map-out'], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if RDRY: print('(dry run)'); sys.exit(0)
if os.path.exists(outp) and os.path.normcase(outp) != os.path.normcase(os.path.abspath(PRJ)):
    sys.exit(f'이미 있음: {outp}')

BAK = r'F:\숏츠 편집\_백업'
stem = f'{TITLE} {os.path.splitext(os.path.basename(PRJ))[0]} before-longrelink'
bak, k = os.path.join(BAK, stem + '.prproj'), 1
while os.path.exists(bak): k += 1; bak = os.path.join(BAK, f'{stem}-{k}.prproj')
shutil.copy2(PRJ, bak); print(f'백업 {bak}')

def setf(el, tag, val):
    x = el.find(tag) if el is not None else None
    if x is not None: x.text = val
for me, fp, dst, how in plan:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if how == 'copy': shutil.copy2(fp, dst)
    if not os.path.exists(dst): sys.exit(f'복사본 없음: {dst}')
    old_b, new_b = os.path.basename(fp), os.path.basename(dst)
    setf(me, 'FilePath', dst); setf(me, 'ActualMediaFilePath', dst); setf(me, 'Title', new_b)
    rel = os.path.relpath(dst, PDIR)
    setf(me, 'RelativePath', rel if rel.startswith('..') else '.' + BS + rel)
    for pi in item_media.get(me.attrib['ObjectUID'], []):
        n = pi.find('ProjectItem/Name')
        if n is not None and n.text in (old_b, os.path.splitext(old_b)[0]):
            n.text = new_b; setf(ref(pi.find('MasterClip')), 'Name', new_b)
for e, o, n, s in seq_plan:
    e.find('ProjectItem/Name').text = n
    setf(seq_of_item(e), 'Name', n); setf(ref(e.find('MasterClip')), 'Name', n)

template_bin = next(e for e in pis.values() if e.tag == 'BinProjectItem')
def detach(uid):
    p = parent.pop(uid, None)
    if p is None: return
    lst = pis[p].find('ProjectItemContainer/Items')
    for it in lst.findall('Item'):
        if it.attrib['ObjectURef'] == uid: lst.remove(it)
    for i, it in enumerate(lst.findall('Item')): it.set('Index', str(i))
def attach(p, uid):
    lst = pis[p].find('ProjectItemContainer/Items')
    ET.SubElement(lst, 'Item', {'Index': str(len(lst.findall('Item'))), 'ObjectURef': uid}); parent[uid] = p
def get_bin(path):
    cur = RUID
    for name in path:
        nxt = next((c for c in children(cur) if c.tag == 'BinProjectItem' and nm(c) == name and c.attrib['ObjectUID'] not in keep_uids), None)
        if nxt is None:
            nxt = copy.deepcopy(template_bin); nxt.set('ObjectUID', str(uuid.uuid4()))
            nxt.find('ProjectItem/Name').text = name
            props = nxt.find('ProjectItem/Node/Properties')
            for x in list(props):
                if x.tag in ('AutoCloned', 'Column.PropertyText.Label'): props.remove(x)
            items = nxt.find('ProjectItemContainer/Items')
            for x in list(items): items.remove(x)
            root.append(nxt); byuid[nxt.attrib['ObjectUID']] = nxt; pis[nxt.attrib['ObjectUID']] = nxt
            attach(cur, nxt.attrib['ObjectUID'])
        cur = nxt.attrib['ObjectUID']
    return cur
for e, bp in sorted(moves, key=lambda m: (m[1], nm(m[0]))):
    b = get_bin(bp); u = e.attrib['ObjectUID']
    if parent.get(u) != b: detach(u); attach(b, u)
changed = True
while changed:  # drop bins that are now empty (never the root or the kept bin)
    changed = False
    for u, e in list(pis.items()):
        if e.tag == 'BinProjectItem' and not kept(u) and not e.findall('ProjectItemContainer/Items/Item'):
            detach(u); root.remove(e); del pis[u]; del byuid[u]; changed = True; print(f'  빈 삭제 {nm(e)}')
if KEEPNEW: pis[keep_uid].find('ProjectItem/Name').text = KEEPNEW
# root order: own bin, _라이브러리, kept bin, then anything else as it was
lst = rootpi.find('ProjectItemContainer/Items'); its = lst.findall('Item')
rank = {f'{NUM} {TITLE}': 0, '_라이브러리': 1}
def rk(it):
    t = byuid.get(it.attrib['ObjectURef'])
    return rank.get(nm(t) if t is not None and t.find('ProjectItem/Name') is not None else None, 2)
its = [x for _, x in sorted(enumerate(its), key=lambda p: (rk(p[1]), p[0]))]
for x in list(lst): lst.remove(x)
for i, x in enumerate(its): x.set('Index', str(i)); lst.append(x)

data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(outp, 'wb') as f: f.write(data)
print(f'저장 {outp}')
if os.path.normcase(outp) != os.path.normcase(os.path.abspath(PRJ)):
    os.remove(PRJ)
    prin = os.path.splitext(PRJ)[0] + '.prin'
    if os.path.exists(prin) and not os.path.exists(os.path.splitext(outp)[0] + '.prin'):
        os.rename(prin, os.path.splitext(outp)[0] + '.prin')
    print(f'원래 파일 {os.path.basename(PRJ)} 은 백업으로 대체(삭제), .prin 이름도 맞춤')
