"""Premiere용으로 더빙과 자막(SRT)을 영상 시각(index.html 루트 기준)에 맞춰 따로 뽑는다. 효과음은 build-sfx.py.

- 더빙: index.html의 narration* <audio> 배치대로 원본 녹음 WAV를 잘라 영상 길이 WAV 한 개에 놓는다(소리 손대지 않음).
- 자막: 원본 SRT의 각 줄을 그 줄이 들어 있는 내레이션 토막의 시각으로 옮긴다.
Studio에서 타이밍을 바꿨으면 다시 돌리면 된다.

사용: python export-stems.py <프로젝트 폴더> <원본 녹음.wav> <원본.srt> <출력 폴더>
"""
import io, os, re, subprocess, sys

import numpy as np

SR = 48000


def attrs(tag):
    return dict(re.findall(r'([\w-]+)="([^"]*)"', tag))


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2)


def write_wav(path, buf):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                    "-c:a", "pcm_s24le", path], input=np.ascontiguousarray(buf, dtype="<f4").tobytes(), check=True)


def ts(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def parse_ts(t):
    h, m, rest = t.split(":"); s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def main(root, wav, srt, out):
    os.makedirs(out, exist_ok=True)
    html = io.open(os.path.join(root, "index.html"), encoding="utf-8").read()
    total = float(attrs(re.search(r'<div[^>]*id="root"[^>]*>', html).group(0))["data-duration"])
    n = int(round(total * SR))
    tags = [attrs(t) for t in re.findall(r"<audio\b[^>]*>", html)]
    nar = sorted((a for a in tags if a["id"].startswith("narration")), key=lambda a: float(a["data-start"]))

    # 더빙
    src = decode(wav)
    buf = np.zeros((n, 2), dtype=np.float32)
    segs = []
    for a in nar:
        st, ms, d = float(a["data-start"]), float(a.get("data-media-start", 0)), float(a["data-duration"])
        vol = float(a.get("data-volume", 1))
        i0, j0, k = int(round(st * SR)), int(round(ms * SR)), int(round(d * SR))
        k = min(k, len(src) - j0, n - i0)
        buf[i0:i0 + k] += src[j0:j0 + k] * vol
        segs.append((st, ms, d))
    write_wav(os.path.join(out, "더빙.wav"), buf)
    print("더빙", len(segs), "토막, peak", float(np.abs(buf).max()))

    # 자막
    blocks = re.split(r"\r?\n\r?\n", io.open(srt, encoding="utf-8-sig").read().strip())
    lines, warn = [], []
    for b in blocks:
        rows = b.splitlines()
        a_, b_ = [parse_ts(x.strip()) for x in rows[1].split("-->")]
        seg = next((s for s in segs if s[1] - 1e-6 <= a_ < s[1] + s[2]), None)
        if seg is None: warn.append(rows[0]); continue
        st, ms, d = seg
        end = min(b_, ms + d)
        if end < b_ - 1e-3: warn.append(f"{rows[0]} 끝 잘림 {b_ - end:.3f}s")
        lines.append((st + a_ - ms, st + end - ms, rows[2:]))
    with io.open(os.path.join(out, "자막.srt"), "w", encoding="utf-8", newline="\r\n") as f:
        for i, (a_, b_, txt) in enumerate(lines, 1):
            f.write(f"{i}\n{ts(a_)} --> {ts(b_)}\n" + "\n".join(txt) + "\n\n")
    print("자막", len(lines), "줄, 경고", warn)


if __name__ == "__main__":
    main(*sys.argv[1:5])
