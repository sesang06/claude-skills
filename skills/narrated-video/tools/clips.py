"""film.json의 clips대로 게임 영상 구간을 잘라 assets/clips/에 넣는다. 소리는 뺀다.
  python clips.py <프로젝트> [이름...]
clips: 이름 -> {"file": 원본 이름 첫머리나 전체 경로, "at": 시작 초, "length": 길이, "x": 가로 중심 0~1 (기본 .5), "bars": 위아래 검은 띠를 뺀 세로/가로 비율, "fps": 기본 30}
화면에 들어갈 길이보다 0.2초쯤 길게 자른다. 짧으면 build-index.py가 알려 준다.
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from film import Film, probe
F = Film(sys.argv[1])
W, H = F.size[0], (F.band[1] - F.band[0] if F.band else F.size[1])
H += H % 2


def cut(name):
    c = F.cfg["clips"][name]
    src = [c["file"]] if os.path.isfile(c["file"]) else glob.glob(os.path.join(F.cfg["source"], glob.escape(c["file"]) + "*.mp4"))
    assert len(src) == 1, (name, c["file"], src)
    out, bars = F.path("assets", "clips", name + ".mp4"), c.get("bars")
    crop = f"crop=iw:iw*{bars}:0:(ih-iw*{bars})/2," if bars else ""
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(c["at"]), "-t", str(c["length"]), "-i", src[0], "-vf",
                    f"{crop}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{c.get('x', .5)}:(ih-{H})/2,setsar=1,fps={c.get('fps', 30)},format=yuv420p",
                    "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-g", "15", "-threads", "2", "-movflags", "+faststart", out], check=True)
    return f"{name:14} {W}x{H} {float(probe(out)['format']['duration']):.2f}초"


os.makedirs(F.path("assets", "clips"), exist_ok=True)
with ThreadPoolExecutor(2) as p:
    for r in p.map(cut, sys.argv[2:] or F.cfg["clips"]): print(r, flush=True)
