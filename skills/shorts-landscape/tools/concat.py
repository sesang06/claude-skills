"""Build a compilation (합본) sequence that nests '<제목> (가로)' sequences back-to-back, plus a chapter list.

usage: python concat.py <in.prproj> <out.prproj> <list.txt> <합본 이름> <chapters.txt> [--dry]
  list.txt: one short title per line, in order (blank lines ignored; a trailing note like ' (씀)' is dropped).
  For each title the sequence '<title> (가로)' must exist in the project (a missing/extra '?' is tolerated).
  - a new bin '<합본 이름>' is put at the top of the root bin, holding a new sequence '<합본 이름>'.
  - the new sequence copies the first short's (가로) sequence settings and tracks, without any clips.
  - each short becomes one nested video clip on V1 and one stereo nested audio clip on A1, default
    motion/volume, starting where the previous one ends (length = last clip end inside that sequence).
  - chapters.txt gets 'M:SS <title>' (H:MM:SS past an hour) for each short's start.
"""
import sys, os, re, copy, uuid, gzip, unicodedata
here = os.path.dirname(os.path.abspath(__file__))
ARGV0 = sys.argv[1:]
RFLAGS = [a for a in ARGV0 if a.startswith('--')]
PRJ, OUTP, LIST, NAME, CHAP = [a for a in ARGV0 if not a.startswith('--')]
RDRY = '--dry' in RFLAGS
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)  # defines its own FLAGS/DRY — this tool uses RFLAGS/RDRY
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
N = lambda s: unicodedata.normalize('NFC', s or '')

titles = []
for line in open(LIST, encoding='utf-8-sig'):
    t = re.sub(r'\s*\((씀|썼음|함|했음)\)\s*$', '', N(line).strip())
    if t: titles.append(t)

def key(s): return N(s).rstrip('?？ ').strip()
seq_items = {}
for e in pis.values():
    if e.tag == 'ClipProjectItem' and seq_of_item(e) is not None and (nm(e) or '').endswith(SUFFIX):
        seq_items.setdefault(key(nm(e)[:-len(SUFFIX)]), []).append(e)
picked, missing = [], []
for t in titles:
    c = seq_items.get(key(t), [])
    if len(c) == 1: picked.append((t, c[0]))
    else: missing.append(f'{t} ({len(c)}개)')
if missing: sys.exit('(가로) 시퀀스를 하나로 찾지 못함: ' + ', '.join(missing))

def tracks_of(seq):
    out = []
    for x in seq.iter():
        g = ref(x) if x is not seq else None
        if g is not None and g.tag.endswith('TrackGroup'):
            for t in g.iter():
                tr = ref(t) if t is not g else None
                if tr is not None and tr.tag.endswith('ClipTrack'): out.append(tr)
    return out

def items_of(track):
    return [ref(y) for y in track.findall('.//ClipItems/TrackItems/TrackItem')]

def seq_end(seq):
    return max((int(ti.findtext('.//TrackItem/End') or 0) for tr in tracks_of(seq) for ti in items_of(tr) if ti is not None), default=0)

def clips_of(pi):
    mc = ref(pi.find('MasterClip'))
    v = a = None
    for c in mc.findall('Clips/Clip'):
        cl = ref(c)
        s = ref(cl.find('.//Source'))
        if s is not None and s.tag == 'VideoSequenceSource': v = cl
        if s is not None and s.tag == 'AudioSequenceSource': a = cl
    return mc, v, a

plan, t0 = [], 0
for title, pi in picked:
    seq = seq_of_item(pi)
    dur = seq_end(seq)
    mc, v, a = clips_of(pi)
    if v is None or a is None or dur <= 0: sys.exit(f'중첩용 클립/길이를 못 찾음: {nm(pi)}')
    plan.append((title, pi, mc, v, a, t0, t0 + dur))
    t0 += dur

def ts(ticks):
    s = int(ticks // TICKS)
    return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'

chapters = [f'{ts(st)} {title}' for title, pi, mc, v, a, st, en in plan]
print(f'[{os.path.basename(PRJ)}] {NAME}: {len(plan)}편, 총 {ts(t0)} ({t0 / TICKS:.2f}s)')
for (title, pi, mc, v, a, st, en), ch in zip(plan, chapters):
    print(f'  {ch:50}  {(en - st) / TICKS:7.2f}s  <- {nm(pi)}')
if any(nm(e) == NAME for e in pis.values()): sys.exit(f'이미 "{NAME}" 항목이 있음')
if RDRY: print('(dry run)'); sys.exit(0)

# ---------------------------------------------------------------- new sequence shell
tpl_pi = plan[0][1]
tpl_seq = seq_of_item(tpl_pi)
SKIP = ('ClipTrackItem', 'TransitionTrackItem')
STOPTAGS = {'ClipProjectItem', 'BinProjectItem', 'RootProjectItem', 'Project', 'Media', 'MasterClip', 'Sequence'}
own = {tpl_pi.attrib['ObjectUID'], ref(tpl_pi.find('MasterClip')).attrib['ObjectUID'], tpl_seq.attrib['ObjectUID']}
idmap, uidmap, order, stack, seen = {}, {}, [], [tpl_pi], set()
while stack:
    el = stack.pop()
    if id(el) in seen: continue
    seen.add(id(el))
    if el.tag.endswith(SKIP): continue
    if el.tag in STOPTAGS and (el.attrib.get('ObjectUID') not in own): continue
    if 'ObjectID' in el.attrib: idmap[el.attrib['ObjectID']] = new_id()
    else: uidmap[el.attrib['ObjectUID']] = str(uuid.uuid4())
    order.append(el)
    for s in el.iter():
        if s is el: continue
        t = byid.get(s.attrib['ObjectRef']) if 'ObjectRef' in s.attrib else byuid.get(s.attrib['ObjectURef']) if 'ObjectURef' in s.attrib else None
        if t is not None and id(t) not in seen: stack.append(t)
clones = {}
for el in order:
    c = copy.deepcopy(el)
    if 'ObjectID' in c.attrib: c.set('ObjectID', idmap[el.attrib['ObjectID']])
    else: c.set('ObjectUID', uidmap[el.attrib['ObjectUID']])
    for s in c.iter():
        if s is c: continue
        if s.attrib.get('ObjectRef') in idmap: s.set('ObjectRef', idmap[s.attrib['ObjectRef']])
        if s.attrib.get('ObjectURef') in uidmap: s.set('ObjectURef', uidmap[s.attrib['ObjectURef']])
    for cid in c.iter('ClipID'): cid.text = str(uuid.uuid4())
    clones[id(el)] = c
register(list(clones.values()))
new_pi = clones[id(tpl_pi)]
new_mc = ref(new_pi.find('MasterClip'))
new_seq = clones[id(tpl_seq)]
new_pi.find('ProjectItem/Name').text = NAME
new_mc.find('Name').text = NAME
new_seq.find('Name').text = NAME
props = new_seq.find('Node/Properties')
for p in list(props):
    if p.tag.startswith('ExportSettings.') or p.tag.startswith('Monitor.') or p.tag == 'MZ.EditLine': props.remove(p)
    if p.tag == 'Seq.ExportID': p.text = str(uuid.uuid4())
lg = ref(new_mc.find('LoggingInfo'))
if lg is not None and lg.find('MediaOutPoint') is not None: lg.find('MediaOutPoint').text = str(t0)
for c in new_mc.findall('Clips/Clip'):
    s = ref(ref(c).find('.//Source'))
    if s is not None and s.find('OriginalDuration') is not None: s.find('OriginalDuration').text = str(t0)
new_tracks = tracks_of(new_seq)
for tr in new_tracks:
    for lst in tr.iter('TrackItems'):
        for x in list(lst): lst.remove(x)
def track(kind, index):
    return next(t for t in new_tracks if t.tag == kind and t.findtext('.//Track/Index') == str(index))
V1, A1 = track('VideoClipTrack', 0), track('AudioClipTrack', 0)

# ---------------------------------------------------------------- nested clips
def obj(tag, classid, version, oid=True):
    e = ET.Element(tag, {'ObjectID' if oid else 'ObjectUID': new_id() if oid else str(uuid.uuid4()),
                         'ClassID': classid, 'Version': version})
    root.append(e)
    (byid if oid else byuid)[e.attrib['ObjectID' if oid else 'ObjectUID']] = e
    return e
def sub_el(parent, tag, text=None, **attrib):
    x = ET.SubElement(parent, tag, attrib)
    if text is not None: x.text = text
    return x
def clip_copy(cl, length):
    c = copy.deepcopy(cl)
    c.set('ObjectID', new_id()); root.append(c); byid[c.attrib['ObjectID']] = c
    inner = c.find('Clip')
    for tag in ('OutPoint', 'InPoint'):
        for x in inner.findall(tag): inner.remove(x)
    pos = list(inner).index(inner.find('Source')) + 1
    o = ET.Element('OutPoint'); o.text = str(length); inner.insert(pos, o)
    i = ET.Element('InPoint'); i.text = '0'; inner.insert(pos + 1, i)
    for x in inner.findall('ClipID'): x.text = str(uuid.uuid4())
    for sc in c.findall('.//SecondaryContentItem'):
        s2 = copy.deepcopy(ref(sc)); s2.set('ObjectID', new_id()); root.append(s2); byid[s2.attrib['ObjectID']] = s2
        sc.set('ObjectRef', s2.attrib['ObjectID'])
    return c
def subclip(clip, mc, name):
    s = obj('SubClip', 'e0c58dc9-dbdd-4166-aef7-5db7e3f22e84', '6')
    sub_el(s, 'Clip', ObjectRef=clip.attrib['ObjectID'])
    sub_el(s, 'MasterClip', ObjectURef=mc.attrib['ObjectUID'])
    sub_el(s, 'Name', name); sub_el(s, 'OrigChGrp', '0')
    return s
def track_item_body(ti, chain, st, en, sub):
    cti = sub_el(ti, 'ClipTrackItem', Version='8')
    sub_el(sub_el(cti, 'ComponentOwner', Version='1'), 'Components', ObjectRef=chain.attrib['ObjectID'])
    t = sub_el(cti, 'TrackItem', Version='4')
    if st: sub_el(t, 'Start', str(st))
    sub_el(t, 'End', str(en))
    sub_el(cti, 'SubClip', ObjectRef=sub.attrib['ObjectID'])
def add_to(track, ti):
    lst = track.find('.//ClipItems/TrackItems')
    sub_el(lst, 'TrackItem', Index=str(len(lst.findall('TrackItem'))), ObjectRef=ti.attrib['ObjectID'])

w, h = (new_seq.findtext('.//FrameRect') or '0,0,1920,1080').split(',')[2:]
for title, pi, mc, v, a, st, en in plan:
    length, name = en - st, nm(pi)
    vch = obj('VideoComponentChain', '0970e08a-f58f-4108-b29a-1a717b8e12e2', '3')
    for tag, val in (('DefaultMotion', 'true'), ('DefaultOpacity', 'true'),
                     ('DefaultMotionComponentID', '1'), ('DefaultOpacityComponentID', '2')): sub_el(vch, tag, val)
    sub_el(vch, 'ComponentChain', Version='3')
    vti = obj('VideoClipTrackItem', '368b0406-29e3-4923-9fcd-094fbf9a1089', '8')
    track_item_body(vti, vch, st, en, subclip(clip_copy(v, length), mc, name))
    sub_el(vti, 'IsCreatedWithNewColorManagement', 'true'); sub_el(vti, 'PixelAspectRatio', '1,1')
    sub_el(vti, 'ToneMapSettings', '{"peak":-1,"version":3}'); sub_el(vti, 'FrameRect', f'0,0,{w},{h}')
    add_to(V1, vti)
    ach = obj('AudioComponentChain', '3cb131d1-d3c0-47ae-a19a-bdf75ea11674', '4')
    for tag, val in (('DefaultVol', 'true'), ('DefaultVolumeComponentID', '1'), ('DefaultChannelVolumeComponentID', '2')): sub_el(ach, tag, val)
    sub_el(ach, 'ComponentChain', Version='3')
    sub_el(ach, 'AudioChannelLayout', a.findtext('AudioChannelLayout') or '[{"channellabel":100},{"channellabel":101}]')
    sub_el(ach, 'ChannelType', '1')
    ati = obj('AudioClipTrackItem', '064ec682-9ba6-11d5-af2d-9ca32c7d6164', '11')
    track_item_body(ati, ach, st, en, subclip(clip_copy(a, length), mc, name))
    sub_el(ati, 'ID', str(uuid.uuid4())); sub_el(ati, 'PreRenderComponentChainHashVersion', '1')
    add_to(A1, ati)

# ---------------------------------------------------------------- bin at the top of the root
rootpi = next(e for e in pis.values() if e.tag == 'RootProjectItem')
tpl_bin = next(e for e in pis.values() if e.tag == 'BinProjectItem')
nb = copy.deepcopy(tpl_bin); nb.set('ObjectUID', str(uuid.uuid4()))
nb.find('ProjectItem/Name').text = NAME
items = nb.find('ProjectItemContainer/Items')
for x in list(items): items.remove(x)
sub_el(items, 'Item', Index='0', ObjectURef=new_pi.attrib['ObjectUID'])
root.append(nb); byuid[nb.attrib['ObjectUID']] = nb
lst = rootpi.find('ProjectItemContainer/Items')
entries = lst.findall('Item')
for x in list(lst): lst.remove(x)
entries.insert(0, ET.Element('Item', {'Index': '0', 'ObjectURef': nb.attrib['ObjectUID']}))
for i, x in enumerate(entries): x.set('Index', str(i)); lst.append(x)

data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
ET.fromstring(data)
with gzip.open(OUTP, 'wb') as f: f.write(data)
with open(CHAP, 'w', encoding='utf-8') as f: f.write('\n'.join(chapters) + '\n')
print(f'저장 {OUTP}\n북마크 {CHAP}')
