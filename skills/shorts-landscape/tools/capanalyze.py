"""usage: capanalyze.py <prproj> <sequence>
Analyse the caption blobs of the reference sequence: locate the text string, group by padded length and show
which 4-byte words change when only the text length changes."""
import sys, os, base64, struct, re, gzip, itertools, collections
here = os.path.dirname(os.path.abspath(__file__))
PRJ, SEQ = sys.argv[1], sys.argv[2]
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(PRJ).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None))
out = []
for tg in seq.findall('TrackGroups/TrackGroup'):
    g = ref(tg.find('Second'))
    if g is None or g.tag != 'DataTrackGroup': continue
    for tr in g.findall('TrackGroup/Tracks/Track'):
        for it in ref(tr).findall('.//TrackItems/TrackItem'):
            stack, seen = [ref(it)], set()
            while stack:
                el = stack.pop()
                if el is None or id(el) in seen: continue
                seen.add(id(el))
                for sub in el.iter():
                    if sub.tag == 'FormattedTextData':
                        d = (sub.text or '').strip() or blobs.get(sub.attrib.get('BinaryHash'))
                        if d: out.append(base64.b64decode(d))
                    if 'ObjectRef' in sub.attrib and sub is not el: stack.append(byid.get(sub.attrib['ObjectRef']))
print('blobs', len(out))
def find_text(b):
    """(pos of length word, text bytes) of the last Korean/ASCII string with length prefix near the end of the head."""
    best = None
    for i in range(0, len(b) - 8, 4):
        n = struct.unpack_from('<I', b, i)[0]
        if 2 <= n <= 200 and i + 4 + n < len(b) and b[i + 4 + n] == 0:
            try: t = b[i + 4:i + 4 + n].decode('utf-8')
            except UnicodeDecodeError: continue
            if re.search('[가-힣A-Za-z0-9]', t) and t not in ('Jalnan', 'AnimationType') and not re.match(r'^[A-Za-z]+$', t):
                best = (i, t)
    return best
info = []
for b in out:
    ft = find_text(b)
    info.append((len(b), ft))
print(collections.Counter(i[0] for i in info))
print([ (l, f[0], len(f[1].encode())) for l, f in info[:8] if f])
# group by total length: compare words outside the text region
bylen = collections.defaultdict(list)
for b, (l, f) in zip(out, info): bylen[l].append((b, f))
for l, lst in sorted(bylen.items()):
    if len(lst) < 2: continue
    (b0, f0), (b1, f1) = lst[0], lst[1]
    diff = [i for i in range(0, l, 4) if b0[i:i + 4] != b1[i:i + 4] and not (f0[0] <= i < f0[0] + 4 + len(f0[1].encode()) + 4)]
    print(f'len {l}: {len(lst)} blobs, text pos {f0[0]}/{f1[0]}, words differing outside text: {[(i, struct.unpack_from("<i", b0, i)[0], struct.unpack_from("<i", b1, i)[0]) for i in diff][:12]}')
# cross-length: first of each length, compare head words
keys = sorted(bylen)
if len(keys) >= 2:
    ba, fa = bylen[keys[0]][0]; bb, fb = bylen[keys[1]][0]
    d = keys[1] - keys[0]
    print('delta', d, 'text pos', fa[0], fb[0])
    for i in range(0, min(fa[0], fb[0]), 4):
        if ba[i:i + 4] != bb[i:i + 4]:
            print('  head @', i, struct.unpack_from('<i', ba, i)[0], '->', struct.unpack_from('<i', bb, i)[0])
    ta = fa[0] + 8 + ((len(fa[1].encode()) + 4) // 4) * 4  # approx tail start
    print('  tail words differing after alignment:')
    for i in range(ta, len(ba) - 3, 4):
        j = i + d
        if j + 4 <= len(bb) and ba[i:i + 4] != bb[j:j + 4]:
            print('   @', i, '->', j, struct.unpack_from('<i', ba, i)[0], '->', struct.unpack_from('<i', bb, j)[0])
