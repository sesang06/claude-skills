"""usage: offset.py portrait landscape [crop_y0 crop_y1] -- brightness-curve cross-correlation offset (landscape = portrait + d)."""
import sys, subprocess, numpy as np
P, L = sys.argv[1], sys.argv[2]
y0, y1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (420, 1260)
FPS = 20
def curve(path, vf):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf + f',fps={FPS},scale=16:16,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 256).astype(float)
    return a.mean(1)
pw = int(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width','-of','csv=p=0',P],capture_output=True,text=True).stdout.strip())
p = curve(P, f'crop=1080:{y1-y0}:0:{y0}' if pw == 1080 else 'null')
l = curve(L, 'null')
dp, dl = np.diff(p), np.diff(l)
best = []
for d in range(-6 * FPS, 6 * FPS + 1):
    a = dp[max(0, -d):]; b = dl[max(0, d):]
    n = min(len(a), len(b))
    if n < 100: continue
    c = np.corrcoef(a[:n], b[:n])[0, 1]
    best.append((c, d / FPS))
best.sort(reverse=True)
print('len P %.2f L %.2f' % (len(p) / FPS, len(l) / FPS))
print('top offsets (corr, L-P sec):', [(round(c, 3), o) for c, o in best[:5]])
# windowed: local offsets for drift check
for s in range(0, int(len(p) / FPS) - 8, 5):
    seg = dp[s * FPS:(s + 8) * FPS]
    if seg.std() < 0.05: print(f'  P {s:3d}s: flat'); continue
    r = []
    for d in range(-6 * FPS, 6 * FPS + 1):
        st = s * FPS + d
        if st < 0 or st + len(seg) > len(dl): continue
        r.append((np.corrcoef(seg, dl[st:st + len(seg)])[0, 1], d / FPS))
    r.sort(reverse=True); print(f'  P {s:3d}s: L-P {r[0][1]:+.2f} (corr {r[0][0]:.2f})')
