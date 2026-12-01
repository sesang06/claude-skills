"""Undo accidental changes to PORTRAIT shorts made by landscape swaps.

usage: python unshare.py <in.prproj> <out.prproj> [--ref=<pre-landscape backup.prproj>] [--dry]

Bug: a '(가로)' copy and its portrait short can share *MediaSource objects (VideoMediaSource / AudioMediaSource).
landscape_all.py swap re-pointed the Media inside those shared sources, so the portrait short started showing
the landscape file too. For every portrait/(가로) pair this script finds shared media sources whose Media is a
landscape file, gives the (가로) side its own copy (keeping the landscape media) and points the shared original
back at the media of the portrait item's own master clip.
"""
import sys, os, copy
here = os.path.dirname(os.path.abspath(__file__))
IN_, OUT_ = sys.argv[1], sys.argv[2]
MY_DRY = '--dry' in sys.argv
REFP = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--ref=')), None)
src = open(os.path.join(here, 'landscape_all.py'), encoding='utf-8').read().split("if MODE == 'clone':")[0]
sys.argv = [sys.argv[0], 'x', IN_, 'NUL']
exec(src)
sys.stdout.reconfigure(encoding='utf-8')
SOURCES = ('VideoMediaSource', 'AudioMediaSource')

def is_land(media):
    p = os.path.basename(media.findtext('FilePath') or '') if media is not None else ''
    return ' 가로' in p or 'landscape' in p.lower()

def media_ref(srcel):
    m = srcel.find('MediaSource/Media')
    return m

def master_media(mc, kind):
    """Media of a master clip's own chain (first source of the requested kind)."""
    stack, seen = [mc], set()
    while stack:
        el = stack.pop()
        if el is None or id(el) in seen: continue
        seen.add(id(el))
        if el.tag == kind:
            m = media_ref(el)
            if m is not None: return m.attrib['ObjectURef']
        for s in el.iter():
            if s is el: continue
            t = byid.get(s.attrib['ObjectRef']) if 'ObjectRef' in s.attrib else None
            if t is not None and t.tag in ('VideoClip', 'AudioClip', 'VideoMediaSource', 'AudioMediaSource'): stack.append(t)
    return None

REF = None
if REFP:
    REF = {'__file__': os.path.join(here, 'landscape_all.py')}
    saved = sys.argv; sys.argv = [saved[0], 'x', REFP, 'NUL']; exec(src, REF); sys.argv = saved

def import_media(rm):
    """copy a Media object and the ObjectID objects it references from the reference project (new ids)"""
    stack, out, seen = [rm], [], set()
    while stack:
        el = stack.pop()
        if id(el) in seen: continue
        seen.add(id(el)); out.append(el)
        for x in el.iter():
            r = x.attrib.get('ObjectRef')
            if r and REF['byid'].get(r) is not None: stack.append(REF['byid'][r])
    idmap = {o.attrib['ObjectID']: new_id() for o in out if 'ObjectID' in o.attrib}
    copies = []
    for o in out:
        c = copy.deepcopy(o)
        if 'ObjectID' in c.attrib: c.set('ObjectID', idmap[c.attrib['ObjectID']])
        for x in c.iter():
            if x is not c and x.attrib.get('ObjectRef') in idmap: x.set('ObjectRef', idmap[x.attrib['ObjectRef']])
        copies.append(c)
    register(copies)
    print(f'   imported {os.path.basename(rm.findtext("FilePath"))} ({len(out)} objects) from {os.path.basename(REFP)}')

total = 0
for pi_l in [e for e in pis.values() if e.tag == 'ClipProjectItem' and (nm(e) or '').endswith(SUFFIX) and seq_of_item(e) is not None]:
    title = nm(pi_l)[:-len(SUFFIX)]
    pi_p = find_seq_item(title)
    if pi_p is None: continue
    gp = seq_graph(seq_of_item(pi_p)); gl = seq_graph(seq_of_item(pi_l))
    ids_l = {id(e) for e in gl}
    shared = [e for e in gp if e.tag in SOURCES]   # every source the portrait short uses (shared or not)
    for s in shared:
        m = media_ref(s)
        if m is None or not is_land(byuid.get(m.attrib['ObjectURef'])): continue
        # the original media object still exists (unreferenced): same folder, name without ' 가로'
        land = byuid[m.attrib['ObjectURef']]
        lp = land.findtext('FilePath')
        stem, ext = os.path.splitext(os.path.basename(lp))
        want = os.path.join(os.path.dirname(lp), stem.replace(' 가로', '') + ext).lower()
        cands = [e for e in root if e.tag == 'Media' and (e.findtext('FilePath') or '').lower() == want]
        orig = cands[0].attrib['ObjectUID'] if cands else None
        if not orig and REF is not None:   # take it from the pre-landscape backup (ids differ, match by path)
            rc = [e for e in REF['root'] if e.tag == 'Media' and (e.findtext('FilePath') or '').lower() == want]
            if rc:
                orig = rc[0].attrib['ObjectUID']
                if orig not in byuid: import_media(rc[0])
        if not orig:
            print(f'!! {title[:24]}: {s.tag} {s.attrib["ObjectID"]} original media for {os.path.basename(lp)} not found'); continue
        users_l = [c for c in gl if c.tag in ('VideoClip', 'AudioClip') and any(x.attrib.get('ObjectRef') == s.attrib['ObjectID'] for x in c.iter('Source'))]
        clone = copy.deepcopy(s); clone.set('ObjectID', new_id())
        if users_l: register([clone])
        for c in users_l:
            for x in c.iter('Source'):
                if x.attrib.get('ObjectRef') == s.attrib['ObjectID']: x.set('ObjectRef', clone.attrib['ObjectID'])
        land_name = os.path.basename(byuid[m.attrib['ObjectURef']].findtext('FilePath'))
        m.set('ObjectURef', orig)
        total += 1
        print(f'{title[:28]}: {s.tag} -> portrait {os.path.basename(byuid[orig].findtext("FilePath"))}, (가로) keeps {land_name} '
              f'(landscape users {len(users_l)})')
print('fixed sources', total)
if not MY_DRY and total:
    data = ('<?xml version="1.0" encoding="UTF-8" ?>\n' + ET.tostring(root, encoding='unicode')).encode('utf-8')
    ET.fromstring(data)
    with gzip.open(OUT_, 'wb') as f: f.write(data)
    print('WROTE', OUT_)
