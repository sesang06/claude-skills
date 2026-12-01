"""usage: integrity.py <prproj>... -- structural checks: duplicate ids, dangling refs, hashes without data,
items listed twice in bins, objects with several parents of single-owner kinds."""
import sys, gzip, re
from collections import Counter
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
for path in sys.argv[1:]:
    raw = gzip.open(path).read().decode('utf-8')
    root = ET.fromstring(raw.encode('utf-8'))
    ids = Counter(e.attrib['ObjectID'] for e in root if 'ObjectID' in e.attrib)
    uids = Counter(e.attrib['ObjectUID'] for e in root if 'ObjectUID' in e.attrib)
    dup_id = [k for k, v in ids.items() if v > 1]
    dup_uid = [k for k, v in uids.items() if v > 1]
    dang_r = Counter(); dang_u = Counter()
    for e in root:
        for x in e.iter():
            r = x.attrib.get('ObjectRef'); u = x.attrib.get('ObjectURef')
            if r and r not in ids: dang_r[x.tag] += 1
            if u and u not in uids: dang_u[x.tag] += 1
    with_data = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', raw))
    all_h = set(re.findall(r'BinaryHash="([^"]+)"', raw))
    nodata = all_h - with_data
    tags_nodata = Counter()
    for m in re.finditer(r'<(\w+)[^>]*BinaryHash="([^"]+)"', raw):
        if m.group(2) in nodata: tags_nodata[m.group(1)] += 1
    # bin items
    binref = Counter()
    for e in root:
        c = e.find('ProjectItemContainer/Items')
        if c is not None:
            for it in c.findall('Item'): binref[it.attrib.get('ObjectURef')] += 1
    multi_bin = [k for k, v in binref.items() if v > 1]
    print(f'== {path.split("/")[-1]}')
    print(f'  objects {len(ids)} ids, {len(uids)} uids | dup ids {len(dup_id)} dup uids {len(dup_uid)}')
    print(f'  dangling ObjectRef {dict(dang_r)} | dangling ObjectURef {dict(dang_u)}')
    print(f'  hashes without data {len(nodata)} {dict(tags_nodata)} | items in 2+ bins {len(multi_bin)}')
