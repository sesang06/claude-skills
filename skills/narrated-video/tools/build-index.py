"""모션 캔버스 영상 위에 게임 영상을 크로스 디졸브로 얹고 내레이션을 까는 index.html을 쓴다. 세로와 가로 모두.
  python build-index.py <프로젝트> [--force]
마지막으로 쓴 것과 지금 index.html이 다르면(Studio나 앱에서 고침) 멈춘다. --force는 그 고침을 버린다.
"""
import os, re, sys
from film import Film, probe
F = Film(sys.argv[1]); W, H = F.size; FADE = F.fade
index, last = F.path("index.html"), F.path("data", "index-built.html")
plain = lambda f: re.sub(r'\s+data-hf-id="[^"]*"', "", open(f, encoding="utf-8").read()).split()
if os.path.exists(index) and "--force" not in sys.argv and not (os.path.exists(last) and plain(index) == plain(last)):
    sys.exit("index.html이 이 도구가 마지막에 쓴 것과 다르다. 사용자가 고친 것인지 확인하고, 새 프로젝트의 빈 index.html이면 --force")
frames = lambda f: int(probe(f)["streams"][0]["nb_frames"])
mc, at = [], 0
for k, n in enumerate(F.scenes):
    f = f"assets/mc/mc-{n}.mp4"; m = frames(F.path(f))
    mc.append(f'      <video id="mc-{n}" class="clip mc" src="{f}" muted playsinline data-start="{at / F.fps:.4f}" data-duration="{m / F.fps:.4f}" data-track-index="1"></video>')
    if abs(at / F.fps - F.scenes[n]["start"]) > .05: print(f"경고: {n}이 시간표보다 {at / F.fps - F.scenes[n]['start']:+.3f}초")
    at += m
foot, cues = [], []
for k, (n, a, b) in enumerate(F.show):
    s, d = F.clip[n], float(probe(F.path("assets", "clips", n + ".mp4"))["format"]["duration"])
    if d < b - s - .02: print(f"경고: {n} 영상이 {b - s - d:.2f}초 모자란다. 끝에서 비어 보인다")
    foot.append(f'      <div class="foot" id="{n}"><video id="{n}-v" class="clip" src="assets/clips/{n}.mp4" muted playsinline data-start="{s:.3f}" data-duration="{b - s:.3f}" data-track-index="{2 + k % 2}"></video></div>')
    nxt = F.show[k + 1][1] if k + 1 < len(F.show) else None
    # 바로 다음 영상이 위에 겹쳐 나타나면 사라지지 않고, 모션 캔버스로 넘어갈 때만 옅어진다
    cues.append((n, None if a == 0 else s, None if b in (nxt, F.end) else b - FADE))
if at / F.fps < F.end - .02 and not any(a <= at / F.fps and b >= F.end for _, a, b in F.show):
    print(f"경고: {at / F.fps:.2f}초부터 {F.end}초까지 화면이 비어 있다")
rows = "\n".join(f'        "{n}": {{ show: {"null" if i is None else f"{i:.3f}"}, hide: {"null" if o is None else f"{o:.3f}"} }},' for n, i, o in cues)
top, bottom = F.band or (0, H)
note = "      /* 제목과 자막 자리는 비워 둔다 */\n" if F.band else ""
html = f'''<!doctype html>
<html lang="ko" data-resolution="{"portrait" if H > W else "landscape"}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000000; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #000000; }}
      .mc {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 1; }}
{note}      .foot {{ position: absolute; left: 0; top: {top}px; width: {W}px; height: {bottom - top}px; overflow: hidden; z-index: 2; }}
      .foot video {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{F.end:.3f}" data-width="{W}" data-height="{H}" data-fps="{F.fps}">
{chr(10).join(mc + foot)}
      <audio id="narration" src="assets/audio/narration.wav" data-start="0" data-duration="{int(F.timing.LENGTH * 1000) / 1000:.3f}" data-track-index="5"></audio>
    </div>
    <script>
      // 게임 영상이 나타나고 사라지는 시각 (초). null이면 그대로 이어진다.
      const CUES = {{
{rows}
      }};
      const FADE = {FADE};
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      for (const [id, cue] of Object.entries(CUES)) {{
        if (cue.show !== null) {{
          tl.addLabel(id, cue.show);
          tl.fromTo("#" + id, {{ opacity: 0 }}, {{ opacity: 1, duration: FADE, ease: "sine.inOut" }}, cue.show);
        }}
        if (cue.hide !== null) tl.to("#" + id, {{ opacity: 0, duration: FADE, ease: "sine.inOut" }}, cue.hide);
      }}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
os.makedirs(F.path("data"), exist_ok=True)
for f in (index, last): open(f, "w", encoding="utf-8", newline="\n").write(html)
print(f"{index}\n{W}x{H} {F.fps}fps {F.end}초, 모션 캔버스 {len(mc)}장면 {at / F.fps:.2f}초, 게임 영상 {len(foot)}개")
