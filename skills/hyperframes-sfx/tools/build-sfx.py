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
- --tracks를 주면 소리를 하나씩 지울 수 있게 나눠서도 낸다
  - <out>/효과음 (트랙 분리).xml: Premiere로 가져오는 시퀀스. 소리마다 클립 하나, 겹치는 소리는 다른 트랙
  - <out>/클립/NNN_종류.wav: 그 시퀀스가 쓰는 소리들(음량 적용됨),  <out>/트랙/*.wav: 트랙마다 영상 길이 WAV
옵션
- --out <폴더>: 기본 output/sfx-<날짜-시각>
- --preview: Studio에서 들어 보도록 index.html에 SFX:BEGIN~END <audio> 블록을 넣는다(렌더 전 --remove 필수)
- --remove: index.html의 SFX 블록만 지우고 끝낸다
- --from-studio: 배치를 새로 하지 않고, Studio에서 지우거나 옮긴 뒤의 SFX 블록 그대로 다시 뽑는다
설정 추가 (data/sfx-config.json)
- "auto": false면 움직임 기록을 읽지 않고 extra만 놓는다.  extra의 kind가 표에 없으면 같은 이름의 소리 묶음을 쓴다(겹쳐 쌓아도 지우지 않음)
- "groups": {"충격": ["boom", ...], ...} 트랙을 갈래로 나눈다. 갈래 안에서 겹치면 트랙이 하나 더 생긴다

규칙 (공식 HyperFrames sound.md): 적게, 화면에 원인이 있는 것만, 같은 소리는 2~3개 번갈아, 정점은 그림보다 1프레임 뒤.
"""
import argparse, glob, io, json, os, re, subprocess, time
from urllib.parse import quote
from xml.sax.saxutils import escape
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


def lay_tracks(cues, groups):
    """겹치는 소리는 서로 다른 트랙으로. cue마다 lane(0부터)을 적고 트랙 이름 목록을 돌려준다."""
    of = {k: g for g, ks in (groups or {}).items() for k in ks}
    ends, names = {}, []
    for g in [*(groups or {}), "효과음"]:
        lanes = []
        for c in cues:
            if of.get(c["kind"], "효과음") != g: continue
            k = next((i for i, e in enumerate(lanes) if e <= c["start"]), None)
            if k is None: lanes.append(0); k = len(lanes) - 1
            lanes[k] = c["start"] + c["dur"] + 0.02
            c["lane"] = (g, k)
        names += [(g, k) for k in range(len(lanes))]
    for c in cues: c["lane"] = names.index(c["lane"])
    return [f"{g} {k + 1}" if sum(x == g for x, _ in names) > 1 else g for g, k in names]


def write_tracks(out, cues, names, sound, total, size=(1920, 1080), fps=60):
    """트랙별 WAV, 소리 하나씩의 WAV, Premiere용 XML(FCP7 xmeml)."""
    n = int(round(total * SR))
    os.makedirs(os.path.join(out, "트랙"), exist_ok=True); os.makedirs(os.path.join(out, "클립"), exist_ok=True)
    rows = [[] for _ in names]
    bufs = [np.zeros((n, 2), dtype=np.float32) for _ in names]
    for j, c in enumerate(cues):
        s = sound(c["file"]) * c["volume"]
        i0 = int(round(c["start"] * SR)); k = min(len(s), n - i0)
        bufs[c["lane"]][i0:i0 + k] += s[:k]
        f0 = int(c["start"] * fps + 1e-6)  # 프레임에 맞추고 남는 틈은 앞을 무음으로 채워 시각을 지킨다
        pad = i0 - f0 * SR // fps
        body = np.vstack([np.zeros((pad, 2), dtype=np.float32), s[:k]])
        frames = -(-len(body) * fps // SR)
        body = np.vstack([body, np.zeros((frames * SR // fps - len(body), 2), dtype=np.float32)])
        name = f"{c['id'][4:7]}_{c['kind']}.wav"
        write_wav(os.path.join(out, "클립", name), body)
        rows[c["lane"]].append((j, name, f0, frames))
    for name, b, k in zip(names, bufs, range(99)):
        write_wav(os.path.join(out, "트랙", f"{k + 1:02d} {name}.wav"), b)
    rate = f"<rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>"
    fmt = "<samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics>"
    body = []
    for t, row in enumerate(rows):
        for ch in (1, 2):
            body.append(f'<track TL.SQTrackShy="0" premiereTrackType="Stereo" currentExplodedTrackIndex="{ch - 1}" totalExplodedTrackCount="2">')
            for x, (j, name, f0, frames) in enumerate(row):
                url = "file://localhost/" + quote(os.path.abspath(os.path.join(out, "클립", name)).replace("\\", "/"))
                file = (f'<file id="f{j}"/>' if ch == 2 else
                        f'<file id="f{j}"><name>{escape(name)}</name><pathurl>{url}</pathurl>{rate}<duration>{frames}</duration>'
                        f'<media><audio>{fmt}<channelcount>2</channelcount></audio></media></file>')
                links = "".join(f'<link><linkclipref>c{j}-{q}</linkclipref><mediatype>audio</mediatype><trackindex>{2 * t + q}</trackindex>'
                                f'<clipindex>{x + 1}</clipindex><groupindex>1</groupindex></link>' for q in (1, 2))
                body.append(f'<clipitem id="c{j}-{ch}" premiereChannelType="stereo"><masterclipid>m{j}</masterclipid><name>{escape(name[:-4])}</name><enabled>TRUE</enabled>'
                            f'<duration>{frames}</duration>{rate}<start>{f0}</start><end>{f0 + frames}</end><in>0</in><out>{frames}</out>{file}'
                            f'<sourcetrack><mediatype>audio</mediatype><trackindex>{ch}</trackindex></sourcetrack>{links}</clipitem>')
            body.append(f"<enabled>TRUE</enabled><locked>FALSE</locked><outputchannelindex>{ch}</outputchannelindex></track>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="sfx"><name>효과음 (트랙 분리)</name>'
           f'<duration>{int(round(total * fps))}</duration>{rate}<media><video><format><samplecharacteristics>{rate}<width>{size[0]}</width><height>{size[1]}</height>'
           '<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format><track/></video>'
           f'<audio><numOutputChannels>2</numOutputChannels><format>{fmt}</format>\n' + "\n".join(body) + '\n</audio></media>'
           f'<timecode>{rate}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode></sequence></xmeml>\n')
    io.open(os.path.join(out, "효과음 (트랙 분리).xml"), "w", encoding="utf-8").write(xml)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--tracks", action="store_true")
    ap.add_argument("--from-studio", action="store_true")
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

    stage = attrs(re.search(r'<div[^>]*id="root"[^>]*>', html).group(0))
    total, size = float(stage["data-duration"]), (stage.get("data-width", "1920"), stage.get("data-height", "1080"))
    hosts = {}
    for t in re.findall(r"<div\b[^>]*data-composition-id=[^>]*>", html):
        x = attrs(t)
        if x.get("id") and x["id"] == x.get("data-composition-id") and "data-start" in x and x["id"] != "root":
            hosts[x["id"]] = (float(x["data-start"]), float(x["data-duration"]))
    ev = json.load(io.open(os.path.join(root, "data/motion-events.json"), encoding="utf-8"))["scenes"] if cfg.get("auto", True) else {}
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

    # 손으로 지정한 것(클릭, 섬광 등). 일부러 겹쳐 쌓기도 하므로 아래에서 중복으로 지우지 않는다
    extra = [(x["at"] if "at" in x else hosts[x["scene"]][0] + x["t"], x["kind"], x.get("why", "")) for x in cfg.get("extra", [])]
    for _, k, _ in extra: cmap.setdefault(k, [k])

    # 소리 있는 영상(방송 클립 등)이 나오는 동안은 뺀다
    clips = []
    for t in re.findall(r"<video\b[^>]*>", html):
        x = attrs(t)
        if x.get("data-has-audio") == "true" and float(x.get("data-volume", 1)) > 0:
            clips.append((float(x["data-start"]), float(x["data-duration"])))
    heard = lambda h: not any(s - 0.2 <= h[0] < s + d + 0.05 for s, d in clips) and 0 <= h[0] < total
    hits = [h for h in hits if heard(h)]

    # 같은 종류가 0.3초 안에 겹치면 하나만, 전환 근처(0.35초)의 재배치 whoosh는 뺀다
    hits.sort()
    kept = []
    for h in hits:
        if any(abs(h[0] - k[0]) < 0.3 and h[1] == k[1] for k in kept): continue
        if h[1] == "move" and any(abs(h[0] - k[0]) < 0.35 and k[1].startswith("seam") for k in kept): continue
        kept.append(h)
    kept = sorted([(*h, "") for h in kept] + [h for h in extra if heard(h)])

    # 소리 파일: assets/sfx/<묶음>_<n>.wav 또는 <묶음>.wav, 정점은 파일에서 잰다
    sfx_dir = os.path.join(root, "assets/sfx")
    takes, cache = {}, {}
    for cat, groups in cmap.items():
        for g in groups:
            files = sorted(glob.glob(os.path.join(sfx_dir, f"{g}_*.wav"))) or sorted(glob.glob(os.path.join(sfx_dir, f"{g}.wav")))
            if files: takes[cat] = files; break
    missing = sorted({k for _, k, _ in kept if k not in takes})
    if missing: print("소리 파일 없음(건너뜀):", missing)
    def sound(f):
        if f not in cache:
            x = decode(os.path.join(root, f))
            cache[f] = (x, int(np.argmax(np.abs(x).sum(axis=1))) / SR)
        return cache[f][0]

    rot, cues = {}, []
    if a.from_studio:
        old = {c["id"]: c for c in json.load(io.open(os.path.join(root, "data/sfx-cues.json"), encoding="utf-8"))}
        for t in re.findall(r'<audio\b[^>]*>', (BLOCK_RE.search(html) or [""])[0]):
            x = attrs(t)
            c = dict(old.get(x["id"], {"kind": x["id"].split("-", 2)[-1], "why": ""}), id=x["id"], start=float(x["data-start"]), file=x["src"], volume=float(x.get("data-volume", 1)))
            c["dur"] = round(len(sound(c["file"])) / SR, 3)
            cues.append(c)
        cues.sort(key=lambda c: c["start"])
        print(f"Studio에 남은 효과음 {len(cues)}개 (처음 {len(old)}개)")
    else:
        for peak_t, cat, why in kept:
            if cat not in takes: continue
            i = rot.get(cat, 0); rot[cat] = i + 1
            f = os.path.relpath(takes[cat][i % len(takes[cat])], root).replace("\\", "/")
            s = sound(f)
            st = max(0.0, peak_t - cache[f][1] + FRAME)
            v = vol.get(cat.split("-")[0] if cat.startswith("seam") else cat, vol.get(cat.split("-")[0], 0.4))
            cues.append({"start": round(st, 3), "dur": round(len(s) / SR, 3), "file": f, "volume": v, "kind": cat, "why": why})
        cues.sort(key=lambda c: c["start"])
        for j, c in enumerate(cues): c["id"] = f"sfx-{j + 1:03d}-{c['kind']}"
    names = lay_tracks(cues, cfg.get("groups"))
    n = int(round(total * SR))
    buf = np.zeros((n, 2), dtype=np.float32)
    for c in cues:
        s = sound(c["file"])
        i0 = int(round(c["start"] * SR)); k = min(len(s), n - i0)
        buf[i0:i0 + k] += s[:k] * c["volume"]

    if not a.from_studio:
        json.dump(cues, io.open(os.path.join(root, "data/sfx-cues.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out = a.out or os.path.join(root, "output", "sfx-" + time.strftime("%Y%m%d-%H%M"))
    os.makedirs(out, exist_ok=True)
    write_wav(os.path.join(out, "효과음.wav"), buf)
    print(len(cues), "sfx", dict(Counter(c["kind"] for c in cues)), "peak", round(float(np.abs(buf).max()), 3), "->", os.path.join(out, "효과음.wav"))

    if a.tracks:
        write_tracks(out, cues, names, sound, total, size)
        print("트랙", len(names), names)

    has_block = "<!-- SFX:BEGIN" in html
    if a.preview:
        tags = [f'      <audio id="{c["id"]}" class="clip" src="{c["file"]}" data-start="{c["start"]:.3f}" '
                f'data-duration="{c["dur"]:.3f}" data-track-index="{40 + c["lane"]}" data-volume="{c["volume"]}"></audio>' for c in cues]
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
