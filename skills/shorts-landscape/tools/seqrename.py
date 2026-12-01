"""Make every sequence's internal <Name> (shown on Premiere timeline tabs) match its project item name.

usage: python seqrename.py <in.prproj> <out.prproj> [--dry]
Imported sequences (importseq.py) kept their source names (e.g. '녹음') inside Sequence/MasterClip objects.
"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
IN_, OUT_ = sys.argv[1], sys.argv[2]
MY_DRY = '--dry' in sys.argv
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', IN_, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
n = 0
for pi in [e for e in pis.values() if e.tag == 'ClipProjectItem']:
    seq = seq_of_item(pi)
    if seq is None: continue
    name = nm(pi)
    for el in (seq, ref(pi.find('MasterClip'))):
        x = el.find('Name') if el is not None else None
        if x is not None and x.text != name:
            print(f'{el.tag}: {x.text!r} -> {name!r}'); x.text = name; n += 1
print('renamed', n)
if not MY_DRY and n:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(OUT_, 'wb') as f: f.write(data)
    print('WROTE', OUT_)
