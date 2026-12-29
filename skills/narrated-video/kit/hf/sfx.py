"""효과음 자리를 정해 data/sfx-config.json에 쓴다. 화면에서 실제로 부딪히거나 움직이는 순간에만 놓는다.
  python tools/sfx.py   ->   build-sfx.py . --tracks --out output/sfx-<날짜>
at = 소리의 정점(그림에서 닿는 순간). 큐는 움직임의 시작이라 닿을 때까지의 시간을 더한다.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/narrated-video/tools"))
from film import Film
F = Film(ROOT)
out = []


def add(at, kinds, why):
    """kinds: "car+glass"처럼 겹쳐 쌓을 수 있다"""
    out.extend(dict(at=round(at, 3), kind=k, why=why) for k in kinds.split("+"))


def cue(name, dt, kinds, why, count=1, gap=0):
    """모션 캔버스의 움직임. 게임 영상이 덮고 있어 안 보이는 순간이면 넣지 않는다"""
    for i in range(count):
        at = F.cue[name] + dt + i * gap
        if F.covered(at): print(f"뺌: {at:.2f} {kinds} ({why}) - {F.covered(at)} 영상에 가려져 있다")
        else: add(at, kinds, why)


def clip(name, dt, kinds, why):
    """게임 영상 속 움직임. dt는 그 영상 파일의 초"""
    add(F.clip[name] + dt, kinds, why)


# ---- 이 영상의 자리표 (보기) ----
# clip("hook-jelly", .33, "thud", "누름틀에 눌림")
# cue("dent-push-go", .75, "car+glass", "기둥에 부딪힘")
# cue("jelly-points", .1, "tick", "점", 12, .095)

# 목소리(-16dB 안팎)를 가리지 않는 값. check-film.py sound로 다시 잰다
VOL = {"boom-big": .3, "boom": .3, "boom-far": .28, "rock": .32, "rubble": .22, "glass": .24, "glass-small": .19, "wood": .3, "twig": .26, "thud": .21, "gun": .22,
       "crack": .28, "puff": .2, "whoosh": .2, "whoosh-big": .24, "swing": .22, "stretch": .2, "pop": .26, "tick": .16, "blip": .2, "paper": .28, "draw": .2, "snap": .22,
       "metal": .2, "car": .28, "water": .2, "splash": .26, "sizzle": .22, "leaf": .26, "snow": .23, "grass": .28, "boing": .2, "shutter": .24, "drawer": .24, "cut": .26, "rise": .16}
GROUPS = {"충격": ["boom-big", "boom", "boom-far", "thud", "gun", "car", "deep"], "깨짐": ["rock", "glass", "glass-small", "wood", "crack", "twig", "metal", "cut"],
          "잔해와 물질": ["rubble", "puff", "water", "splash", "sizzle", "leaf", "snow", "grass"],
          "움직임": ["whoosh", "whoosh-big", "swing", "draw", "boing", "stretch", "drawer", "rise"], "작은 소리": ["pop", "tick", "blip", "paper", "snap", "shutter", "drop"]}
used = {x["kind"] for x in out}
assert used <= set(VOL), used - set(VOL)
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(dict(seams="none", auto=False, vol=VOL, groups=GROUPS, extra=sorted(out, key=lambda x: x["at"])), open(os.path.join(ROOT, "data/sfx-config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "개", sorted(used))
