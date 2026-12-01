"""usage: sizescan.py <project> ... -- per scene of each project, list portrait-size hints and local imports."""
import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
ANN = r'C:\Users\sesan\WebstormProjects\examples\examples\anniversary\src'
PAT = re.compile(r'1080|1920|VIEW_[WH]|view\.(width|height|size)\(|useScene\(\)\.getSize|getSize\(')
for p in sys.argv[1:]:
    ts = open(os.path.join(ANN, 'projects', p + '.ts'), encoding='utf-8').read()
    print('==', p)
    for sc in re.findall(r"scenes/([^?']+)\?scene", ts):
        path = os.path.join(ANN, 'scenes', sc + '.tsx')
        if not os.path.exists(path): path = path[:-4] + '.ts'
        s = open(path, encoding='utf-8').read()
        hits = [f'{i+1}:{l.strip()[:90]}' for i, l in enumerate(s.splitlines()) if PAT.search(l)]
        imps = re.findall(r"from '(\.[^']+)'", s)
        print(f'  {sc} ({len(s.splitlines())} lines) imports={imps}')
        for h in hits[:8]: print('     ', h)
