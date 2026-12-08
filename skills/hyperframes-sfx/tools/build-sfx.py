"""HyperFrames 영상의 움직임에 맞춰 효과음을 배치하고, 영상과 분리된 효과음 WAV 한 개로 뽑는다.

효과음은 영상 렌더에 넣지 않는다(Premiere에서 후처리). 기본 동작은 index.html을 건드리지 않는다.

입력 (프로젝트 폴더 기준)
- index.html: 루트 길이, 장면 호스트(data-composition-id), 소리 있는 영상(data-has-audio="true") 구간, (있으면) SEAMS 표
- data/motion-events.json: extract-motion-events.cjs 출력
- assets/sfx/<묶음>_<n>.wav: earshot make --n으로 만든 소리(whoosh, swoosh-in, pop, click, rise...)
- data/sfx-config.json (선택): {"seams": "auto"|"none", "extra": [{"at": 12.3, "kind": "click"} 또는 {"scene": "s2", "t": 1.2, "kind": "rise"}],
                                 "vol": {"seam": 0.55, ...}, "map": {"move": "whoosh", ...}}
출력
- data/sfx-cues.json: 배치 목록(시작 시각, 파일, 음량)
- <out>/효과음.wav: 영상 길이, 48kHz 24bit 스테레오, 0초 = 영상 0초
옵션
- --out <폴더>: 기본 output/sfx-<날짜-시각>
- --preview: Studio에서 들어 보도록 index.html에 SFX:BEGIN~END <audio> 블록을 넣는다(렌더 전 --remove 필수)
- --remove: index.html의 SFX 블록만 지우고 끝낸다

규칙 (공식 HyperFrames sound.md): 적게, 화면에 원인이 있는 것만, 같은 소리는 2~3개 번갈아, 정점은 그림보다 1프레임 뒤.
"""
import argparse, glob, io, json, os, re, subprocess, time
from collections import Counter

import numpy as np

SR = 48000
FRAME = 1 / 30
VOL = {"seam": 0.55, "move": 0.3, "pop": 0.32, "click": 0.6, "rise": 0.5, "whoosh": 0.4, "flip": 0.3}
# 배치 종류 → 소리 묶음(앞에서부터 있는 것)
MAP = {"seam-pop": ["swoosh-in", "swoosh", "whoosh"], "seam": ["whoosh"], "move": ["whoosh"],
       "pop": ["pop"], "click": ["click"], "rise": ["rise"], "whoosh": ["whoosh"], "flip": ["swoosh-in", "swoosh", "whoosh"]}


def attrs(tag):
    return dict(re.findall(r'([\w-]+)="([^"]*)"', tag))


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2)


def write_wav(path, buf):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                    "-c:a", "pcm_s24le", path], input=np.ascontiguousarray(buf, dtype="<f4").tobytes(), check=True)


BLOCK_RE = re.compile(r"[ \t]*<!-- SFX:BEGIN.*?<!-- SFX:END -->\r?\n", re.S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--remove", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    ipath = os.path.join(root, "index.html")
    html = io.open(ipath, encoding="utf-8", newline="").read()

    if a.remove:
        html, n = BLOCK_RE.subn("", html)
        io.open(ipath, "w", encoding="utf-8", newline="").write(html)
        print("SFX 블록 제거" if n else "SFX 블록 없음")
        return

    cfg_p = os.path.join(root, "data/sfx-config.json")
    cfg = json.load(io.open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
    vol = {**VOL, **cfg.get("vol", {})}
    cmap = {**MAP, **{k: [v] if isinstance(v, str) else v for k, v in cfg.get("map", {}).items()}}

    total = float(attrs(re.search(r'<div[^>]*id="root"[^>]*>', html).group(0))["data-duration"])
    hosts = {}
    for t in re.findall(r"<div\b[^>]*data-composition-id=[^>]*>", html):
        x = attrs(t)
        if x.get("id") and x["id"] == x.get("data-composition-id") and "data-start" in x and x["id"] != "root":
            hosts[x["id"]] = (float(x["data-start"]), float(x["data-duration"]))
    ev = json.load(io.open(os.path.join(root, "data/motion-events.json"), encoding="utf-8"))["scenes"]
    hits = []  # (정점 시각, 종류)

    # 장면 전환: SEAMS 표가 있으면 그대로, 없으면 맞닿은 장면 경계마다 whoosh
    if "const SEAMS" in html:
        for s_a, s_b, kind in re.findall(r'\["(\w+)", "(\w+)", "(\w+)"\]', html.split("const SEAMS")[1].split("];")[0]):
            if s_a not in hosts or s_b not in hosts: continue
            if kind == "pop": hits.append((hosts[s_b][0] + 0.32, "seam-pop"))
            elif kind in ("push", "swap"): hits.append((sum(hosts[s_a]) - 0.08, "seam"))
    elif cfg.get("seams", "auto") == "auto":
        order = sorted(hosts.values())
        for (s1, d1), (s2, _) in zip(order, order[1:]):
            if abs(s1 + d1 - s2) < 0.05: hits.append((s2 - 0.05, "seam"))

    # 장면 안 움직임
    for sid, s in ev.items():
        if sid not in hosts: continue
        start, dur = hosts[sid]
        for e in s["ev"]:
            t = e["t"]
            if t >= dur: continue
            k = e["kind"]
            if k == "move" and e.get("dur", 0.8) >= 0.6: hits.append((start + t + e.get("dur", 0.8) / 2, "move"))
            elif k == "enter:pop": hits.append((start + t + 0.06, "pop"))
            elif k == "enter:zoom": hits.append((start + t + 0.12, "pop"))
            elif k == "cameo:flip": hits.append((start + t + 0.14, "flip"))  # 자캐 포즈 전환(옆면이 되는 순간)
            elif k == "cameo:pop": hits.append((start + t + 0.1, "pop"))

    # 손으로 지정한 것(클릭, 섬광 등)
    for x in cfg.get("extra", []):
        at = x["at"] if "at" in x else hosts[x["scene"]][0] + x["t"]
        hits.append((at, x["kind"]))

    # 소리 있는 영상(방송 클립 등)이 나오는 동안은 뺀다
    clips = []
    for t in re.findall(r"<video\b[^>]*>", html):
        x = attrs(t)
        if x.get("data-has-audio") == "true" and float(x.get("data-volume", 1)) > 0:
            clips.append((float(x["data-start"]), float(x["data-duration"])))
    hits = [h for h in hits if not any(s - 0.2 <= h[0] < s + d + 0.05 for s, d in clips) and 0 <= h[0] < total]

    # 같은 종류가 0.3초 안에 겹치면 하나만, 전환 근처(0.35초)의 재배치 whoosh는 뺀다
    hits.sort()
    kept = []
    for h in hits:
        if any(abs(h[0] - k[0]) < 0.3 and h[1] == k[1] for k in kept): continue
        if h[1] == "move" and any(abs(h[0] - k[0]) < 0.35 and k[1].startswith("seam") for k in kept): continue
        kept.append(h)

    # 소리 파일: assets/sfx/<묶음>_<n>.wav 또는 <묶음>.wav, 정점은 파일에서 잰다
    sfx_dir = os.path.join(root, "assets/sfx")
    takes, cache = {}, {}
    for cat, groups in cmap.items():
        for g in groups:
            files = sorted(glob.glob(os.path.join(sfx_dir, f"{g}_*.wav"))) or sorted(glob.glob(os.path.join(sfx_dir, f"{g}.wav")))
            if files: takes[cat] = files; break
    missing = sorted({k for _, k in kept if k not in takes})
    if missing: print("소리 파일 없음(건너뜀):", missing)
    rot, cues = {}, []
    n = int(round(total * SR))
    buf = np.zeros((n, 2), dtype=np.float32)
    for peak_t, cat in kept:
        if cat not in takes: continue
        i = rot.get(cat, 0); rot[cat] = i + 1
        f = takes[cat][i % len(takes[cat])]
        if f not in cache:
            s = decode(f)
            cache[f] = (s, int(np.argmax(np.abs(s).sum(axis=1))) / SR)
        s, pk = cache[f]
        st = max(0.0, peak_t - pk + FRAME)
        v = vol.get(cat.split("-")[0], vol.get(cat, 0.4))
        i0 = int(round(st * SR)); k = min(len(s), n - i0)
        buf[i0:i0 + k] += s[:k] * v
        cues.append({"start": round(st, 3), "dur": round(len(s) / SR, 3), "file": os.path.relpath(f, root).replace("\\", "/"),
                     "volume": v, "kind": cat})

    json.dump(cues, io.open(os.path.join(root, "data/sfx-cues.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out = a.out or os.path.join(root, "output", "sfx-" + time.strftime("%Y%m%d-%H%M"))
    os.makedirs(out, exist_ok=True)
    write_wav(os.path.join(out, "효과음.wav"), buf)
    print(len(cues), "sfx", dict(Counter(c["kind"] for c in cues)), "peak", round(float(np.abs(buf).max()), 3), "->", os.path.join(out, "효과음.wav"))

    has_block = "<!-- SFX:BEGIN" in html
    if a.preview:
        tags, lanes = [], []
        for j, c in enumerate(cues):
            lane = next((x for x, e in enumerate(lanes) if e <= c["start"]), None)
            if lane is None: lanes.append(0); lane = len(lanes) - 1
            lanes[lane] = c["start"] + c["dur"]
            tags.append(f'      <audio id="sfx-{j:03d}" class="clip" src="{c["file"]}" data-start="{c["start"]:.3f}" '
                        f'data-duration="{c["dur"]:.3f}" data-track-index="{40 + lane}" data-volume="{c["volume"]}"></audio>')
        nl = "\r\n" if "\r\n" in html else "\n"
        block = nl.join(["      <!-- SFX:BEGIN 미리듣기 전용. 렌더 전에 build-sfx.py --remove -->", *tags, "      <!-- SFX:END -->"]) + nl
        if has_block:
            html, k = BLOCK_RE.subn(lambda m: block, html)
            assert k == 1
        else:
            m = re.search(r'<div[^>]*id="root"[^>]*>\r?\n', html)
            html = html[:m.end()] + block + html[m.end():]
        io.open(ipath, "w", encoding="utf-8", newline="").write(html)
        print("index.html에 미리듣기 블록을 넣음. 렌더 전에 --remove")
    elif has_block:
        print("경고: index.html에 SFX 블록이 남아 있어 렌더에 효과음이 섞인다. 분리하려면 --remove")


if __name__ == "__main__":
    main()
