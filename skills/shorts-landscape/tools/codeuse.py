"""usage: codeuse.py <prefix...> -- for each short (codemedia.json bin prefix), list code media, dims/duration, and usage in (가로)."""
import sys, os, json, subprocess
sys.stdout.reconfigure(encoding='utf-8')
here = os.path.dirname(os.path.abspath(__file__))
prefixes = sys.argv[1:]
cm = json.load(open(os.path.join(here, 'codemedia.json'), encoding='utf-8'))
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', 'F:/숏츠 편집/베지에 곡선_2.prproj', 'NUL']
exec(src)
def find_seq_item(t): return next((e for e in pis.values() if e.tag == "ClipProjectItem" and nm(e) == t and seq_of_item(e) is not None), None)
for b, lst in cm.items():
    if not any(b.startswith(p) for p in prefixes): continue
    title = b.split(' ', 1)[1]
    print('==', b)
    names = {}
    for o, n in lst:
        pr = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration', '-of', 'csv=p=0', n], capture_output=True, text=True).stdout.split()
        print('   ', os.path.basename(n), pr, '<-', o)
        names[os.path.basename(n).lower()] = n
    pi = find_seq_item(title + SUFFIX)
    if pi is None: print('   !! no (가로) seq'); continue
    seq = seq_of_item(pi)
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'VideoTrackGroup': continue
        for ti, tr in enumerate(g.findall('TrackGroup/Tracks/Track')):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                d, fp, mcu, sub = item_media(e)
                if fp and os.path.basename(fp).lower() in names:
                    cl = ref(sub.find('Clip')).find('Clip')
                    print(f'    V{ti+1} {item_start(e):6.2f}-{int(e.findtext("ClipTrackItem/TrackItem/End"))/TICKS:6.2f} src {int(cl.findtext("InPoint"))/TICKS:6.2f}-{int(cl.findtext("OutPoint"))/TICKS:6.2f} item={nm(byuid[mcu]) if mcu in byuid else "?"!r} {os.path.basename(fp)}')
