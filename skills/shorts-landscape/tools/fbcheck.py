"""usage: fbcheck.py <prproj>  -- parse+rebuild every caption (FormattedTextData) and text-layer (소스 텍스트)
blob in the project; report how many round-trip to an identical tree."""
import sys, os, gzip, re, base64
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
sys.stdout.reconfigure(encoding='utf-8')
raw = gzip.open(sys.argv[1]).read().decode('utf-8')
seen = {}
for m in re.finditer(r'<(FormattedTextData|StartKeyframeValue)[^>]*BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw):
    seen.setdefault(m.group(2), (m.group(1), m.group(3).strip()))
ok = bad = skip = 0
fails = []
for h, (tag, d) in seen.items():
    b = base64.b64decode(d)
    if len(b) < 16 or b[8:12] != bytes.fromhex('44332211'):
        skip += 1; continue
    try:
        t = fb.parse(b)
        t2 = fb.parse(fb.build(t))
        if fb.equal(t, t2): ok += 1
        else: bad += 1; fails.append((tag, h, len(b), 'tree differs'))
    except Exception as ex:
        bad += 1; fails.append((tag, h, len(b), repr(ex)[:80]))
print('blobs ok', ok, 'bad', bad, 'not-flatbuffer', skip)
for f in fails[:15]: print('  ', f)
