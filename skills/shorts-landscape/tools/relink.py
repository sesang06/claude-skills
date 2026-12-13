"""usage: relink.py <in.prproj> <out.prproj> <번호 또는 제목> [--dry] [--rename=<원래파일명>=<새파일명>]...

After a manual Premiere edit: every media file used by '<제목>' and '<제목> (가로)' (and every clip in the
short's own bin '<번호> <제목>') that lives outside the short's source folder (베지에 곡선 소스\\<번호> <제목>\\,
_공용, _라이브러리) is COPIED into the source folder under the naming rules below, and the project's Media
entries (FilePath, ActualMediaFilePath, RelativePath, Title) plus the matching bin item names are re-pointed
to the copy. Originals are never moved or deleted.

Naming rules (basename only) — same as the existing source folders:
  녹음 (N).m4a|mp3|wav   -> <제목> 원본 (녹음 N).ext   (원본이 여러 개여도 녹음 번호로 구분)
  녹음 (N)_내보내기.mp3   -> <제목> 내레이션.mp3         (이미 있으면 '내레이션 2', '내레이션 3' ...)
  녹음 (N)_보정[k].wav    -> <제목> 내레이션.wav  (dubbing-fix 결과; .srt는 '자막')
  녹음 (N).srt           -> <제목> 자막.srt             (이미 있으면 '자막 2', '자막 3' ...)
  anything else          -> same file name
  --rename overrides a single file's new name.
Files already inside the source folder that still carry a raw recorder name ('녹음 (N)...') or the old
'<제목> 추가 원본 (녹음 N)' form are renamed in place and re-pointed the same way.
If a different file already has the target name, ' (2)', ' (3)'... is appended. An identical file (same size)
already in the folder is reused without copying.
When not --dry, the input project is first copied to _백업\\<이름> before-relink-<번호>[-k].prproj.
"""
import sys, os, re, json, shutil, gzip
here = os.path.dirname(os.path.abspath(__file__))
ARGV0 = sys.argv[1:]
RFLAGS = [a for a in ARGV0 if a.startswith('--')]
PRJ, OUTP, KEY = [a for a in ARGV0 if not a.startswith('--')]
RDRY = '--dry' in RFLAGS
RENAMES = dict(f[len('--rename='):].split('=', 1) for f in RFLAGS if f.startswith('--rename='))

src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)  # NOTE: defines its own FLAGS/DRY — relink uses RFLAGS/RDRY
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

BASE = r'F:\숏츠 편집'
SRCROOT = os.path.join(BASE, '베지에 곡선 소스')
entries = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
match = [e for e in entries if e.split(' ', 1)[0] == KEY or e == KEY or e.split(' ', 1)[1] == KEY]
if len(match) != 1: sys.exit(f'export_list.json에서 "{KEY}"를 하나로 찾지 못함: {match}')
ENTRY = match[0]
TITLE = ENTRY.split(' ', 1)[1]
FOLDER = os.path.join(SRCROOT, ENTRY)
if not os.path.isdir(FOLDER): sys.exit(f'소스 폴더 없음: {FOLDER}')
ALLOWED = [FOLDER, os.path.join(SRCROOT, '_공용'), os.path.join(SRCROOT, '_라이브러리')]

def inside(p, d): return os.path.normcase(p).startswith(os.path.normcase(d) + os.sep)

def used_media(seq, seen, out):
    for el in seq_graph(seq):
        for s in el.iter():
            u = s.attrib.get('ObjectURef')
            t = byuid.get(u) if u else None
            if t is None: continue
            if t.tag == 'Media' and t.findtext('FilePath'): out[t.attrib['ObjectUID']] = t
            if t.tag == 'Sequence' and t is not seq and id(t) not in seen:
                seen.add(id(t)); used_media(t, seen, out)

seqs = [e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) in (TITLE, TITLE + SUFFIX)
        and seq_of_item(e) is not None]
if not seqs: sys.exit(f'시퀀스 없음: {TITLE} / {TITLE}{SUFFIX}')
media = {}
for e in seqs: used_media(seq_of_item(e), set(), media)

def bin_media(uid):
    for it in pis[uid].findall('ProjectItemContainer/Items/Item'):
        c = pis.get(it.attrib['ObjectURef'])
        if c is None: continue
        if c.tag == 'BinProjectItem': bin_media(c.attrib['ObjectUID'])
        elif c.find('MasterClip') is not None and seq_of_item(c) is None:
            me = media_of(c)
            if me is not None: media[me.attrib['ObjectUID']] = me
for u, e in list(pis.items()):
    if e.tag == 'BinProjectItem' and nm(e) in (ENTRY, TITLE): bin_media(u)

existing = os.listdir(FOLDER)
def has(pattern): return any(re.fullmatch(pattern, f) for f in existing)

def numbered(kind, ext):
    k = 1
    while True:
        stem = f'{TITLE} {kind}' + ('' if k == 1 else f' {k}')
        if not has(re.escape(stem) + r'\.[^.]+'): return f'{stem}.{ext}'
        k += 1

def target_name(path):
    b = os.path.basename(path)
    if b in RENAMES: return RENAMES[b]
    m = re.fullmatch(re.escape(TITLE) + r' 추가 원본 \(녹음 (\d+)\)\.(\w+)', b)
    if m: return f'{TITLE} 원본 (녹음 {m.group(1)}).{m.group(2)}'
    m = re.fullmatch(r'녹음 \((\d+)\)(?: \(\d+\))?(_내보내기|_보정\d*)?\.(\w+)', b)
    if m:
        n, exported, ext = m.group(1), m.group(2), m.group(3).lower()
        if ext == 'srt': return numbered('자막', ext)
        if exported: return numbered('내레이션', ext)
        return f'{TITLE} 원본 (녹음 {n}).{ext}'
    return b

def place(path, name):
    stem, ext = os.path.splitext(name)
    k = 1
    while True:
        cand = name if k == 1 else f'{stem} ({k}){ext}'
        dst = os.path.join(FOLDER, cand)
        if not os.path.exists(dst): return dst, 'copy'
        if os.path.getsize(dst) == os.path.getsize(path): return dst, 'reuse'
        k += 1

items_by_media = {}
for e in pis.values():
    if e.tag == 'ClipProjectItem' and e.find('MasterClip') is not None and seq_of_item(e) is None:
        me = media_of(e)
        if me is not None: items_by_media.setdefault(me.attrib['ObjectUID'], []).append(e)

prjdir = os.path.dirname(os.path.abspath(OUTP))
plan, missing, planned = [], [], {}
for uid, me in sorted(media.items(), key=lambda kv: kv[1].findtext('FilePath')):
    fp = me.findtext('FilePath')
    if not re.match(r'^[A-Za-z]:\\', fp): continue
    if os.path.normcase(os.path.dirname(fp)) == os.path.normcase(FOLDER):
        new = target_name(fp)
        if new == os.path.basename(fp): continue
        if not os.path.exists(fp): missing.append(fp); continue
        dst = os.path.join(FOLDER, new)
        if os.path.exists(dst): sys.exit(f'이름을 바꿀 자리에 다른 파일이 있음: {dst}')
        plan.append((me, fp, dst, 'rename')); existing.append(new); continue
    if any(inside(fp, d) for d in ALLOWED): continue
    if not os.path.exists(fp): missing.append(fp); continue
    if fp in planned: plan.append((me, fp, planned[fp], 'same')); continue  # several Media for one file
    dst, how = place(fp, target_name(fp))
    plan.append((me, fp, dst, how)); existing.append(os.path.basename(dst)); planned[fp] = dst

print(f'[{ENTRY}] 시퀀스 {len(seqs)}개, 미디어 {len(media)}개, 정리할 파일 {len(plan) + len(missing)}개')
for me, fp, dst, how in plan:
    print(f'  {how:6} {fp}\n      -> {dst}')
for fp in missing: print(f'  없음   {fp}  (디스크에 없어 건너뜀)')
if RDRY or not plan:
    print('(dry run)' if RDRY else '바꿀 것 없음'); sys.exit(0)

stem = f'{os.path.splitext(os.path.basename(PRJ))[0]} before-relink-{ENTRY.split(" ", 1)[0]}'
bak, k = os.path.join(BASE, '_백업', stem + '.prproj'), 1
while os.path.exists(bak):
    k += 1; bak = os.path.join(BASE, '_백업', f'{stem}-{k}.prproj')
shutil.copy2(PRJ, bak)
print(f'백업 {bak}')

def setf(el, tag, val):
    x = el.find(tag)
    if x is not None: x.text = val

for me, fp, dst, how in plan:
    if how == 'copy': shutil.copy2(fp, dst)
    if how == 'rename': os.rename(fp, dst)
    old_b, new_b = os.path.basename(fp), os.path.basename(dst)
    setf(me, 'FilePath', dst); setf(me, 'ActualMediaFilePath', dst); setf(me, 'Title', new_b)
    rel = os.path.relpath(dst, prjdir)
    setf(me, 'RelativePath', rel if rel.startswith('..') else '.' + BS + rel)
    for pi in items_by_media.get(me.attrib['ObjectUID'], []):
        n = pi.find('ProjectItem/Name')
        if n is not None and n.text == old_b: n.text = new_b

data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
with gzip.open(OUTP, 'wb') as f: f.write(data)
print(f'저장 {OUTP} ({len(plan)}개 다시 연결)')
