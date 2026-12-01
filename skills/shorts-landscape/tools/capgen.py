"""Caption blob generator in the newest (186 reference) caption format.

gen_blob(template, text) -> bytes : template is a reference blob (text length-word at 324); the text string is
replaced and the head words that cross the string are shifted by the size change.
usage (validation): capgen.py <prproj> <reference sequence> -- regenerate each reference blob from its own text
using the first reference blob as template and compare bytes."""
import sys, os, struct, re, gzip, base64

TEXT_POS = 324
SHIFT_WORDS = {0: +1, 208: -1, 212: -1, 260: -1, 268: -1, 320: +1}   # word position -> sign of the size delta

def pad4(n): return (n + 4) // 4 * 4          # string bytes incl. NUL, padded to 4

def read_text(b, pos=TEXT_POS):
    n = struct.unpack_from('<I', b, pos)[0]
    return b[pos + 4:pos + 4 + n].decode('utf-8')

def gen_blob(template, text):
    t = text.encode('utf-8')
    n0 = struct.unpack_from('<I', template, TEXT_POS)[0]
    p0 = pad4(n0 - 1) if False else (n0 + 4) // 4 * 4 - 0   # padded size of the old string incl. NUL
    p0 = ((n0 + 1) + 3) // 4 * 4
    p1 = ((len(t) + 1) + 3) // 4 * 4
    d = p1 - p0
    out = bytearray(template[:TEXT_POS])
    out += struct.pack('<I', len(t)) + t + b'\0' * (p1 - len(t))
    out += template[TEXT_POS + 4 + p0:]
    for pos, sg in SHIFT_WORDS.items():
        v = struct.unpack_from('<i', out, pos)[0]
        struct.pack_into('<i', out, pos, v + sg * d)
    return bytes(out)

def collect(prj, seq_name):
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
    saved = sys.argv
    sys.argv = [saved[0], 'x', prj, 'NUL']
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    exec(src, g)
    sys.argv = saved
    raw = gzip.open(prj).read().decode('utf-8')
    blobs = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
    ref, byid, nm, seq_of_item, pis = g['ref'], g['byid'], g['nm'], g['seq_of_item'], g['pis']
    seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == seq_name and seq_of_item(e) is not None))
    out = []
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'DataTrackGroup': continue
        for tr in gg.findall('TrackGroup/Tracks/Track'):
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
    return out

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    blobs = collect(sys.argv[1], sys.argv[2])
    tmpl = next(b for b in blobs if len(b) == 480)
    ok = bad = 0
    for b in blobs:
        try:
            text = read_text(b)
        except Exception as ex:
            text = None
        if text is None: print('no text', len(b)); bad += 1; continue
        g = gen_blob(tmpl, text)
        if g == b: ok += 1
        else:
            bad += 1
            diffs = [(i, struct.unpack_from('<i', b, i)[0], struct.unpack_from('<i', g, i)[0]) for i in range(0, min(len(b), len(g)), 4) if b[i:i + 4] != g[i:i + 4]]
            print('MISMATCH', len(b), len(g), repr(text)[:30], diffs[:6])
    print('identical', ok, 'mismatch', bad, 'of', len(blobs))
