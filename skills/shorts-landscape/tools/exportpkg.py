"""usage: exportpkg.py <project.prproj> <out folder> [--dry]

Make a self-contained copy of a Premiere project to hand to another editor:
<out>\\<project name>.prproj and <out>\\<project name> 소스\\<bin path>\\<file>. Every Media file the project holds is
copied (originals untouched) to the folder that mirrors its bin, and the copy's Media FilePath/ActualMediaFilePath/
RelativePath/Title point at it (RelativePath is relative, so the folder can be moved as a whole).
Media used only inside sequences (no bin item) go to '<소스>\\_기타'. Offline files are listed and left as they are.
"""
import sys, os, shutil, unicodedata
here = os.path.dirname(os.path.abspath(__file__))
PRJ, OUTDIR = sys.argv[1], sys.argv[2]; DRY_ = '--dry' in sys.argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
DRY = DRY_
N = lambda s: unicodedata.normalize('NFC', s or '')
BAD = '<>:"/\\|?*'
clean = lambda s: ''.join('_' if ch in BAD else ch for ch in N(s)).strip().rstrip('.') or '_'

STEM = os.path.splitext(os.path.basename(PRJ))[0]
OUTP = os.path.join(OUTDIR, STEM + '.prproj')
SRC = os.path.join(OUTDIR, STEM + ' 소스')
RUID = next(u for u, e in pis.items() if e.tag == 'RootProjectItem')
par = {}
for u, e in pis.items():
    for it in e.findall('ProjectItemContainer/Items/Item'): par[it.attrib['ObjectURef']] = u
def binpath(uid):
    out, p = [], par.get(uid)
    while p and p != RUID: out.append(clean(nm(pis[p]))); p = par.get(p)
    return out[::-1]

dest = {}  # media uid -> new path
taken = {}  # normcase new path -> source path
def place(me, folder):
    u = me.attrib['ObjectUID']
    if u in dest: return
    fp = me.findtext('FilePath')
    base, ext = os.path.splitext(os.path.basename(fp)); k = 1
    while True:
        cand = os.path.join(folder, f'{base}{ext}' if k == 1 else f'{base} ({k}){ext}')
        prev = taken.get(os.path.normcase(cand))
        if prev is None or os.path.normcase(prev) == os.path.normcase(fp): break
        k += 1
    taken[os.path.normcase(cand)] = fp; dest[u] = cand
for e in pis.values():
    if e.tag != 'ClipProjectItem' or seq_of_item(e) is not None: continue
    me = media_of(e)
    if me is not None and me.findtext('FilePath'): place(me, os.path.join(SRC, *binpath(e.attrib['ObjectUID'])))
for me in [x for x in root if x.tag == 'Media' and x.findtext('FilePath')]:
    if os.path.splitext(me.findtext('FilePath'))[1]: place(me, os.path.join(SRC, '_기타'))

offline, total, n = [], 0, 0
for me in [x for x in root if x.tag == 'Media' and x.attrib.get('ObjectUID') in dest]:
    fp = me.findtext('FilePath'); newp = dest[me.attrib['ObjectUID']]
    if not os.path.exists(fp): offline.append(fp); continue
    total += os.path.getsize(fp); n += 1
    if not DRY:
        os.makedirs(os.path.dirname(newp), exist_ok=True)
        if not (os.path.exists(newp) and os.path.getsize(newp) == os.path.getsize(fp)): shutil.copy2(fp, newp)
    for tag in ('FilePath', 'ActualMediaFilePath'):
        if me.find(tag) is not None: me.find(tag).text = newp
    for rp in me.findall('RelativePath'): rp.text = '.' + chr(92) + os.path.relpath(newp, OUTDIR)
    if me.find('Title') is not None: me.find('Title').text = os.path.basename(newp)
    for tag in ('MediaFileHistory0', 'MediaFileHistory1', 'MediaFileHistory2', 'CCFileModTime', 'OfflineReason'):
        for x in me.findall(tag): me.remove(x)
    for x in list(me.iter()):
        for tag in ('ConformedAudioPath', 'PeakFilePath'):
            for y in x.findall(tag): x.remove(y)
folders = sorted({os.path.relpath(os.path.dirname(p), SRC) for p in dest.values()})
print(f'파일 {n}개, {total/2**20:.0f} MB, 폴더 {len(folders)}개')
for f in folders: print('  ', f)
if offline: print('오프라인(복사 안 함):'); [print('  ', p) for p in offline]
if DRY: print('(dry run)'); sys.exit(0)
data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(OUTP, 'wb') as f: f.write(data)
print('저장', OUTP)
