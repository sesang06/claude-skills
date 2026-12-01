"""Restore caption text in '<title> (가로)' sequences from the original short, in the landscape caption style.
usage: python caprestore.py <in.prproj> <out.prproj> [--dry]

The landscape style is the one the user set up in '노가다를 없애는 게임의 보상 설계법 (가로)': identical to the
portrait caption formatting except that the portrait-only vertical offset field is not used. The portrait
blob is therefore copied and that offset (float after CAP_PAT) is set to 0, i.e. the default position.
Landscape items are matched to portrait items by track index and start time. Only Blocks without text are
filled; sequences whose captions are intact are left alone."""
import sys, os, gzip, base64, struct, re, uuid
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
IN, OUT = sys.argv[1], sys.argv[2]
DRY = '--dry' in sys.argv
SUFFIX = ' (가로)'
CAP_PAT = bytes.fromhex('0c000800000004000a000000')

raw = gzip.open(IN).read().decode('utf-8')
blobs = {}
for m in re.finditer(r'BinaryHash="([^"]+)">([A-Za-z0-9+/=\s]+)<', raw):
    blobs.setdefault(m.group(1), m.group(2).strip())
root = ET.fromstring(raw.encode('utf-8'))
byid = {e.attrib['ObjectID']: e for e in root if 'ObjectID' in e.attrib}
byuid = {e.attrib['ObjectUID']: e for e in root if 'ObjectUID' in e.attrib}
TICKS = 254016000000

def ref(el):
    if el is None: return None
    r = el.attrib.get('ObjectRef'); u = el.attrib.get('ObjectURef')
    return byid.get(r) if r else byuid.get(u)

def nm(e):
    n = e.find('ProjectItem/Name'); return n.text if n is not None else None

def seq_of_item(pi):
    mc = ref(pi.find('MasterClip'))
    if mc is None: return None
    for c in mc.findall('Clips/Clip'):
        cl = ref(c)
        src = ref(cl.find('.//Source')) if cl is not None else None
        if src is not None and src.tag == 'VideoSequenceSource': return ref(src.find('.//Sequence'))
    return None

seqs = {}
for e in byuid.values():
    if e.tag == 'ClipProjectItem':
        s = seq_of_item(e)
        if s is not None: seqs[nm(e)] = s

def caption_items(seq):
    """[(track index, start ticks, Block element)]"""
    out = []
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'DataTrackGroup': continue
        for ti, tr in enumerate(g.findall('TrackGroup/Tracks/Track')):
            for it in ref(tr).findall('.//TrackItems/TrackItem'):
                e = ref(it)
                if e is None: continue
                start = int(e.findtext('.//TrackItem/Start') or 0)
                blk = None
                stack, seen = [e], set()
                while stack and blk is None:
                    el = stack.pop()
                    if id(el) in seen: continue
                    seen.add(id(el))
                    if el.tag == 'Block': blk = el; break
                    for sub in el.iter():
                        if 'ObjectRef' in sub.attrib and sub is not el:
                            t = byid.get(sub.attrib['ObjectRef'])
                            if t is not None: stack.append(t)
                out.append((ti, start, blk))
    return out

def blob_of(blk):
    f = blk.find('FormattedTextData') if blk is not None else None
    if f is None: return None
    data = (f.text or '').strip() or blobs.get(f.attrib.get('BinaryHash'))
    return base64.b64decode(data) if data else None

def landscape_blob(b):
    b = bytearray(b)
    i = b.find(CAP_PAT)
    if i >= 0: struct.pack_into('<f', b, i + len(CAP_PAT), 0.0)
    return bytes(b)

def new_hash(n):
    h = uuid.uuid4().hex[:24] + f'{n + 12:08x}'
    return f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}'

import copy
def caption_tracks(seq):
    out = []
    for tg in seq.findall('TrackGroups/TrackGroup'):
        g = ref(tg.find('Second'))
        if g is None or g.tag != 'DataTrackGroup': continue
        out += [ref(tr) for tr in g.findall('TrackGroup/Tracks/Track') if ref(tr) is not None and ref(tr).find('.//CaptionDataTemplateStyle') is not None]
    return out

REF_SEQ = '노가다를 없애는 게임의 보상 설계법' + SUFFIX
ref_track = caption_tracks(seqs[REF_SEQ])[0]
REF_STYLE = {t: copy.deepcopy(ref_track.find('.//' + t)) for t in ('CaptionDataTemplateStyle', 'ParentStyle')}
ts = REF_STYLE['CaptionDataTemplateStyle']
if not (ts.text or '').strip(): ts.text = blobs[ts.attrib['BinaryHash']]
ts.attrib.pop('BinaryHash', None); ts.set('BinaryHash', new_hash(len(base64.b64decode(ts.text))))

total = 0
for title, lseq in sorted(seqs.items()):
    if not title or not title.endswith(SUFFIX): continue
    pseq = seqs.get(title[:-len(SUFFIX)])
    if pseq is None: print('!! no portrait', title); continue
    L, P = caption_items(lseq), caption_items(pseq)
    pmap = {(ti, st): blk for ti, st, blk in P}
    if title == '노가다를 없애는 게임의 보상 설계법' + SUFFIX: continue  # user-made reference, already styled
    empty = [(ti, st, blk) for ti, st, blk in L if blk is not None]  # restore/normalize every landscape caption
    fixed = miss = 0
    for ti, st, blk in empty:
        pb = blob_of(pmap.get((ti, st)))
        if pb is None: miss += 1; continue
        b = landscape_blob(pb)
        for old in blk.findall('FormattedTextData'): blk.remove(old)
        f = ET.SubElement(blk, 'FormattedTextData', {'Encoding': 'base64', 'BinaryHash': new_hash(len(b))})
        f.text = base64.b64encode(b).decode()
        fixed += 1
    total += fixed
    # caption track style -> the landscape caption style of the reference sequence
    nstyled = 0
    for tr in caption_tracks(lseq):
        for tag in ('CaptionDataTemplateStyle', 'ParentStyle'):
            holder = next((x for x in tr.iter() if any(c.tag == tag for c in x)), None)
            if holder is None: continue
            old = holder.find(tag); i = list(holder).index(old)
            holder.remove(old); holder.insert(i, copy.deepcopy(REF_STYLE[tag]))
        nstyled += 1
    print(f'{title}: captions {len(L)}, restored {fixed}, no portrait text {miss}, tracks styled {nstyled}')
print('restored total', total)
if not DRY:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(OUT, 'wb') as fh: fh.write(data)
    print('WROTE', OUT)
