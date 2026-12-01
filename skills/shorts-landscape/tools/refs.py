"""Reference lists (참고자료) for a 합본: one text file per short plus one combined file, in chapter order.

usage: python refs.py <합본.prproj> <list.txt> <chapters.txt> <out_dir> <combined.txt>
  - 참고 자료: columns J (영상 더보기 참고자료) and K (노션 기록 보충) of F:\\숏츠 편집\\숏츠_대본_유튜브_매핑.xlsx,
    matched by title (column B, trailing '?' ignored). Header lines ('참고 자료', '(없음)') and notes
    ('… 기록 없음') are dropped; '[Video Source Support]' is joined with the line after it.
  - 영상 출처: video files used by '<제목> (가로)' whose name ends in '[<11-char YouTube id>]'; audio-only files
    and names with OST/효과음/sound effect/SFX/BGM (효과음·음악) are left out.
  - out_dir gets 'NN <제목>.txt' (NN = order in the 합본); combined.txt has every short under its chapter time.
"""
import sys, os, re, zipfile, unicodedata
import xml.etree.ElementTree as XET
here = os.path.dirname(os.path.abspath(__file__))
PRJ, LIST, CHAP, OUTDIR, COMBINED = sys.argv[1:6]
XLSX = r'F:\숏츠 편집\숏츠_대본_유튜브_매핑.xlsx'
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
N = lambda s: unicodedata.normalize('NFC', s or '')
key = lambda s: N(s).rstrip('?？ ').strip()

titles = [re.sub(r'\s*\((씀|썼음|함|했음)\)\s*$', '', N(l).strip()) for l in open(LIST, encoding='utf-8-sig')]
titles = [t for t in titles if t]
chap = {}
for l in open(CHAP, encoding='utf-8'):
    m = re.match(r'(\S+) (.+)', l.strip())
    if m: chap[key(m.group(2))] = m.group(1)

# ---- spreadsheet
M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
z = zipfile.ZipFile(XLSX)
shared = []
if 'xl/sharedStrings.xml' in z.namelist():
    for si in XET.fromstring(z.read('xl/sharedStrings.xml')).iter(M + 'si'):
        shared.append(''.join(t.text or '' for t in si.iter(M + 't')))
rows = []
for row in XET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(M + 'row'):
    d = {}
    for c in row.findall(M + 'c'):
        col = re.match(r'[A-Z]+', c.attrib['r']).group()
        v = ''.join(t.text or '' for t in c.iter(M + 't'))
        if not v and c.find(M + 'v') is not None:
            v = c.find(M + 'v').text or ''
            if c.attrib.get('t') == 's': v = shared[int(v)]
        d[col] = v
    rows.append(d)

def ref_lines(text):
    out, lines = [], [re.sub(r'([^\s(:])(https?://)', r'\1 \2', l.strip()) for l in (text or '').splitlines() if l.strip()]
    i = 0
    while i < len(lines):
        l = lines[i]
        if re.fullmatch(r'참고\s*자료\s*:?', l) or l in ('(없음)',) or '기록 없음' in l: i += 1; continue
        if l == '[Video Source Support]' and i + 1 < len(lines):
            out.append(f'Video Source Support: {lines[i + 1]}'); i += 2; continue
        if out and not re.search(r'https?://', out[-1]) and re.fullmatch(r'https?://\S+', l):
            out[-1] = f'{out[-1]} {l}'; i += 1; continue   # title on one line, link on the next
        out.append(l); i += 1
    return out

# ---- footage used by each (가로) sequence
def used_files(seq, seen=None):
    seen = seen or set(); files = set()
    for el in seq_graph(seq):
        for s in el.iter():
            t = byuid.get(s.attrib.get('ObjectURef', ''))
            if t is None: continue
            if t.tag == 'Media' and t.findtext('FilePath'): files.add(t.findtext('FilePath').replace(BS, '/').split('/')[-1])
            if t.tag == 'Sequence' and t is not seq and id(t) not in seen:
                seen.add(id(t)); files |= used_files(t, seen)
    return files
seqs = {}
for e in pis.values():
    if e.tag == 'ClipProjectItem' and seq_of_item(e) is not None and (nm(e) or '').endswith(SUFFIX):
        seqs[key(nm(e)[:-len(SUFFIX)])] = seq_of_item(e)

AUDIO_EXT = {'mp3', 'wav', 'm4a', 'aac', 'ogg', 'flac', 'opus', 'wma'}
SFX = re.compile(r'\bOST\b|효과음|sound\s*effects?|\bsfx\b|\bBGM\b', re.I)
os.makedirs(OUTDIR, exist_ok=True)
combined = []
for i, t in enumerate(titles, 1):
    row = next((r for r in rows if key(r.get('B')) == key(t)), None)
    refs = (ref_lines(row.get('J')) + ref_lines(row.get('K'))) if row else []
    refs = list(dict.fromkeys(refs))
    vids = []
    for f in sorted(used_files(seqs[key(t)])) if key(t) in seqs else []:
        m = re.search(r'^(.*?)\s*\[([A-Za-z0-9_-]{11})\]\.(\w+)$', f)
        if not m or m.group(3).lower() in AUDIO_EXT or SFX.search(m.group(1)): continue  # 효과음·OST 제외
        vids.append(f'{m.group(1)} https://www.youtube.com/watch?v={m.group(2)}')
    body = [t]
    if row and row.get('G'): body.append(f'숏츠: {row["G"]}')
    body += ['', '참고 자료'] + ([f'- {r}' for r in refs] or ['- (기록 없음)'])
    if vids: body += ['', '영상 출처'] + [f'- {v}' for v in vids]
    with open(os.path.join(OUTDIR, f'{i:02d} {t.rstrip("?")}.txt'), 'w', encoding='utf-8') as f: f.write('\n'.join(body) + '\n')
    combined += [f'[{chap.get(key(t), "?")}] ' + body[0]] + body[1:] + ['']
    print(f'{i:02d} {t}: 참고 {len(refs)}, 영상 {len(vids)}' + ('' if row else '  !! 시트에 없음'))
with open(COMBINED, 'w', encoding='utf-8') as f: f.write('\n'.join(combined).rstrip() + '\n')
print('저장', OUTDIR, '/', COMBINED)
