/**
 * HFM: 장면 안 요소의 등장, 퇴장, 재배치, 자캐(cameo) 포즈 전환 (공식 HyperFrames motion.md 규칙을 따름).
 * - 들어올 때: 길게 감속(expo.out), 조금 크게/아래에서 흐린 채로 와서 제자리에 선다.
 * - 나갈 때: 들어올 때보다 40~50% 짧게, 가속(power3.in)해서 떠난다.
 * - 재배치: 이미 있던 요소가 자리를 비켜 주며 같이 움직인다(이징 cubic-bezier(0.8,0,0.2,1)).
 * - 튀어나옴 108%→95%→100%(settle), 누름 90%(press), 카드 부채꼴 펼침(fan).
 * 모두 장면 타임라인 위의 tween이라 시크, 렌더가 같은 결과(결정론). 벽시계나 시드 없는 난수를 쓰지 않는다.
 * 움직일 때마다 tl.__hfm에 기록을 남긴다(hyperframes-sfx가 효과음 자리로 읽음). 화면에는 영향 없음.
 * 주의: CSS에 transform(translate(-50%) 등)이 있는 요소에 x/y를 걸면 가운데 맞춤이 깨진다. 그런 요소는 감싸는 요소에 건다.
 */
window.HFM = (function () {
  const BLUR = (px) => `blur(${px}px)`;
  // 3차 베지어 이징 (CSS cubic-bezier와 같음)
  function bezier(x1, y1, x2, y2) {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const X = (t) => ((ax * t + bx) * t + cx) * t, Y = (t) => ((ay * t + by) * t + cy) * t, dX = (t) => (3 * ax * t + 2 * bx) * t + cx;
    return (p) => {
      if (p <= 0 || p >= 1) return p <= 0 ? 0 : 1;
      let t = p;
      for (let i = 0; i < 8; i++) { const e = X(t) - p, d = dX(t); if (Math.abs(e) < 1e-6 || Math.abs(d) < 1e-6) break; t -= e / d; }
      let lo = 0, hi = 1; if (Math.abs(X(t) - p) > 1e-4) { t = p; for (let i = 0; i < 30; i++) { X(t) < p ? (lo = t) : (hi = t); t = (lo + hi) / 2; } }
      return Y(t);
    };
  }
  // snap: 재배치, 크기 정리용(빠르게 출발해 부드럽게 멈춤). soft: 누름 등 작은 움직임.
  const EASE = { snap: bezier(0.8, 0, 0.2, 1), soft: bezier(0.33, 0, 0.67, 1) };
  EASE.lottie = EASE.snap; // 예전 장면 코드 호환

  function note(tl, at, kind, targets, extra) {
    const t = typeof at === "number" ? at : (tl.labels && tl.labels[at]);
    if (typeof t !== "number") return;
    const n = typeof targets === "string" ? document.querySelectorAll(targets).length : (targets && targets.length != null ? targets.length : 1);
    (tl.__hfm || (tl.__hfm = [])).push(Object.assign({ t, kind, n }, extra || {}));
  }
  const KINDS = {
    rise:  { from: { y: 70, scale: 0.94 }, blur: 12, dur: 0.75, ease: "expo.out" },
    drop:  { from: { y: -70, scale: 0.94 }, blur: 12, dur: 0.75, ease: "expo.out" },
    left:  { from: { x: -140 }, blur: 12, dur: 0.75, ease: "expo.out" },   // 왼쪽에서 들어옴
    right: { from: { x: 140 }, blur: 12, dur: 0.75, ease: "expo.out" },   // 오른쪽에서 들어옴
    pop:   { from: { scale: 0.45 }, blur: 8, dur: 0.6, ease: "power2.out" }, // 크기는 settle()로 108%→95%→100%
    zoom:  { from: { scale: 1.25 }, blur: 14, dur: 0.8, ease: "expo.out" }, // 크게 와서 자리 잡음
  };

  /** 등장. opts: kind, stagger, dur, ease, from(덮어쓸 시작값), to, blur */
  function enter(tl, targets, at, opts) {
    const o = opts || {};
    const k = KINDS[o.kind || "rise"];
    const blur = o.blur != null ? o.blur : k.blur;
    const from = Object.assign({ opacity: 0 }, k.from, o.from || {});
    const to = { opacity: 1, duration: o.dur || k.dur, ease: o.ease || k.ease, stagger: o.stagger || 0 };
    Object.keys(from).forEach((p) => { if (p !== "opacity") to[p] = p === "scale" || p === "scaleX" || p === "scaleY" ? 1 : 0; });
    if (blur) { from.filter = BLUR(blur); to.filter = BLUR(0); }
    if (o.to) Object.assign(to, o.to);
    note(tl, at, "enter:" + (o.kind || "rise"), targets, { dur: to.duration });
    if ((o.kind === "pop") && !o.ease && to.scale === 1 && typeof at === "number") {
      // 튀어나옴: 0 → 108% → 95% → 100%. 크기만 따로, 투명도와 흐림은 넘치지 않게.
      const s0 = from.scale; delete from.scale; delete to.scale;
      tl.fromTo(targets, from, to, at);
      return settle(tl, targets, at, s0, o.stagger || 0);
    }
    return tl.fromTo(targets, from, to, at);
  }

  /** 튀어나옴 크기 곡선: s0 → 1.08 → 0.95 → 1 (0.22 + 0.16 + 0.14초) */
  function settle(tl, targets, at, s0, stagger) {
    tl.fromTo(targets, { scale: s0 }, { scale: 1.08, duration: 0.22, ease: "power2.out", stagger }, at);
    tl.to(targets, { scale: 0.95, duration: 0.16, ease: EASE.snap, stagger }, at + 0.22);
    return tl.to(targets, { scale: 1, duration: 0.14, ease: EASE.snap, stagger }, at + 0.38);
  }

  /** 누름(100% → 90% → 100%). 선택, 클릭, 강조되는 순간에 */
  function press(tl, targets, at) {
    note(tl, at, "press", targets);
    tl.to(targets, { scale: 0.9, duration: 0.1, ease: EASE.soft }, at);
    return tl.to(targets, { scale: 1, duration: 0.3, ease: "back.out(2.5)" }, at + 0.1);
  }

  /**
   * 부채꼴 펼침: 카드들이 묶음 가운데에 살짝 기울어 겹친 채 나타났다가 제자리로 펼쳐진다.
   * 위치는 그 순간의 배치(offsetLeft/Top)로 잰다. opts: tilt(기본 7도), spread(펼침 시간, 기본 0.7), stagger(기본 0.06)
   */
  function fan(tl, targets, at, opts) {
    const o = opts || {};
    const els = typeof targets === "string" ? Array.from(document.querySelectorAll(targets)) : Array.from(targets);
    if (!els.length) return;
    const box = (el) => ({ x: el.offsetLeft + el.offsetWidth / 2, y: el.offsetTop + el.offsetHeight / 2 });
    let C = null;
    const center = () => { if (!C) { const b = els.map(box); C = { x: b.reduce((s, v) => s + v.x, 0) / b.length, y: b.reduce((s, v) => s + v.y, 0) / b.length, b }; } return C; };
    const mid = (els.length - 1) / 2, tilt = o.tilt != null ? o.tilt : 7;
    note(tl, at, "enter:pop", els, { dur: 0.3 });
    tl.fromTo(els, {
      x: (i) => center().x - center().b[i].x + (i - mid) * 18, y: (i) => center().y - center().b[i].y + Math.abs(i - mid) * 10,
      rotation: (i) => (i - mid) * tilt, scale: 0.86, opacity: 0, filter: BLUR(8),
    }, { scale: 1, opacity: 1, filter: BLUR(0), duration: 0.32, ease: "power2.out" }, at);
    note(tl, at + 0.4, "move", els, { dur: o.spread || 0.7 });
    return tl.to(els, { x: 0, y: 0, rotation: 0, duration: o.spread || 0.7, ease: EASE.snap, stagger: o.stagger != null ? o.stagger : 0.06 }, at + 0.4);
  }

  /** 퇴장. opts: dir("up"|"down"|"left"|"right"|"shrink"), stagger, dur */
  function exit(tl, targets, at, opts) {
    const o = opts || {};
    const d = o.dir || "up";
    const v = { opacity: 0, filter: BLUR(o.blur != null ? o.blur : 10), duration: o.dur || 0.35, ease: o.ease || "power3.in", stagger: o.stagger || 0 };
    if (d === "up") v.y = -50; else if (d === "down") v.y = 50;
    else if (d === "left") v.x = -120; else if (d === "right") v.x = 120;
    v.scale = d === "shrink" ? 0.6 : 0.94;
    if (o.to) Object.assign(v, o.to);
    note(tl, at, "exit", targets);
    return tl.to(targets, v, at);
  }

  /** 재배치: 이미 보이는 요소를 새 자리/크기로 옮긴다. vars 예: { x: -300, scale: 0.8 } */
  function move(tl, targets, at, vars, dur) {
    note(tl, at, "move", targets, { dur: dur || 0.8 });
    return tl.to(targets, Object.assign({ duration: dur || 0.8, ease: EASE.snap }, vars), at);
  }

  /** 시작 자리 지정(재배치 전 '처음 자리'). 0초에 set, 나중에 move(..., {x:0, y:0, scale:1})로 원래 CSS 자리로. */
  function stage(tl, targets, vars) { return tl.set(targets, vars, 0); }

  /**
   * 장면 끝 퇴장: 루트의 바로 아래 요소들이 차례로(위→아래 순) 떠난다. 장면 호스트의 전환보다 조금 먼저 시작.
   * opts: targets, skip(선택자 배열), dur(기본 0.3), lead(끝에서 몇 초 전 시작, 기본 0.55), stagger(기본 0.04)
   */
  function outro(tl, rootSel, duration, opts) {
    const o = opts || {};
    const root = document.querySelector(rootSel);
    if (!root) return;
    const skip = (o.skip || []).map((s) => Array.from(root.querySelectorAll(s))).flat();
    const els = (o.targets ? Array.from(root.querySelectorAll(o.targets)) : Array.from(root.children))
      .filter((el) => !skip.includes(el) && el.tagName !== "SCRIPT" && el.tagName !== "STYLE")
      .sort((a, b) => (a.offsetTop - b.offsetTop) || (a.offsetLeft - b.offsetLeft));
    if (!els.length) return;
    const lead = o.lead || 0.55;
    note(tl, duration - lead, "outro", els);
    tl.to(els, { y: "-=46", scale: 0.95, filter: BLUR(10), opacity: 0, duration: o.dur || 0.3, ease: "power3.in",
      stagger: o.stagger || 0.04 }, duration - lead);
  }

  // ---------------------------------------------------------------------------------------------
  // 자캐(cameo): 구석에 상반신으로 들어와, 대사(자막 줄)마다 포즈를 바꾸고, 구간이 끝나면 나간다.
  // 그림은 프로젝트 assets/dev/dev-<포즈>.png (git에 올리지 않음). 포즈를 모두 미리 겹쳐 두고 투명도로 바꾼다(로딩 없음).

  /** 그림이 원래 바라보는 쪽. 그림을 바꾸면 여기만 고친다. */
  const NATIVE = { sit: "right", point: "right", think: "right", smug: "left", no: "left", me: "right" };

  /**
   * 자캐 마크업. 장면 스크립트에서 타임라인을 만들기 전에 넣는다.
   * opts: poses(배열, 기본 NATIVE의 모든 포즈), src(pose => 경로, 기본 assets/dev/dev-<pose>.png),
   *       left/right/bottom/top(px), height(px, 기본 440), width(px, 기본 height*0.95)
   */
  function cameoMarkup(id, opts) {
    const o = opts || {};
    const poses = o.poses || Object.keys(NATIVE);
    const src = o.src || ((p) => `assets/dev/dev-${p}.png`);
    const h = o.height || 440, w = o.width || Math.round(h * 0.95);
    const pos = ["left", "right", "top", "bottom"].filter((k) => o[k] != null).map((k) => `${k}:${o[k]}px`).join(";") || "right:60px;bottom:150px";
    const imgs = poses.map((p) => `<img data-pose="${p}" src="${src(p)}" alt="" style="position:absolute;bottom:0;left:0;right:0;margin:0 auto;height:100%;width:auto;opacity:0">`).join("");
    return `<div id="${id}" class="hf-cameo" style="position:absolute;${pos};width:${w}px;height:${h}px;opacity:0;pointer-events:none;z-index:45">`
      + `<div class="hf-cameo-face" style="position:absolute;inset:0"><div class="hf-cameo-bob" style="position:absolute;inset:0;perspective:900px">`
      + `<div class="hf-cameo-body" style="position:absolute;inset:0;transform-origin:50% 100%">${imgs}</div></div></div></div>`;
  }

  /**
   * 자캐 등장, 포즈 전환, 퇴장.
   * opts: at(등장), end(퇴장 시작), pose(처음 포즈), face("left"|"right", 처음 바라볼 쪽, 기본 그림 그대로),
   *       side("right"|"left", 들어오고 나가는 쪽, 기본 right), enter(등장 종류, 기본 side 쪽에서 미끄러져 들어옴),
   *       bob(숨쉬기 폭 px, 기본 5, 0이면 없음),
   *       beats: [{ at, pose, via: "flip"|"mirror"|"pop"|"hop"|"swap", face }]  (at은 대사 줄 시작 시각, 장면 기준)
   */
  function cameo(tl, sel, opts) {
    const o = opts || {};
    const root = typeof sel === "string" ? document.querySelector(sel) : sel;
    if (!root) return;
    const face = root.querySelector(".hf-cameo-face"), bob = root.querySelector(".hf-cameo-bob"), body = root.querySelector(".hf-cameo-body");
    const img = (p) => root.querySelector(`img[data-pose="${p}"]`);
    const side = o.side || "right";
    const sx = (pose, f) => (f && NATIVE[pose] && f !== NATIVE[pose] ? -1 : 1);
    let pose = o.pose || "sit", dir = o.face || NATIVE[pose] || "right";
    const at = o.at || 0, end = o.end;

    // 처음 상태
    tl.set(root.querySelectorAll("img"), { opacity: 0 }, 0);
    tl.set(img(pose), { opacity: 1 }, 0);
    tl.set(face, { scaleX: sx(pose, dir) }, 0);
    enter(tl, root, at, { kind: o.enter || side });

    // 숨쉬기: 등장 뒤부터 퇴장까지 위아래로 조금씩 (반복 횟수를 계산해 끝에서 제자리)
    const amp = o.bob != null ? o.bob : 5;
    if (amp && end != null && end - at > 2) {
      const half = 1.3, n = Math.max(1, Math.floor((end - at - 0.8) / half));
      tl.fromTo(bob, { y: 0 }, { y: -amp, duration: half, ease: "sine.inOut", yoyo: true, repeat: n % 2 ? n : n - 1 }, at + 0.8);
    }

    const swapTo = (t, next) => { if (next && next !== pose) { tl.set(img(pose), { opacity: 0 }, t); tl.set(img(next), { opacity: 1 }, t); pose = next; } };
    (o.beats || []).slice().sort((a, b) => a.at - b.at).forEach((b) => {
      const t = b.at, via = b.via || "flip", next = b.pose || pose;
      const nextDir = b.face || (via === "mirror" ? (dir === "right" ? "left" : "right") : dir);
      if (via === "flip") {
        note(tl, t, "cameo:flip", root, { dur: 0.34 });
        tl.to(body, { rotationY: 90, duration: 0.14, ease: "power2.in" }, t);
        swapTo(t + 0.14, next);
        tl.set(face, { scaleX: sx(next, nextDir) }, t + 0.14);
        tl.fromTo(body, { rotationY: -90 }, { rotationY: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, t + 0.14);
      } else if (via === "mirror") {
        note(tl, t, "cameo:flip", root, { dur: 0.3 });
        tl.to(face, { scaleX: 0, duration: 0.13, ease: "power2.in" }, t);
        swapTo(t + 0.13, next);
        tl.to(face, { scaleX: sx(next, nextDir), duration: 0.17, ease: "power2.out" }, t + 0.13);
      } else if (via === "pop") {
        note(tl, t, "cameo:pop", root);
        tl.to(body, { scale: 0.9, duration: 0.1, ease: EASE.soft }, t);
        swapTo(t + 0.1, next);
        tl.set(face, { scaleX: sx(next, nextDir) }, t + 0.1);
        tl.to(body, { scale: 1.06, duration: 0.16, ease: "power2.out" }, t + 0.1);
        tl.to(body, { scale: 1, duration: 0.14, ease: EASE.snap }, t + 0.26);
      } else if (via === "hop") {
        note(tl, t, "cameo:pop", root);
        tl.to(body, { y: 22, scaleY: 0.94, duration: 0.11, ease: "power2.in" }, t);
        swapTo(t + 0.11, next);
        tl.set(face, { scaleX: sx(next, nextDir) }, t + 0.11);
        tl.to(body, { y: -26, scaleY: 1.03, duration: 0.17, ease: "power2.out" }, t + 0.11);
        tl.to(body, { y: 0, scaleY: 1, duration: 0.2, ease: "power2.in" }, t + 0.28);
      } else { // swap: 짧은 흐림 교차
        const prev = img(pose);
        if (next !== pose) {
          tl.to(prev, { opacity: 0, filter: BLUR(6), duration: 0.22, ease: "power1.inOut" }, t);
          tl.fromTo(img(next), { opacity: 0, filter: BLUR(6) }, { opacity: 1, filter: BLUR(0), duration: 0.22, ease: "power1.inOut", immediateRender: false }, t);
          tl.set(prev, { filter: BLUR(0) }, t + 0.22);
          pose = next;
        }
        tl.set(face, { scaleX: sx(next, nextDir) }, t + 0.11);
      }
      dir = nextDir;
    });

    if (end != null) exit(tl, root, end, { dir: side, dur: 0.32 });
  }

  // ---------------------------------------------------------------------------------------------
  /**
   * 장면 전환(루트 index.html에서). seams: [["앞 장면 id", "뒤 장면 id", "pop"|"push"|"swap"|"flash"], ...]
   * - pop: 장이 넘어감. 앞 장면이 흐려지며 작아지고, 뒤 장면이 작게 들어와 제자리.
   * - push: 이어지는 단계. 위로 밀려 나가고 아래에서 올라옴.
   * - swap: 짧은 흐림 교차.  - flash: 인트로 끝 섬광 뒤 살짝 크게 와서 자리 잡음(섬광은 인트로 장면이 그린다).
   * 색 셰이더 와이프 전환은 쓰지 않는다(사용자가 모두 지움). hyperframes-sfx가 이 표를 읽어 전환 효과음을 놓는다
   * (그러니 루트 스크립트에 `const SEAMS = [...]` 이름 그대로 둔다).
   * opts: firstContent({장면 id: 첫 내용이 뜨는 장면 기준 초}, 기본 0.3)
   */
  function seams(tl, list, opts) {
    const first = (opts && opts.firstContent) || {};
    const host = (id) => {
      const el = document.getElementById(id);
      const s = parseFloat(el.getAttribute("data-start")) || 0;
      return { el, s, e: s + (parseFloat(el.getAttribute("data-duration")) || 0) };
    };
    list.forEach(([a, b, kind]) => {
      const A = host(a), B = host(b);
      const inAt = Math.max(B.s, B.s + (b in first ? first[b] : 0.3) - 0.1);
      if (kind === "push") {
        tl.to(A.el, { y: -170, filter: BLUR(10), opacity: 0, duration: 0.28, ease: "power3.in" }, A.e - 0.28);
        tl.fromTo(B.el, { y: 150, filter: BLUR(10) }, { y: 0, filter: BLUR(0), duration: 0.55, ease: "power3.out" }, inAt);
      } else if (kind === "pop") {
        tl.to(A.el, { scale: 0.97, filter: BLUR(8), opacity: 0, duration: 0.2, ease: "power2.in" }, A.e - 0.2);
        tl.fromTo(B.el, { scale: 0.88, filter: BLUR(10) }, { scale: 1, filter: BLUR(0), duration: 0.7, ease: "expo.out" }, inAt);
      } else if (kind === "swap") {
        tl.to(A.el, { filter: BLUR(8), opacity: 0, duration: 0.18, ease: "power2.in" }, A.e - 0.18);
        tl.fromTo(B.el, { filter: BLUR(8) }, { filter: BLUR(0), duration: 0.25, ease: "power2.out" }, inAt);
      } else if (kind === "flash") {
        tl.fromTo(B.el, { scale: 1.06, filter: BLUR(8) }, { scale: 1, filter: BLUR(0), duration: 0.8, ease: "expo.out" }, inAt);
      }
    });
  }

  return { enter, exit, move, stage, outro, settle, press, fan, cameo, cameoMarkup, seams, bezier, EASE, KINDS, NATIVE };
})();
