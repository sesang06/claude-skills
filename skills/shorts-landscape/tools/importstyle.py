"""usage: importstyle.py <target.prproj> <out.prproj> <bin name> <source.prproj>=<style>[,<style>...] ... [--dry]

Copy style items (Premiere 'Style' project items: caption track styles, text styles) from other projects into
<bin name> (created at the root if missing) of the target. Every object reachable from the style item is cloned
with fresh ObjectIDs/ObjectUIDs and binary data is inlined (BinaryHash data is stored once per hash, so a hash the
target does not hold gets its data written on the clone). A style whose name already exists in the target is
skipped when its data is the same, otherwise imported as '<name> (가져옴)'.
When not --dry and out == target, the target is first copied to F:\\숏츠 편집\\_백업\\<이름> before-importstyle[-k].prproj.
"""
import sys, os, gzip, re, copy, uuid, shutil, unicodedata
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DRY = '--dry' in sys.argv
TGT, OUT, BIN = args[:3]
SPECS = [a.rsplit('=', 1) for a in args[3:]]
N = lambda s: unicodedata.normalize('NFC', s or '')

def load(path):
    raw = gzip.open(path).read().decode('utf-8')
    root = ET.fromstring(raw)
    byid = {e.attrib['ObjectID']: e for e in root if 'ObjectID' in e.attrib}
    byuid = {e.attrib['ObjectUID']: e for e in root if 'ObjectUID' in e.attrib}
    blobs = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
    return root, byid, byuid, blobs
def nm(e):
    n = e.find('ProjectItem/Name'); return N(n.text) if n is not None else None

troot, tbyid, tbyuid, tblobs = load(TGT)
STOP = {'RootProjectItem', 'BinProjectItem', 'Project', 'ClipProjectItem', 'Sequence'}
def closure(start, byid, byuid):
    out, stack, seen = [], [start], set()
    while stack:
        el = stack.pop()
        if el is None or id(el) in seen or (el.tag in STOP and el is not start): continue
        seen.add(id(el)); out.append(el)
        for s in el.iter():
            if s is el: continue
            t = byid.get(s.attrib['ObjectRef']) if 'ObjectRef' in s.attrib else byuid.get(s.attrib['ObjectURef']) if 'ObjectURef' in s.attrib else None
            if t is not None: stack.append(t)
    return out
def signature(start, byid, byuid, blobs):  # binary payloads of the style, order-independent
    hs = []
    for el in closure(start, byid, byuid):
        for s in el.iter():
            h = s.attrib.get('BinaryHash')
            if h: hs.append(blobs.get(h, h))
    return sorted(hs)

next_id = max(int(k) for k in tbyid) + 1
def new_id():
    global next_id
    next_id += 1
    return str(next_id - 1)

tstyles = {nm(e): e for e in troot if e.tag == 'StyleProjectItem'}
plan = []
for src, names in SPECS:
    sroot, sbyid, sbyuid, sblobs = load(src)
    sst = {nm(e): e for e in sroot if e.tag == 'StyleProjectItem'}
    for name in names.split(','):
        name = N(name)
        if name not in sst: sys.exit(f'{os.path.basename(src)}에 스타일 없음: {name}')
        e = sst[name]
        cl = closure(e, sbyid, sbyuid)
        bad = [x.tag for x in cl[1:] if x.tag in STOP]
        if bad: sys.exit(f'{name}: 스타일이 다른 항목을 참조함 {bad}')
        new = name
        if name in tstyles:
            same = signature(e, sbyid, sbyuid, sblobs) == signature(tstyles[name], tbyid, tbyuid, tblobs)
            if same: print(f'  건너뜀 {name!r} — 대상에 같은 스타일이 이미 있음'); continue
            new = f'{name} (가져옴)'
        plan.append((src, name, new, cl, sbyid, sbyuid, sblobs))
        print(f'  가져옴 {name!r} -> {new!r}  ({os.path.basename(src)}, 객체 {len(cl)}개)')
if DRY or not plan:
    print('(dry run)' if DRY else '가져올 것 없음'); sys.exit(0)

if os.path.normcase(os.path.abspath(OUT)) == os.path.normcase(os.path.abspath(TGT)):
    BAK = r'F:\숏츠 편집\_백업'
    stem = f'{os.path.splitext(os.path.basename(TGT))[0]} before-importstyle'
    bak, k = os.path.join(BAK, stem + '.prproj'), 1
    while os.path.exists(bak): k += 1; bak = os.path.join(BAK, f'{stem}-{k}.prproj')
    shutil.copy2(TGT, bak); print(f'백업 {bak}')

rootpi = next(e for e in troot if e.tag == 'RootProjectItem')
binpi = next((tbyuid[i.attrib['ObjectURef']] for i in rootpi.findall('ProjectItemContainer/Items/Item')
              if i.attrib['ObjectURef'] in tbyuid and tbyuid[i.attrib['ObjectURef']].tag == 'BinProjectItem'
              and nm(tbyuid[i.attrib['ObjectURef']]) == N(BIN)), None)
if binpi is None:
    shape = next(e for e in troot if e.tag == 'BinProjectItem')
    binpi = copy.deepcopy(shape); binpi.set('ObjectUID', str(uuid.uuid4()))
    binpi.find('ProjectItem/Name').text = BIN
    props = binpi.find('ProjectItem/Node/Properties')
    for x in list(props):
        if x.tag in ('AutoCloned', 'Column.PropertyText.Label'): props.remove(x)
    items = binpi.find('ProjectItemContainer/Items')
    for x in list(items): items.remove(x)
    troot.append(binpi)
    lst = rootpi.find('ProjectItemContainer/Items')
    ET.SubElement(lst, 'Item', {'Index': str(len(lst.findall('Item'))), 'ObjectURef': binpi.attrib['ObjectUID']})
    print(f'  빈 만듦 {BIN}')
blist = binpi.find('ProjectItemContainer/Items')

for src, name, new, cl, sbyid, sbyuid, sblobs in plan:
    idmap = {e.attrib['ObjectID']: new_id() for e in cl if 'ObjectID' in e.attrib}
    uidmap = {e.attrib['ObjectUID']: str(uuid.uuid4()) for e in cl if 'ObjectUID' in e.attrib}
    for el in cl:
        c = copy.deepcopy(el)
        if 'ObjectID' in c.attrib: c.set('ObjectID', idmap[c.attrib['ObjectID']])
        if 'ObjectUID' in c.attrib: c.set('ObjectUID', uidmap[c.attrib['ObjectUID']])
        for s in c.iter():
            if s is not c:
                if s.attrib.get('ObjectRef') in idmap: s.set('ObjectRef', idmap[s.attrib['ObjectRef']])
                if s.attrib.get('ObjectURef') in uidmap: s.set('ObjectURef', uidmap[s.attrib['ObjectURef']])
            h = s.attrib.get('BinaryHash')
            if h and not (s.text or '').strip() and h not in tblobs:
                if h not in sblobs: sys.exit(f'{name}: 원본에 데이터 없는 해시 {h}')
                s.text = sblobs[h]; tblobs[h] = sblobs[h]
        if el is cl[0]:
            c.find('ProjectItem/Name').text = new
            ET.SubElement(blist, 'Item', {'Index': str(len(blist.findall('Item'))), 'ObjectURef': c.attrib['ObjectUID']})
        troot.append(c)

data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(troot, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(OUT, 'wb') as f: f.write(data)
print(f'저장 {OUT} ({len(plan)}개)')
