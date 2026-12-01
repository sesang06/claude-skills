"""usage: capdump.py <prproj> <sequence> [n] -- dump the object graph of the first n caption track items."""
import sys, os, base64
here = os.path.dirname(os.path.abspath(__file__))
PRJ, SEQ = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 1
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
seq = seq_of_item(next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == SEQ and seq_of_item(e) is not None))
for tg in seq.findall('TrackGroups/TrackGroup'):
    g = ref(tg.find('Second'))
    if g is None or g.tag != 'DataTrackGroup': continue
    for tr in g.findall('TrackGroup/Tracks/Track'):
        items = ref(tr).findall('.//TrackItems/TrackItem')
        print('track', ref(tr).tag, 'items', len(items))
        for it in items[:N]:
            stack, seen = [ref(it)], set()
            while stack:
                el = stack.pop()
                if id(el) in seen: continue
                seen.add(id(el))
                s = ET.tostring(el, encoding='unicode')
                print(' ', el.tag, el.attrib.get('ObjectID') or el.attrib.get('ObjectUID'), len(s))
                for sub in el.iter():
                    if sub.tag in ('FormattedTextData', 'StartKeyframeValue') or (sub.text and len(sub.text) > 200):
                        t = sub.text or ''
                        print('     ', sub.tag, sub.attrib, len(t))
                        if t:
                            b = base64.b64decode(t)
                            print('      utf16?', b.decode('utf-16-le', 'ignore')[:80].encode('unicode_escape')[:200])
                            print('      utf8 ', b.decode('utf-8', 'ignore')[:200].replace('\n', '\\n'))
                    if 'ObjectRef' in sub.attrib and sub is not el:
                        t = byid.get(sub.attrib['ObjectRef'])
                        if t is not None: stack.append(t)
