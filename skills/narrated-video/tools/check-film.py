"""렌더와 효과음과 XML이 서로 맞는지 잰다. 셋은 서로 기다리지 않으므로 한꺼번에 돌린다.
  python check-film.py video <프로젝트> <렌더.mp4>                      # 규격, 내레이션 어긋남, 빈 화면, 제목과 자막 자리
  python check-film.py sound <프로젝트> <렌더.mp4> <효과음 폴더> <모아보기.jpg>  # 목소리보다 큰 소리, 소리마다 그 순간의 화면
  python check-film.py xml <효과음 폴더>                               # XML대로 다시 놓아 효과음.wav와 비교, 빠진 파일
고칠 것이 있으면 '확인:'으로 시작하는 줄이 나오고 종료 코드가 1이다.
"""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote
import numpy as np
from film import Film, probe
bad = []
def warn(*a): bad.append(a); print("확인:", *a)
def decode(f, sr=48000, ch=1):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def video(root, film):
    F = Film(root); W, H = F.size
    s = {t["codec_type"]: t for t in probe(film)["streams"]}; v = s["video"]
    n = int(v["nb_frames"]); print(f"{v['width']}x{v['height']} {v['avg_frame_rate']} {n}프레임 {n / F.fps:.3f}초, 소리 {'있음' if 'audio' in s else '없음'}")
    if [v["width"], v["height"], v["avg_frame_rate"]] != [W, H, f"{F.fps}/1"]: warn("규격이 plan.json과 다르다")
    if abs(n / F.fps - F.end) > 2 / F.fps: warn(f"길이가 {F.end}초가 아니다")
    if "audio" not in s: return warn("소리가 없다")
    a, b, sr = decode(F.path("assets/audio/narration.wav"), 16000), decode(film, 16000), 16000
    for t in np.linspace(3, len(a) / sr - 5, 5):
        i = int(t * sr); x = a[i:i + 2 * sr]
        if rms(x) < -45: continue
        c = np.correlate(b[i - sr // 5:i + 2 * sr + sr // 5], x, "valid"); off = (int(c.argmax()) - sr // 5) / sr * 1000
        print(f"내레이션 {t:.0f}초 어긋남 {off:+.1f}ms")
        if abs(off) > 20: warn(f"{t:.0f}초에서 내레이션이 {off:+.0f}ms 어긋난다")
    # 모든 프레임을 작게 줄여 한 번 훑는다. 장면이 바뀔 때 두세 프레임 비는 것도 잡는다
    w, h = W // 10, H // 10
    top, bottom = [round(p / 10) for p in F.band or (0, H)]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-threads", "4", "-i", film, "-an", "-vf", f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    runs, o, i = [], [0, 0], 0
    while len(r := p.stdout.read(w * h)) == w * h:
        x = np.frombuffer(r, np.uint8).reshape(h, w)
        if x[top:bottom].max() < 24:
            if runs and runs[-1][1] == i: runs[-1][1] = i + 1
            else: runs.append([i, i + 1])
        if F.band: o = [max(o[0], int(x[:top - 1].max())), max(o[1], int(x[bottom + 1:].max()))]
        i += 1
    if p.wait() or i != n: warn(f"프레임을 {i}개만 읽었다")
    empty = [f"{a / F.fps:.2f}~{b / F.fps:.2f}초" for a, b in runs if b - a > 1]
    print(f"{i}프레임을 봄, 빈 화면 {len(empty)}곳")
    if empty: warn("화면이 비는 때가 있다. 일부러 비운 순간인지 본다", empty[:12])
    if F.band:
        print("제목, 자막 자리의 가장 밝은 값", o)
        if max(o) > 8: warn("제목이나 자막 자리에 그림이 있다", o)


def sound(root, film, out, sheet):
    from PIL import Image, ImageDraw
    F = Film(root); voice, mix = decode(F.path("assets/audio/narration.wav")), decode(os.path.join(out, "효과음.wav"))
    v = [rms(voice[i:i + 4800]) for i in range(0, len(voice) - 4800, 4800)]; loud = float(np.median([x for x in v if x > -45]))
    if abs(mix).max() >= 1: warn("효과음이 찢어진다(최댓값 1 이상)")
    cues, by = json.load(open(F.path("data/sfx-cues.json"), encoding="utf-8")), {}
    for c in cues:
        i = int(c["start"] * 48000); x = mix[i:i + max(int(c["dur"] * 48000), 4801)]
        by.setdefault(c["kind"], []).append(max(rms(x[j:j + 4800]) for j in range(0, max(1, len(x) - 4800), 1200)) - loud)
    for kind, x in sorted(by.items(), key=lambda z: -max(z[1])):
        print(f"{kind:12} {len(x):3}개, 목소리보다 {max(x):+.1f}dB")
        if max(x) > -1.5: warn(f"{kind} 소리가 목소리만큼 크다. vol을 낮춘다")
    ex = json.load(open(F.path("data/sfx-config.json"), encoding="utf-8"))["extra"]
    top, bottom = F.band or (0, F.size[1]); W = 270; H = round(W * (bottom - top) / F.size[0])
    def grab(e):
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f'{e["at"] + 1.5 / F.fps:.3f}', "-i", film, "-frames:v", "1", "-vf", f"crop={F.size[0]}:{bottom - top}:0:{top},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (W, H), r) if len(r) == W * H * 3 else Image.new("RGB", (W, H), "red")
        d = ImageDraw.Draw(im); d.rectangle((0, 0, 118, 13), fill="black"); d.text((3, 1), f'{e["at"]:.2f} {e["kind"]}', fill="yellow"); return im
    # 같은 순간에 겹친 소리는 한 장이면 된다
    pick = [e for i, e in enumerate(ex) if i == 0 or e["at"] - ex[i - 1]["at"] > .06]
    with ThreadPoolExecutor(3) as p: ims = list(p.map(grab, pick))
    C, per = 7, 49
    for n in range(0, len(ims), per):
        part = ims[n:n + per]; s = Image.new("RGB", (W * C, H * -(-len(part) // C)))
        for i, im in enumerate(part): s.paste(im, (i % C * W, i // C * H))
        f = sheet if n == 0 else re.sub(r"(\.\w+)$", rf"-{n // per + 1}\1", sheet); s.save(f, quality=86); print(f, len(part), "장. 소리마다 그 순간 화면에서 일이 벌어지는지 직접 본다")


def xml(out):
    from xml.dom import minidom
    f = [f for f in glob.glob(os.path.join(glob.escape(out), "*.xml")) if "트랙 분리" not in os.path.basename(f)]
    assert len(f) == 1, f
    d, mix = minidom.parse(f[0]), decode(os.path.join(out, "효과음.wav"), ch=2).reshape(-1, 2)
    paths = {unquote(p.firstChild.data[17:]) for p in d.getElementsByTagName("pathurl")}
    lost = [p for p in paths if not os.path.exists(p)]; buf, n = np.zeros_like(mix), 0
    text = lambda c, t: c.getElementsByTagName(t)[0].firstChild.data
    for c in d.getElementsByTagName("clipitem"):
        if not re.fullmatch(r"c\d+-1", c.getAttribute("id")): continue
        a = decode(os.path.join(out, "클립", text(c, "name") + ".wav"), ch=2).reshape(-1, 2); i = int(text(c, "start")) * 800
        m = min(len(a), len(buf) - i); buf[i:i + m] += a[:m]; n += 1
    diff = float(abs(buf - mix).max()); s = d.getElementsByTagName("sequence")[0]
    print(text(s, "name"), text(s, "width"), "x", text(s, "height"), f"효과음 {n}개, 파일 {len(paths)}개, 효과음.wav와 가장 큰 차이 {diff:.6f}")
    if lost: warn("없는 파일", lost)
    if diff > 1e-3: warn("XML 자리가 효과음.wav와 다르다")


if __name__ == "__main__":
    {"video": video, "sound": sound, "xml": xml}[sys.argv[1]](*sys.argv[2:])
    sys.exit(bool(bad))
