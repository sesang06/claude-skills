"""usage: gamesurvey.py <prproj>...  -- per '(가로)' sequence: video-file clips on V1..Vn that are not code renders
(codemedia.json) nor stills, with their time ranges, and the existing game-title labels."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
CODE = json.load(open(os.path.join(here, 'codemedia.json'), encoding='utf-8'))
code_names = set()
for v in CODE.values():
    for x in (v if isinstance(v, list) else v.keys() if isinstance(v, dict) else []):
        code_names.add(os.path.basename(str(x)).lower())
titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
sys.stdout.reconfigure(encoding='utf-8')
for PRJ in sys.argv[1:]:
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', PRJ, 'NUL']; exec(src, g); sys.argv = saved
    ref, pis, nm, seq_of_item = g['ref'], g['pis'], g['nm'], g['seq_of_item']
    for t in titles:
        num, name = t.split(' ', 1)
        pi = next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name + ' (가로)' and seq_of_item(e) is not None), None)
        if pi is None: continue
        seq = seq_of_item(pi)
        files, labels = {}, 0
        for tg in seq.findall('TrackGroups/TrackGroup'):
            gg = ref(tg.find('Second'))
            if gg is None or gg.tag != 'VideoTrackGroup': continue
            for ti, tr in enumerate(gg.findall('TrackGroup/Tracks/Track')):
                for it in ref(tr).findall('.//TrackItems/TrackItem'):
                    e = ref(it)
                    if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                    for ps in g['text_layers'](e):
                        x, y = g['pt'](g['get_static'](g['pget'](ps, '위치')))
                        if g['near'](x, 51 / 1920, 0.003) and g['near'](y, 240 / 1080, 0.003): labels += 1
                    dims, fp, mcu, sub = g['item_media'](e)
                    if not fp or fp == '<nested>': continue
                    b = os.path.basename(fp)
                    if os.path.splitext(b)[1].lower() not in g['VIDEO_EXT']: continue
                    if b.lower() in code_names or ' 가로' in b or 'landscape' in b.lower(): continue
                    files.setdefault(b, []).append(ti + 1)
        print(f'{num} labels={labels}')
        for b, tr in files.items(): print(f'    {b}  V{sorted(set(tr))} x{len(tr)}')
