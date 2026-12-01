"""Merge short caption cues in '<title> (가로)' sequences for long-form reading.

usage: python capmerge.py <in.prproj> <out.prproj> [lo hi] [--dry] [--words=6] [--chars=26] [--gap=0.25]

Rules (user, 2026-10-18): cues were cut short for shorts; in landscape, consecutive cues are joined so that about
6 words are visible, but a cue that ends a sentence or a phrase is never joined with the next one.
  - boundary after a cue whose text ends with . , ? ! … ~ : ; or a sentence-final ending (다 요 죠 까 네)
  - joined text must stay <= --words words and <= --chars characters
  - cues separated by more than --gap seconds are not joined
Joining = the first cue keeps its blob (text replaced via fb.py) and is extended to the last cue's end (track item
End and TranscriptClip OutPoint); the other cue items are removed from the caption track.
Only '(가로)' sequences are touched. Orphaned BinaryHash data is re-hydrated from the input.
"""
import sys, os, gzip, re, base64, uuid, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fb
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
DRY = '--dry' in sys.argv
IN, OUT = args[0], args[1]
lo = int(args[2]) if len(args) > 2 else 0
hi = int(args[3]) if len(args) > 3 else 999
MAXW = int(opt.get('words', 6)); MAXC = int(opt.get('chars', 26)); GAP = float(opt.get('gap', 0.25))
TICKS = 254016000000
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
g = {'__file__': os.path.join(here, 'landscape_all.py')}
saved = sys.argv; sys.argv = [saved[0], 'x', IN, 'NUL']; exec(src, g); sys.argv = saved
sys.stdout.reconfigure(encoding='utf-8')
ref, byid, pis, nm, seq_of_item, ET = g['ref'], g['byid'], g['pis'], g['nm'], g['seq_of_item'], g['ET']
raw_in = gzip.open(IN).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw_in): blobs.setdefault(m.group(1), m.group(2).strip())

END_PUNCT = tuple('.,?!…~:;')
END_KO = tuple('다요죠까네')
def is_boundary(text):
    t = text.strip().rstrip('"\')]」』')
    return not t or t.endswith(END_PUNCT) or t.endswith(END_KO)

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

def cue(e):
    """dict with start/end ticks, block element, FormattedTextData element, text, transcript clip"""
    st = int(e.findtext('DataClipTrackItem/ClipTrackItem/TrackItem/Start') or 0)
    en = int(e.findtext('DataClipTrackItem/ClipTrackItem/TrackItem/End'))
    blk = ref(e.find('BlockVector/BlockVectorItem'))
    f = blk.find('FormattedTextData') if blk is not None else None
    data = ((f.text or '').strip() or blobs.get(f.attrib.get('BinaryHash'))) if f is not None else None
    tree = fb.parse(base64.b64decode(data)) if data else None
    text = tree.fields[0].fields[0].items[0].fields[0].s if tree is not None else ''
    sub = ref(e.find('DataClipTrackItem/ClipTrackItem/SubClip'))
    tc = ref(sub.find('Clip')) if sub is not None else None
    return dict(e=e, start=st, end=en, f=f, tree=tree, text=text, tc=tc)

def set_text(c, text):
    tree = c['tree']
    runs = tree.fields[0].fields[0].items
    runs[0].fields[0] = fb.Str(text)
    del runs[1:]
    nb = fb.build(tree)
    c['f'].text = base64.b64encode(nb).decode()
    c['f'].set('BinaryHash', new_hash(len(nb)))

def set_end(c, end):
    c['e'].find('DataClipTrackItem/ClipTrackItem/TrackItem/End').text = str(end)
    clip = c['tc'].find('DataClip/Clip')
    ip = int(clip.findtext('InPoint') or 0)
    clip.find('OutPoint').text = str(ip + end - c['start'])

titles = json.load(open(os.path.join(here, 'export_list.json'), encoding='utf-8'))
tot_before = tot_after = 0
for t in titles:
    num, name = t.split(' ', 1)
    if not (lo <= int(num.split('-')[0]) <= hi): continue
    pi = next((e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == name + ' (가로)' and seq_of_item(e) is not None), None)
    if pi is None: continue
    seq = seq_of_item(pi)
    for tg in seq.findall('TrackGroups/TrackGroup'):
        gg = ref(tg.find('Second'))
        if gg is None or gg.tag != 'DataTrackGroup': continue
        for tr in gg.findall('TrackGroup/Tracks/Track'):
            track = ref(tr)
            lst = track.find('.//TrackItems')
            entries = lst.findall('TrackItem')
            cues = sorted((cue(ref(x)) | {'li': x} for x in entries if ref(x) is not None and ref(x).tag == 'CaptionDataClipTrackItem'), key=lambda c: c['start'])
            if not cues: continue
            groups, cur = [], [cues[0]]
            for c in cues[1:]:
                last = cur[-1]
                joined = ' '.join(x['text'].strip() for x in cur + [c])
                if (not is_boundary(last['text']) and (c['start'] - last['end']) / TICKS <= GAP
                        and len(joined.split()) <= MAXW and len(joined) <= MAXC
                        and last['tree'] is not None and c['tree'] is not None):
                    cur.append(c)
                else:
                    groups.append(cur); cur = [c]
            groups.append(cur)
            sample = []
            for grp in groups:
                if len(grp) == 1: continue
                head = grp[0]
                text = ' '.join(x['text'].strip() for x in grp)
                set_text(head, text)
                set_end(head, grp[-1]['end'])
                for x in grp[1:]: lst.remove(x['li'])
                if len(sample) < 4: sample.append(text)
            for i, x in enumerate(lst.findall('TrackItem')): x.set('Index', str(i))
            tot_before += len(cues); tot_after += len(groups)
            print(f'{num} {name[:22]}: captions {len(cues)} -> {len(groups)} | e.g. {sample}')
print('total', tot_before, '->', tot_after)
if not DRY:
    data = '<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(g['root'], encoding='unicode')
    have = set(m.group(1) for m in re.finditer(r'BinaryHash="([^"]+)">\s*[A-Za-z0-9+/=]', data))
    orph = set(re.findall(r'BinaryHash="([^"]+)"', data)) - have
    fixed = set()
    def sub(m):
        h = m.group(3)
        if h in orph and h not in fixed and h in blobs:
            fixed.add(h); return f'<{m.group(1)}{m.group(2)}BinaryHash="{h}">{blobs[h]}</{m.group(1)}>'
        return m.group(0)
    data = re.sub(r'<(\w+)([^<>]*?)BinaryHash="([^"]+)"(\s*/>|>\s*</\w+>)', sub, data)
    print('orphans', len(orph), 'rehydrated', len(fixed))
    ET.fromstring(data.encode('utf-8'))
    with gzip.open(OUT, 'wb') as f: f.write(data.encode('utf-8'))
    print('WROTE', OUT)
