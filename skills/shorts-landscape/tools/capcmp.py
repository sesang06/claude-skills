"""usage: capcmp.py <prproj> <seqA> <seqB> [n]
Compare the caption items of two sequences: the blob (FormattedTextData) fields as flatbuffer-ish ints/floats,
plus the DataTrack/Track style references. Shows what differs between the first n captions."""
import sys, os, base64, struct, re
here = os.path.dirname(os.path.abspath(__file__))
PRJ, A, B = sys.argv[1:4]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 1
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
CAP = bytes.fromhex('0c000800000004000a000000')

def blobs(name):
    seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name and seq_of_item(e) is not None))
    out, tracks = [], []
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'DataTrackGroup': continue
        for tr in g.findall('TrackGroup/Tracks/Track'):
            t = ref(tr)
            tracks.append({c.tag: (c.text or '').strip()[:60] for c in t if len(c) == 0 and c.tag not in ('TrackItems',)})
            for it in t.findall('.//TrackItems/TrackItem')[:N]:
                e = ref(it)
                stack, seen = [e], set()
                while stack:
                    el = stack.pop()
                    if el is None or id(el) in seen: continue
                    seen.add(id(el))
                    for sub in el.iter():
                        if sub.tag == 'FormattedTextData' and sub.text:
                            out.append((sub.attrib.get('BinaryHash'), base64.b64decode(sub.text)))
                        if 'ObjectRef' in sub.attrib and sub is not el:
                            stack.append(byid.get(sub.attrib['ObjectRef']))
    return out, tracks

(a, ta), (b, tb) = blobs(A), blobs(B)
print('track props A', ta); print('track props B', tb)
def words(x): return [struct.unpack_from('<I', x, i)[0] for i in range(0, len(x) - 3, 4)]
for k in range(min(len(a), len(b), N)):
    x, y = a[k][1], b[k][1]
    print(f'--- caption {k}: len {len(x)} vs {len(y)}')
    # strip text-dependent part: compare the fixed-offset header region
    i = x.find(CAP); j = y.find(CAP)
    print('   CAP_PAT idx', i, j)
    for off in range(0, min(len(x), len(y), 330), 4):
        if x[off:off + 4] != y[off:off + 4]:
            fx = struct.unpack_from('<f', x, off)[0]; fy = struct.unpack_from('<f', y, off)[0]
            print(f'   @{off:3d} A {x[off:off+4].hex()} B {y[off:off+4].hex()}  float {fx:.4f} / {fy:.4f}')
