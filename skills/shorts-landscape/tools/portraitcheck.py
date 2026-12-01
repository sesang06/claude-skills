"""usage: portraitcheck.py <prproj>... -- for every short that has a '(가로)' copy, list video items of the PORTRAIT
sequence whose media is a landscape file (name contains ' 가로', 'landscape' or '_landscape'), i.e. portrait
shorts that a swap changed by accident (shared VideoMediaSource objects)."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.stdout.reconfigure(encoding='utf-8')
for PRJ in sys.argv[1:]:
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', PRJ, 'NUL']; exec(src, g); sys.argv = saved
    print('########', os.path.basename(PRJ))
    for pi in [e for e in g['pis'].values() if e.tag == 'ClipProjectItem' and (g['nm'](e) or '').endswith(' (가로)') and g['seq_of_item'](e) is not None]:
        title = g['nm'](pi)[:-len(' (가로)')]
        pp = g['find_seq_item'](title)
        if pp is None: continue
        seq = g['seq_of_item'](pp)
        bad = []
        for tg in seq.findall('TrackGroups/TrackGroup'):
            gg = g['ref'](tg.find('Second'))
            if gg is None or gg.tag != 'VideoTrackGroup': continue
            for ti, tr in enumerate(gg.findall('TrackGroup/Tracks/Track')):
                for it in g['ref'](tr).findall('.//TrackItems/TrackItem'):
                    e = g['ref'](it)
                    if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                    dims, fp, mcu, sub = g['item_media'](e)
                    b = os.path.basename(fp or '')
                    if ' 가로' in b or 'landscape' in b.lower():
                        bad.append(f'V{ti + 1}@{g["item_start"](e):.1f} {b}')
        if bad: print(f'  {title[:30]}: {len(bad)} -> ' + '; '.join(bad[:4]))
