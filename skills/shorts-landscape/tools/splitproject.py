"""Split the shorts project into smaller Premiere projects (one chunk of numbered shorts each).

usage: python splitproject.py <in.prproj> <out.prproj> <num,num,...|lo-hi> [--keep-extra=_공용,_라이브러리] [--dry]
  - keeps the numbered shorts bins whose number is in the list (or range lo-hi; two bins may share a number,
    both are kept) plus the extra non-numbered bins (default: _공용,_라이브러리)
  - every other top-level bin is removed from the root item, then all objects that are no longer reachable from
    the Project object are dropped (garbage collection), so the file gets much smaller
  - orphaned BinaryHash references (data-bearing element dropped) are re-hydrated from the input project
  - prints integrity numbers; the input file is never modified
"""
import sys, gzip, re, copy
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
flags = [a for a in sys.argv[1:] if a.startswith('--')]
SRC, OUT, SEL = args[0], args[1], args[2]
DRY = '--dry' in flags
extra = next((f.split('=', 1)[1].split(',') for f in flags if f.startswith('--keep-extra=')), ['_공용', '_라이브러리'])
if '-' in SEL and ',' not in SEL:
    lo, hi = SEL.split('-'); keep_nums = set(range(int(lo), int(hi) + 1))
else:
    keep_nums = {int(x) for x in SEL.split(',')}

raw = gzip.open(SRC).read()
root = ET.fromstring(raw)
byid = {e.attrib['ObjectID']: e for e in root if 'ObjectID' in e.attrib}
byuid = {e.attrib['ObjectUID']: e for e in root if 'ObjectUID' in e.attrib}

proj = byid['1']
rootpi = byuid[proj.find('RootProjectItem').attrib['ObjectURef']]
items = rootpi.find('ProjectItemContainer/Items')
kept_bins, dropped_bins = [], []
for it in list(items.findall('Item')):
    b = byuid[it.attrib['ObjectURef']]
    name = b.findtext('ProjectItem/Name') or ''
    m = re.match(r'^(\d{3}) ', name)
    keep = (m and int(m.group(1)) in keep_nums) or name in extra
    (kept_bins if keep else dropped_bins).append(name)
    if not keep: items.remove(it)
for i, it in enumerate(items.findall('Item')): it.set('Index', str(i))
print('kept bins', len(kept_bins), '| dropped bins', len(dropped_bins))
print(' kept:', ', '.join(n[:3] for n in kept_bins))

def reach():
    seen_id, seen_uid = set(), set()
    stack = [proj]
    seen_id.add('1')
    while stack:
        el = stack.pop()
        for sub in el.iter():
            r = sub.attrib.get('ObjectRef'); u = sub.attrib.get('ObjectURef')
            t = None
            if r and r not in seen_id and r in byid:
                seen_id.add(r); t = byid[r]
            elif u and u not in seen_uid and u in byuid:
                seen_uid.add(u); t = byuid[u]
            if t is not None: stack.append(t)
    return seen_id, seen_uid
sid, suid = reach()
before = len(root)
for e in list(root):
    if e is proj: continue
    if 'ObjectID' in e.attrib and e.attrib['ObjectID'] not in sid: root.remove(e)
    elif 'ObjectUID' in e.attrib and e.attrib['ObjectUID'] not in suid: root.remove(e)
print('top-level objects', before, '->', len(root))

# drop stale 'open sequence' tab entries that point to sequences which are no longer in this project
props = proj.find('Node/Properties')
dropped_tabs = 0
if props is not None:
    for c in list(props):
        if c.tag.startswith('MZ.PrefixKey.OpenSequenceGuidList') and (c.text or '').strip() in (set(byuid) - suid):
            props.remove(c); dropped_tabs += 1
print('stale open-sequence entries removed:', dropped_tabs)
data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode'))
# --- text references to removed objects (UUIDs inside plain text)
gone_uids = set(byuid) - suid
txt_hits = 0
for m in re.finditer(r'>([^<>]*[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}[^<>]*)<', data):
    if any(u in m.group(1) for u in gone_uids):
        txt_hits += 1
        if '--show' in flags: print('   TEXT', m.group(1)[:200], '<<', data[max(0,m.start()-120):m.start()][-120:].replace(chr(10),' '))
print('plain-text mentions of removed UIDs:', txt_hits)
# --- hashes
donor = raw.decode('utf-8')
dd = {}
for m in re.finditer(r'BinaryHash="([^"]+)">\s*([A-Za-z0-9+/=]+)\s*<', donor): dd.setdefault(m.group(1), m.group(2))
have = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', data))
orph = set(re.findall(r'BinaryHash="([^"]+)"', data)) - have
fixed = set()
def sub(m):
    h = m.group(3)
    if h in orph and h not in fixed and h in dd:
        fixed.add(h)
        return f'<{m.group(1)}{m.group(2)}BinaryHash="{h}">{dd[h]}</{m.group(1)}>'
    return m.group(0)
data = re.sub(r'<(\w+)([^<>]*?)BinaryHash="([^"]+)"(\s*/>|>\s*</\w+>)', sub, data)
have2 = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', data))
print(f'orphan hashes {len(orph)}, rehydrated {len(fixed)}, still without data {len(set(re.findall(r"BinaryHash=.([^\"]+).", data)) - have2)}')
# --- dangling refs
r2 = ET.fromstring(data.encode('utf-8'))
ids = {e.attrib['ObjectID'] for e in r2 if 'ObjectID' in e.attrib}
uids = {e.attrib['ObjectUID'] for e in r2 if 'ObjectUID' in e.attrib}
dang = 0
for e in r2:
    for x in e.iter():
        r = x.attrib.get('ObjectRef'); u = x.attrib.get('ObjectURef')
        if (r and r not in ids) or (u and u not in uids): dang += 1
print('dangling refs', dang, '| size xml MB', round(len(data) / 1e6, 1))
if not DRY:
    with gzip.open(OUT, 'wb') as f: f.write(data.encode('utf-8'))
    print('WROTE', OUT)
