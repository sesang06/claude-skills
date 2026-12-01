import sys, os
PRJ, NAME = sys.argv[1], sys.argv[2]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'landscape_all.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- modes')[0]
sys.argv = [sys.argv[0], 'x', PRJ, 'NUL']
exec(src)
pi = next(e for e in pis.values() if e.tag == 'ClipProjectItem' and nm(e) == NAME)
me = media_of(pi)
def show(el, depth=0, seen=set()):
    if id(el) in seen or depth > 2: return
    seen.add(id(el))
    s = ET.tostring(el, encoding='unicode')
    print('  ' * depth + s[:1500].replace('\n', ' ')); print()
    for sub in el.iter():
        t = byid.get(sub.attrib.get('ObjectRef')) if 'ObjectRef' in sub.attrib else None
        if t is not None: show(t, depth + 1)
show(me)
