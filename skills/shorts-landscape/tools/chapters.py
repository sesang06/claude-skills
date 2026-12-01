"""Chapter list (북마크) read from a saved 합본 timeline — use after editing the 합본 in Premiere.

usage: python chapters.py <합본.prproj> <합본 시퀀스 이름> <list.txt> <chapters.txt> [--dry]
  - every nested '<제목> (가로)' clip on V1 gives 'M:SS <제목>' at its start (H:MM:SS past an hour);
    titles are written as in list.txt (memo like ' (씀)' dropped). Other clips (e.g. 아웃트로) are reported, not listed.
"""
import sys, os, re, unicodedata
here = os.path.dirname(os.path.abspath(__file__))
ARGV0 = sys.argv[1:]
RDRY = '--dry' in ARGV0
PRJ, NAME, LIST, CHAP = [a for a in ARGV0 if not a.startswith('--')]
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
N = lambda s: unicodedata.normalize('NFC', s or '')
key = lambda s: N(s).rstrip('?？ ').strip()
titles = [re.sub(r'\s*\((씀|썼음|함|했음)\)\s*$', '', N(l).strip()) for l in open(LIST, encoding='utf-8-sig')]
by_key = {key(t): t for t in titles if t}

pi = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == NAME and seq_of_item(e) is not None)
seq = seq_of_item(pi)
v1 = None
for x in seq.iter():
    g = ref(x) if x is not seq else None
    if g is not None and g.tag == 'VideoTrackGroup':
        for t in g.iter():
            tr = ref(t) if t is not g else None
            if tr is not None and tr.tag == 'VideoClipTrack' and tr.findtext('.//Track/Index') == '0': v1 = tr
items = []
for y in v1.findall('.//ClipItems/TrackItems/TrackItem'):
    ti = ref(y)
    st = int(ti.findtext('.//TrackItem/Start') or 0); en = int(ti.findtext('.//TrackItem/End') or 0)
    sub = ref(ti.find('.//SubClip')); name = sub.findtext('Name') if sub is not None else '?'
    items.append((st, en, name))
items.sort()

def ts(ticks):
    s = int(ticks // TICKS)
    return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'
lines, seen = [], set()
for st, en, name in items:
    base = name[:-len(SUFFIX)] if name.endswith(SUFFIX) else None
    t = by_key.get(key(base)) if base else None
    if t:
        lines.append(f'{ts(st)} {t}'); seen.add(key(t))
        print(f'  {ts(st):>6}  {(en - st) / TICKS:7.2f}s  {t}')
    else:
        print(f'  {ts(st):>6}  {(en - st) / TICKS:7.2f}s  ({name} — 북마크에 넣지 않음)')
missing = [t for t in titles if t and key(t) not in seen]
if missing: print('  !! 타임라인에 없는 제목:', ', '.join(missing))
print(f'  총 길이 {ts(max(en for _, en, _ in items))}')
if not RDRY:
    with open(CHAP, 'w', encoding='utf-8') as f: f.write('\n'.join(lines) + '\n')
    print('저장', CHAP)
