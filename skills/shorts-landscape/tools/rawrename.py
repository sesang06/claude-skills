"""usage: rawrename.py <in.prproj> <out.prproj> [--dry] [--owner=<항목이름>=<번호>]...

Rename every project item that still carries a recorder name ('녹음 (N)', '녹음 (N).m4a', '녹음 (N).srt',
'녹음_내보내기.mp3' ...) after the short it belongs to.

Owner of an item (first that applies):
  1. an ancestor bin named like an export_list.json entry ('<번호> <제목>')
  2. sequence: the short source folder most of its media comes from
  3. media: the owner of the sequences that use it
  4. the recording number N equals a short number ('녹음 (22)' -> 022)
  --owner=<item name>=<번호> overrides (needed when none applies; the tool stops and lists them).

New names:
  sequence               -> <제목> (녹음 N)               (internal Sequence/MasterClip names too)
  media, file already named properly (e.g. '<제목> 내레이션.mp3') -> item name = file name
  media, raw file 녹음 (N)….m4a|mp3|wav -> file COPIED next to it as '<제목> 원본 (녹음 N).ext'
  media, raw file 녹음 (N)….srt        -> file COPIED next to it as '<제목> 자막 (녹음 N).srt'
  (copy is relinked; the original file is left in place for older projects)
Duplicate target names get ' 2', ' 3' ...
When not --dry, the input is first copied to _백업\\<이름> before-rawrename[-k].prproj.
"""
import sys, os, re, json, shutil, gzip
from collections import Counter
here = os.path.dirname(os.path.abspath(__file__))
ARGV0 = sys.argv[1:]
RFLAGS = [a for a in ARGV0 if a.startswith('--')]
PRJ, OUTP = [a for a in ARGV0 if not a.startswith('--')]
RDRY = '--dry' in RFLAGS
OWNERS = dict(f[len('--owner='):].rsplit('=', 1) for f in RFLAGS if f.startswith('--owner='))

src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)  # defines its own FLAGS/DRY — this tool uses RFLAGS/RDRY
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

BASE = r'F:\숏츠 편집'
SRCROOT = os.path.join(BASE, '베지에 곡선 소스')
entries = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
by_num = {e.split(' ', 1)[0]: e for e in entries}
by_name = {e: e for e in entries}
# shorts not in export_list yet (e.g. '139 내적 (제목 미정)') still have a '<번호> <제목>' source folder
for f in os.listdir(SRCROOT):
    if re.match(r'\d{3}(-\d+)? ', f) and os.path.isdir(os.path.join(SRCROOT, f)):
        by_name.setdefault(f, f); by_num.setdefault(f.split(' ', 1)[0], f)

def title_of(entry): return entry.split(' ', 1)[1]

def is_raw(n): return n.startswith('녹음')

def media_in(seq):
    out = []
    for el in seq_graph(seq):
        for s in el.iter():
            t = byuid.get(s.attrib.get('ObjectURef', ''))
            if t is not None and t.tag == 'Media' and t.findtext('FilePath'): out.append(t)
    return out

def bin_owner(uid):
    while uid in parent:
        uid = parent[uid]
        if nm(pis[uid]) in by_name: return nm(pis[uid])
    return None

def folder_owner(paths):
    c = Counter()
    for fp in paths:
        if fp.startswith(SRCROOT + os.sep):
            f = fp[len(SRCROOT) + 1:].split(os.sep)[0]
            if f in by_name: c[f] += 1
    return c.most_common(1)[0][0] if c else None

def num_owner(n):
    m = re.match(r'녹음 \((\d+)\)', n)
    return by_num.get(m.group(1).zfill(3)) if m else None

seq_items = [e for e in pis.values() if e.tag == 'ClipProjectItem' and seq_of_item(e) is not None]
users = {}
for e in seq_items:
    for me in set(media_in(seq_of_item(e))): users.setdefault(me.attrib['ObjectUID'], []).append(e)

def owner(e):
    n = nm(e)
    if n in OWNERS: return by_num.get(OWNERS[n]) or by_name.get(OWNERS[n])
    o = bin_owner(e.attrib['ObjectUID'])
    if o: return o
    seq = seq_of_item(e)
    if seq is not None:
        o = folder_owner([m.findtext('FilePath') for m in media_in(seq)])
        if o: return o
    else:
        for s in users.get(media_of(e).attrib['ObjectUID'], []):
            o = bin_owner(s.attrib['ObjectUID']) or (owner(s) if is_raw(nm(s)) else None)
            if o: return o
    return num_owner(n)

taken = set(nm(e) for e in pis.values() if e.tag == 'ClipProjectItem')
def unique(name, ext=''):
    k = 1
    while True:
        cand = name + ('' if k == 1 else f' {k}') + ext
        if cand not in taken: taken.add(cand); return cand
        k += 1

def free_file(folder, stem, ext):
    k = 1
    while True:
        cand = stem + ('' if k == 1 else f' {k}') + ext
        if not os.path.exists(os.path.join(folder, cand)): return cand
        k += 1

plan, unresolved = [], []
for e in sorted((e for e in pis.values() if e.tag == 'ClipProjectItem' and is_raw(nm(e) or '')), key=nm):
    n = nm(e)
    o = owner(e)
    if not o: unresolved.append(n); continue
    T = title_of(o)
    m = re.match(r'녹음 \((\d+)\)', n)
    N = m.group(1) if m else None
    seq = seq_of_item(e)
    if seq is not None:
        new = unique(f'{T} (녹음 {N})' if N else f'{T} (녹음)')
        plan.append(('seq', e, n, new, o, None, None)); continue
    me = media_of(e)
    fp = me.findtext('FilePath')
    b = os.path.basename(fp)
    if not is_raw(b):
        if n != b: taken.discard(n); plan.append(('item', e, n, b, o, None, None))
        continue
    fm = re.fullmatch(r'녹음 \((\d+)\)(?: \(\d+\))?(?:_내보내기)?\.(\w+)', b)
    if not fm: unresolved.append(f'{n} (파일 이름 규칙 밖: {b})'); continue
    FN, ext = fm.group(1), fm.group(2).lower()
    kind = '자막' if ext == 'srt' else '원본'
    newb = free_file(os.path.dirname(fp), f'{T} {kind} (녹음 {FN})', '.' + ext)
    plan.append(('file', e, n, unique(newb[:-len(ext) - 1], '.' + ext), o, fp, os.path.join(os.path.dirname(fp), newb)))

print(f'[{os.path.basename(PRJ)}] 녹음 항목 {len(plan) + len(unresolved)}개')
for kind, e, n, new, o, fp, dst in plan:
    print(f'  {kind:4} {n!r} -> {new!r}   ({o})' + (f'\n       파일 복사 {fp}\n         -> {dst}' if fp else ''))
for n in unresolved: print(f'  ??   {n!r}  — 어느 숏츠인지 모름, --owner={n}=<번호> 로 지정')
if unresolved and not RDRY: sys.exit('주인을 모르는 항목이 있어 멈춤')
if RDRY or not plan:
    print('(dry run)' if RDRY else '바꿀 것 없음'); sys.exit(0)

stem = f'{os.path.splitext(os.path.basename(PRJ))[0]} before-rawrename'
bak, k = os.path.join(BASE, '_백업', stem + '.prproj'), 1
while os.path.exists(bak):
    k += 1; bak = os.path.join(BASE, '_백업', f'{stem}-{k}.prproj')
shutil.copy2(PRJ, bak)
print(f'백업 {bak}')

def setf(el, tag, val):
    x = el.find(tag) if el is not None else None
    if x is not None: x.text = val

prjdir = os.path.dirname(os.path.abspath(OUTP))
for kind, e, n, new, o, fp, dst in plan:
    e.find('ProjectItem/Name').text = new
    if kind == 'seq':
        setf(seq_of_item(e), 'Name', new); setf(ref(e.find('MasterClip')), 'Name', new)
    if kind == 'file':
        if not os.path.exists(dst): shutil.copy2(fp, dst)
        me = media_of(e)
        setf(me, 'FilePath', dst); setf(me, 'ActualMediaFilePath', dst); setf(me, 'Title', os.path.basename(dst))
        rel = os.path.relpath(dst, prjdir)
        setf(me, 'RelativePath', rel if rel.startswith('..') else '.' + BS + rel)
    if kind in ('file', 'item'): setf(ref(e.find('MasterClip')), 'Name', new)

data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(OUTP, 'wb') as f: f.write(data)
print(f'저장 {OUTP} ({len(plan)}개)')
