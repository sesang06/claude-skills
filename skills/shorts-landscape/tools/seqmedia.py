"""usage: seqmedia.py <prproj> <out.json> <sequence name>... | *  -- media files (basename) and nested sequences used by
each named sequence, following nested sequences."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
PRJ, OUTJ, NAMES = sys.argv[1], sys.argv[2], sys.argv[3:]
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')

def used(seq, seen):
    media, nested = set(), set()
    for el in seq_graph(seq):
        for s in el.iter():
            u = s.attrib.get('ObjectURef')
            t = byuid.get(u) if u else None
            if t is None: continue
            if t.tag == 'Media' and t.findtext('FilePath'):
                media.add(t.findtext('FilePath').replace(BS, '/').split('/')[-1])
            if t.tag == 'Sequence' and t is not seq and id(t) not in seen:
                seen.add(id(t)); nested.add(t.findtext('Name') or '?')
                m2, n2 = used(t, seen); media |= m2; nested |= n2
    return media, nested

res = {}
for e in pis.values():
    if e.tag == 'ClipProjectItem' and (nm(e) in NAMES or NAMES == ['*']) and seq_of_item(e) is not None:
        m, n = used(seq_of_item(e), set())
        res[nm(e)] = {'media': sorted(m), 'nested': sorted(n)}
json.dump(res, open(OUTJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
