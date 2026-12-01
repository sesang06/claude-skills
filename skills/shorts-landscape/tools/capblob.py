"""Caption FormattedTextData helpers.
usage: capblob.py <prproj> <sequence> <index> -- hexdump the caption blob (resolving BinaryHash references)."""
import sys, os, base64, gzip, re

def load_blobs(xml_text):
    """BinaryHash -> base64 text, from the first element that carries the data."""
    blobs = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', xml_text):
        blobs.setdefault(m.group(1), m.group(2).strip())
    return blobs

def hexdump(b, width=16):
    for i in range(0, len(b), width):
        chunk = b[i:i + width]
        print(f'{i:04x}  {chunk.hex(" "):48}  {"".join(chr(c) if 32 <= c < 127 else "." for c in chunk)}')

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    PRJ, SEQ, IDX = sys.argv[1], sys.argv[2], int(sys.argv[3])
    src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
    sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
    exec(src)
    sys.stdout.reconfigure(encoding='utf-8')
    blobs = load_blobs(gzip.open(PRJ).read().decode('utf-8'))
    seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None))
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'DataTrackGroup': continue
        tr = g.findall('TrackGroup/Tracks/Track')[0]
        it = ref(ref(tr).findall('.//TrackItems/TrackItem')[IDX])
        blk = ref(it.find('.//Block')) if it.find('.//Block') is not None else None
        for el in [it] + ([blk] if blk is not None else []):
            for sub in el.iter():
                if 'ObjectRef' in sub.attrib and sub is not el: pass
        # find the Block via any ObjectRef
        stack, seen = [it], set()
        while stack:
            el = stack.pop()
            if id(el) in seen: continue
            seen.add(id(el))
            if el.tag == 'Block':
                print(ET.tostring(el, encoding='unicode')[:600])
                f = el.find('.//FormattedTextData')
                if f is not None:
                    data = f.text or blobs.get(f.attrib.get('BinaryHash'))
                    b = base64.b64decode(data)
                    print('len', len(b))
                    hexdump(b)
                    m = re.findall(rb'(?:[\x20-\x7e]|[\xc0-\xef][\x80-\xbf]{1,2})+', b)
                    print([x.decode('utf-8', 'replace') for x in m if len(x) > 3])
            for sub in el.iter():
                if 'ObjectRef' in sub.attrib and sub is not el:
                    t = byid.get(sub.attrib['ObjectRef'])
                    if t is not None: stack.append(t)
