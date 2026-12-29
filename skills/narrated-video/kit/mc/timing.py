"""큐 시간표. plan.json의 자리(자막 줄 번호나 대사 첫머리)와 narration.srt에서 모든 시각을 계산한다.
  python timing.py           # 표를 보여 주고, 장면 .meta와 다른 큐를 알려 준다
  python timing.py --write   # src/scenes/<file>.meta를 쓴다. 이미 있는 값과 다르면 멈춘다 (--force면 덮어씀)
자리 쓰는 법: [12, -0.1] = 자막 12번째 줄 시작보다 0.1초 앞, ["대사 첫머리", 0.3] = 그 말이 시작하고 0.3초 뒤, 숫자 하나 = 영상의 초
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "../../src/scenes")
PLAN = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
VOICE = os.path.join(HERE, "narration.wav")
letters = lambda s: re.sub(r"[^0-9A-Za-z가-힣]", "", s)


def lines():
    """[(시작 초, 끝 초, 글)]"""
    out = []
    for b in re.split(r"\n\s*\n", open(os.path.join(HERE, "narration.srt"), encoding="utf-8-sig").read().strip()):
        row = b.splitlines()
        a, z = [int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000 for h, m, s, ms in re.findall(r"(\d+):(\d+):(\d+)[,.](\d+)", row[1])]
        out.append((a, z, " ".join(row[2:])))
    want = PLAN.get("lines")
    assert want in (None, len(out)), f"자막이 {len(out)}줄인데 plan.json은 {want}줄. 줄 번호를 다시 맞춘다"
    return out


LINES = lines()
LENGTH = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE]))
END = LENGTH + PLAN.get("tail", 0)  # 녹음이 끝난 뒤의 여운


def at(k):
    if isinstance(k, (int, float)): return float(k)
    if k == "end": return END
    where, off = k
    if isinstance(where, int): return round(LINES[where - 1][0] + off, 3)
    text, marks = "", []
    for a, z, t in LINES:
        marks.append((len(text), a, z)); text += letters(t)
    p, n = text.find(letters(where)), text.count(letters(where))
    if n != 1: raise SystemExit(f"대사 '{where}'가 자막에 {n}번 나온다. 한 번만 나오게 길게 적는다")
    i = max(i for i, m in enumerate(marks) if m[0] <= p)
    a0, a, z = marks[i]; size = len(letters(LINES[i][2]))
    return round(a + (z - a) * (p - a0) / max(size, 1) + off, 3)


def table():
    """장면 -> {start, end, cues: 이름 -> 영상의 초}"""
    names = list(PLAN["scenes"])
    starts = [at(PLAN["scenes"][n]["start"]) for n in names] + [END]
    out = {}
    for n, a, b in zip(names, starts, starts[1:]):
        cues = {c: at(k) for c, k in PLAN["scenes"][n]["cues"].items()}
        t = [a, *cues.values(), b]
        assert t == sorted(t), (n, "큐 순서가 시간 순서와 다르다", cues)
        out[n] = dict(start=a, end=b, cues=cues)
    return out


def events(s):
    return {**{c: round(t - s["start"], 3) for c, t in s["cues"].items()}, "end": round(s["end"] - s["start"], 3)}


if __name__ == "__main__":
    for n, s in table().items():
        f, ev = os.path.join(SCENES, PLAN["scenes"][n]["file"] + ".meta"), events(s)
        old = {e["name"]: e["targetTime"] for e in json.load(open(f, encoding="utf-8"))["timeEvents"]} if os.path.exists(f) else {}
        diff = {k: (old.get(k), ev.get(k)) for k in {**old, **ev} if k not in old or k not in ev or abs(old[k] - ev[k]) > .002}
        print(n, s["start"], s["end"], len(ev), "큐", f"장면 .meta와 다름 (지금, 새 값): {diff}" if old and diff else "")
        if "--write" in sys.argv and diff:
            if old and "--force" not in sys.argv: raise SystemExit("사용자가 옮긴 큐일 수 있다. 확인한 뒤 --write --force")
            json.dump({"version": 0, "timeEvents": [{"name": k, "targetTime": v} for k, v in ev.items()], "seed": 17}, open(f, "w", encoding="utf-8", newline="\n"), indent=2)
