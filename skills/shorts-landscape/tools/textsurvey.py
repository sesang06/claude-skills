"""usage: textsurvey.py <prproj>...  -- survey every text in '(가로)' sequences against the 186 reference look.
Per sequence: title runs (texts, per-run size), game-title labels, captions (font size, double/edge spaces,
old/new caption format), other text layers. Prints only deviations."""
import sys, os, gzip, re, base64, json, struct, collections
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
sys.stdout.reconfigure(encoding='utf-8')
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
CAP = bytes.fromhex('0c000800000004000a000000')

def f32(r): return struct.unpack('<f', r.b)[0] if isinstance(r, fb.Raw) and len(r.b) == 4 else None
def runs(tree):
    v = tree.fields[0].fields.get(0)
    return v.items if isinstance(v, fb.Vec) else []
def run_text(r): return r.fields[0].s if 0 in r.fields else ''
def run_size(r): return f32(r.fields[1].fields.get(1)) if 1 in r.fields else None
def spaces_bad(t): return '  ' in t

for PRJ in sys.argv[1:]:
    g = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', PRJ, 'NUL']; exec(src, g); sys.argv = saved
    ref, byid, pis, nm, seq_of_item = g['ref'], g['byid'], g['pis'], g['nm'], g['seq_of_item']
    raw = gzip.open(PRJ).read().decode('utf-8')
    blobs = {}
    for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw): blobs.setdefault(m.group(1), m.group(2).strip())
    def data(el): return base64.b64decode((el.text or '').strip() or blobs.get(el.attrib.get('BinaryHash')))
    print('########', os.path.basename(PRJ))
    seqs = sorted((nm(e), e) for e in pis.values() if e.tag == 'ClipProjectItem' and (nm(e) or '').endswith(' (가로)') and seq_of_item(e) is not None)
    for name, pi in seqs:
        seq = seq_of_item(pi)
        issues = []
        cap_n = cap_old = cap_sp = 0; cap_sizes = collections.Counter()
        for tg in seq.findall('TrackGroups/TrackGroup'):
            gg = ref(tg.find('Second'))
            if gg is None: continue
            if gg.tag == 'DataTrackGroup':
                for tr in gg.findall('TrackGroup/Tracks/Track'):
                    for it in ref(tr).findall('.//TrackItems/TrackItem'):
                        e = ref(it)
                        if e is None or e.tag != 'CaptionDataClipTrackItem': continue
                        blk = ref(e.find('BlockVector/BlockVectorItem'))
                        f = blk.find('FormattedTextData') if blk is not None else None
                        if f is None: continue
                        b = data(f); cap_n += 1
                        if CAP in b: cap_old += 1
                        t = fb.parse(b)
                        for r in runs(t):
                            cap_sizes[round(run_size(r) or 0, 1)] += 1
                            if spaces_bad(run_text(r)) or run_text(r) != run_text(r).strip(): cap_sp += 1
            elif gg.tag == 'VideoTrackGroup':
                for ti, tr in enumerate(gg.findall('TrackGroup/Tracks/Track')):
                    for it in ref(tr).findall('.//TrackItems/TrackItem'):
                        e = ref(it)
                        if e is None or e.find('ClipTrackItem/TrackItem/End') is None: continue
                        for co in g['components'](e):
                            if co is None: continue
                            ps = g['params'](co)
                            pos = g['pget'](ps, '위치'); st = g['pget'](ps, '소스 텍스트')
                            if pos is None or st is None: continue
                            x, y = g['pt'](g['get_static'](pos))
                            if not (-0.05 <= x <= 1.05): continue
                            sv = st.find('StartKeyframeValue')
                            if sv is None or (not (sv.text or '').strip() and sv.attrib.get('BinaryHash') not in blobs): continue
                            t = fb.parse(data(sv))
                            rs = [(run_text(r), round(run_size(r) or 0, 2)) for r in runs(t)]
                            full = ''.join(x for x, _ in rs)
                            kind = 'title' if abs(x - 0.5) < 0.003 and abs(y - 146 / 1080) < 0.003 else ('game' if abs(x - 51 / 1920) < 0.003 and abs(y - 240 / 1080) < 0.003 else 'text')
                            st0 = g['item_start'](e)
                            if kind == 'title':
                                sizes = [s for _, s in rs]
                                ok = len(rs) == 2 and sizes == [211.0, 211.0]  # user 2026-10-18: one size 211 for the whole title and not spaces_bad(full) and rs[0][0].endswith(' ') and not rs[1][0].startswith(' ')
                                if not ok: issues.append(f'TITLE {rs}')
                            elif kind == 'game':
                                if spaces_bad(full) or full != full.strip(): issues.append(f'game@{st0:.0f}s spaces {full!r}')
                                issues.append(f'game@{st0:.0f}s sizes {[s for _, s in rs]}') if len({s for _, s in rs}) > 1 else None
                            else:
                                if full.strip() and (spaces_bad(full)):
                                    issues.append(f'text@{st0:.0f}s V{ti+1} spaces {full!r}')
        if cap_old: issues.append(f'captions old-format {cap_old}/{cap_n}')
        if cap_sp: issues.append(f'captions with extra spaces {cap_sp}')
        if len(cap_sizes) > 1: issues.append(f'caption sizes {dict(cap_sizes)}')
        print(name[:28], '| OK' if not issues else '| ' + ' ; '.join(issues))
