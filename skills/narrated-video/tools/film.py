"""HyperFrames 프로젝트의 film.json과 모션 캔버스 쪽 시간표(plan 폴더의 timing.py)를 함께 읽는다. 다른 도구와 프로젝트의 tools/sfx.py가 쓴다."""
import json, math, os, re, subprocess, sys


class Film:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.cfg = json.load(open(self.path("film.json"), encoding="utf-8"))
        self.name = self.cfg.get("name") or os.path.basename(self.root)
        self.fade = self.cfg.get("fade", .133)
        sys.path.insert(0, os.path.expanduser(self.cfg["plan"]))
        import timing
        self.timing, self.plan, self.at = timing, timing.PLAN, timing.at
        self.size, self.fps, self.band = self.plan.get("size", [1080, 1920]), self.plan.get("fps", 60), self.plan.get("band")
        self.end = math.ceil(timing.END * 1000 - 1e-6) / 1000
        self.scenes = timing.table()
        self.cue = {c: t for s in self.scenes.values() for c, t in s["cues"].items()}
        self.show = [(n, self.at(a), min(self.at(b), self.end) if b != "end" else self.end) for n, a, b in self.cfg.get("show", [])]
        # 게임 영상이 틀에서 실제로 시작하는 시각: 다 보이는 시각보다 디졸브만큼 앞
        self.clip = {n: max(0, round(a - self.fade, 3)) for n, a, _ in self.show}

    def covered(self, t):
        """그 시각에 모션 캔버스를 덮고 있는 게임 영상의 이름. 없으면 None"""
        return next((n for n, a, b in self.show if a - self.fade / 2 <= t < b - self.fade / 2), None)

    def path(self, *p):
        return os.path.join(self.root, *p)


def probe(f, *entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)
