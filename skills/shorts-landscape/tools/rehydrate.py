"""Put binary data back for BinaryHash references that lost their data-bearing element.
usage: python rehydrate.py <broken.prproj> <donor.prproj> <out.prproj>
Premiere stores each blob once (first element with that BinaryHash carries the base64 text, the others are
empty references). If the data-bearing element was replaced, the remaining references are orphaned and the
project no longer opens. For every orphaned hash, the first remaining element gets the data from <donor>."""
import sys, gzip, re
sys.stdout.reconfigure(encoding='utf-8')
BROKEN, DONOR, OUT = sys.argv[1:4]
donor = gzip.open(DONOR).read().decode('utf-8')
data = {}
for m in re.finditer(r'BinaryHash="([^"]+)">\s*([A-Za-z0-9+/=]+)\s*<', donor): data.setdefault(m.group(1), m.group(2))
raw = gzip.open(BROKEN).read().decode('utf-8')
have = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', raw))
orphans = set(re.findall(r'BinaryHash="([^"]+)"', raw)) - have
missing = [h for h in orphans if h not in data]
print('orphaned hashes', len(orphans), 'not in donor', len(missing))
fixed = set()
def sub(m):
    tag, attrs, h, tail = m.group(1), m.group(2), m.group(3), m.group(4)
    if h in orphans and h not in fixed and h in data:
        fixed.add(h)
        return f'<{tag}{attrs}BinaryHash="{h}">{data[h]}</{tag}>'
    return m.group(0)
# empty references are written either as <Tag ... BinaryHash="h"/> or <Tag ... BinaryHash="h"></Tag>
raw2 = re.sub(r'<(\w+)([^<>]*?)BinaryHash="([^"]+)"(\s*/>|>\s*</\w+>)', sub, raw)
print('rehydrated', len(fixed))
import xml.etree.ElementTree as ET
ET.fromstring(raw2.encode('utf-8'))
with gzip.open(OUT, 'wb') as fh: fh.write(raw2.encode('utf-8'))
print('WROTE', OUT)
