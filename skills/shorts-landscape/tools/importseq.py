"""Import sequences (with their media items) from another Premiere project into new numbered bins.

usage: python importseq.py <target.prproj> <out.prproj> <source.prproj> <spec.json> [--dry]

spec.json: {"after": "<root bin name to insert after>",
            "bins": [{"name": "<new bin name>", "sequences": {"<source seq name>": "<new name>"},
                      "extra_sequences": ["<source seq name>"], "paths": {"<media file name>": "<new full path>"}}]}
Names are compared after Unicode NFC normalisation (projects from macOS use NFD Hangul).
Every object reachable from the chosen sequence items and the media items they use is cloned into the
target with fresh ObjectIDs/ObjectUIDs; Media paths are rewritten to the given Windows paths; binary data is
inlined. Items are put into the new bin, the bin into the root right after spec["after"].
"""
import sys, os, gzip, re, copy, uuid, json, unicodedata
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DRY = '--dry' in sys.argv
TGT, OUT, SRC, SPEC = args
N = lambda s: unicodedata.normalize('NFC', s or '')
spec = json.load(open(SPEC, encoding='utf-8'))
BS = chr(92)

def load(path):
    raw = gzip.open(path).read().decode('utf-8')
    root = ET.fromstring(raw)
    byid = {e.attrib['ObjectID']: e for e in root if 'ObjectID' in e.attrib}
    byuid = {e.attrib['ObjectUID']: e for e in root if 'ObjectUID' in e.attrib}
    blobs = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
    return root, byid, byuid, blobs

sroot, sbyid, sbyuid, sblobs = load(SRC)
troot, tbyid, tbyuid, tblobs = load(TGT)
def sref(el):
    r = el.attrib.get('ObjectRef'); u = el.attrib.get('ObjectURef')
    return sbyid.get(r) if r else sbyuid.get(u)
def nm(e):
    n = e.find('ProjectItem/Name'); return N(n.text) if n is not None else None
spis = [e for e in sroot if e.tag == 'ClipProjectItem']
def seq_item(name):
    for e in spis:
        if nm(e) != N(name): continue
        mc = sref(e.find('MasterClip'))
        if mc is not None and any(sref(c) is not None and sref(c).find('.//Source') is not None and sref(sref(c).find('.//Source')) is not None
                                  and sref(sref(c).find('.//Source')).tag == 'VideoSequenceSource' for c in mc.findall('Clips/Clip')):
            return e
    return None

STOP = {'RootProjectItem', 'BinProjectItem', 'Project'}
def closure(starts):
    out, stack, seen = [], list(starts), set()
    while stack:
        el = stack.pop()
        if el is None or id(el) in seen or el.tag in STOP: continue
        seen.add(id(el)); out.append(el)
        for s in el.iter():
            if s is el: continue
            t = sbyid.get(s.attrib['ObjectRef']) if 'ObjectRef' in s.attrib else sbyuid.get(s.attrib['ObjectURef']) if 'ObjectURef' in s.attrib else None
            if t is not None: stack.append(t)
    return out

next_id = max(int(k) for k in tbyid) + 1
def new_id():
    global next_id
    next_id += 1
    return str(next_id - 1)

# media items: ClipProjectItems (non-sequence) whose master clip is reached from the sequences
tpis = {e.attrib['ObjectUID']: e for e in troot if e.tag in ('RootProjectItem', 'BinProjectItem', 'ClipProjectItem')}
rootpi = next(e for e in troot if e.tag == 'RootProjectItem')
after = next(e for e in tpis.values() if e.tag == 'BinProjectItem' and N(nm(e)) == N(spec['after']) and
             any(it.attrib['ObjectURef'] == e.attrib['ObjectUID'] for it in rootpi.findall('ProjectItemContainer/Items/Item')))
new_objects, new_bins = [], []
for b in spec['bins']:
    seq_pis = []
    for sname, newname in list(b['sequences'].items()) + [(x, None) for x in b.get('extra_sequences', [])]:
        pi = seq_item(sname)
        assert pi is not None, ('sequence not found', sname)
        seq_pis.append((pi, newname))
    cl = closure([p for p, _ in seq_pis])
    mcs = {e.attrib['ObjectUID'] for e in cl if e.tag == 'MasterClip'}
    media_pis = [e for e in spis if e not in [p for p, _ in seq_pis] and sref(e.find('MasterClip')) is not None
                 and sref(e.find('MasterClip')).attrib['ObjectUID'] in mcs and not seq_item(nm(e))]
    cl = closure([p for p, _ in seq_pis] + media_pis)
    idmap = {e.attrib['ObjectID']: new_id() for e in cl if 'ObjectID' in e.attrib}
    uidmap = {e.attrib['ObjectUID']: str(uuid.uuid4()) for e in cl if 'ObjectUID' in e.attrib}
    rename = {p.attrib['ObjectUID']: n for p, n in seq_pis if n}
    clones = []
    for el in cl:
        c = copy.deepcopy(el)
        if 'ObjectID' in c.attrib: c.set('ObjectID', idmap[c.attrib['ObjectID']])
        if 'ObjectUID' in c.attrib: c.set('ObjectUID', uidmap[c.attrib['ObjectUID']])
        for s in c.iter():
            if s is not c:
                if s.attrib.get('ObjectRef') in idmap: s.set('ObjectRef', idmap[s.attrib['ObjectRef']])
                if s.attrib.get('ObjectURef') in uidmap: s.set('ObjectURef', uidmap[s.attrib['ObjectURef']])
            h = s.attrib.get('BinaryHash')
            if h and not (s.text or '').strip() and h not in tblobs and h in sblobs: s.text = sblobs[h]; tblobs[h] = sblobs[h]
        if el.tag == 'ClipProjectItem' and el.attrib['ObjectUID'] in rename:
            c.find('ProjectItem/Name').text = rename[el.attrib['ObjectUID']]
        elif c.tag == 'ClipProjectItem' and c.find('ProjectItem/Name') is not None:
            c.find('ProjectItem/Name').text = N(c.find('ProjectItem/Name').text)
        if c.tag in ('Sequence', 'MasterClip') and c.find('Name') is not None:
            orig = next((p for p, n in seq_pis if n and sref(p.find('MasterClip')) is el), None)
            c.find('Name').text = rename.get(orig.attrib['ObjectUID']) if orig is not None else N(c.find('Name').text)
        if c.tag == 'Media' and c.find('FilePath') is not None:
            base = N(c.find('FilePath').text.replace(BS, '/').split('/')[-1])
            newp = b['paths'].get(base)
            if newp:
                for tag in ('FilePath', 'ActualMediaFilePath'):
                    if c.find(tag) is not None: c.find(tag).text = newp
                for rp in c.findall('RelativePath'):
                    rp.text = '.' + BS + os.path.relpath(newp, os.path.dirname(os.path.abspath(OUT if OUT != 'NUL' else TGT)))
                if c.find('Title') is not None: c.find('Title').text = os.path.basename(newp)
                for tag in ('MediaFileHistory0', 'MediaFileHistory1', 'MediaFileHistory2', 'ModificationState',
                            'ContentAndMetadataState', 'CCFileModTime', 'OfflineReason'):
                    for x in c.findall(tag): c.remove(x)
            elif os.path.splitext(base)[1]:
                print('   !! no new path for media', base)
        for x in list(c.iter()):
            for tag in ('ConformedAudioPath', 'PeakFilePath'):
                for y in x.findall(tag): x.remove(y)
        clones.append(c)
    # the new bin, cloned from the "after" bin's shape
    nb = copy.deepcopy(after)
    nb.set('ObjectUID', str(uuid.uuid4()))
    nb.find('ProjectItem/Name').text = b['name']
    items = nb.find('ProjectItemContainer/Items')
    for x in list(items): items.remove(x)
    tops = [c for c, el in zip(clones, cl) if el in [p for p, _ in seq_pis] + media_pis]
    for i, c in enumerate(tops): ET.SubElement(items, 'Item', {'Index': str(i), 'ObjectURef': c.attrib['ObjectUID']})
    new_objects += clones; new_bins.append(nb)
    print(f"{b['name']}: sequences {len(seq_pis)}, media items {len(media_pis)}, objects {len(clones)}")

for c in new_objects + new_bins: troot.append(c)
lst = rootpi.find('ProjectItemContainer/Items')
entries = lst.findall('Item')
pos = next(i for i, it in enumerate(entries) if it.attrib['ObjectURef'] == after.attrib['ObjectUID']) + 1
for x in list(lst): lst.remove(x)
entries[pos:pos] = [ET.Element('Item', {'Index': '0', 'ObjectURef': nb.attrib['ObjectUID']}) for nb in new_bins]
for i, x in enumerate(entries): x.set('Index', str(i)); lst.append(x)
if not DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(troot, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(OUT, 'wb') as f: f.write(data)
    print('WROTE', OUT)
