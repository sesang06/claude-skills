// 흐린 코드 벽, 금색 글씨 테두리, 반짝이를 채운다.
const SRC = [
  '<span class="k">#include</span> <span class="s">&lt;bits/stdc++.h&gt;</span>',
  '<span class="k">using namespace</span> std;',
  '<span class="k">int</span> dp[<span class="n">10001</span>][<span class="n">3</span>];',
  '<span class="c">// 1006 습격자 초라기</span>',
  '<span class="k">int</span> main() {',
  '  ios::sync_with_stdio(<span class="n">0</span>); cin.tie(<span class="n">0</span>);',
  '  <span class="k">int</span> n, w; cin &gt;&gt; n &gt;&gt; w;',
  '  priority_queue&lt;pair&lt;<span class="k">int</span>,<span class="k">int</span>&gt;&gt; pq;',
  '  <span class="k">for</span> (<span class="k">int</span> i = <span class="n">0</span>; i &lt; n; i++) {',
  '    dp[i][<span class="n">0</span>] = min(dp[i][<span class="n">1</span>], dp[i][<span class="n">2</span>]) + <span class="n">1</span>;',
  '    <span class="k">if</span> (a[i] + b[i] &lt;= w) dp[i][<span class="n">0</span>]--;',
  '  }',
  '  vector&lt;<span class="k">int</span>&gt; dist(n, INF); dist[s] = <span class="n">0</span>;',
  '  <span class="k">while</span> (!pq.empty()) {',
  '    <span class="k">auto</span> [d, u] = pq.top(); pq.pop();',
  '    <span class="k">for</span> (<span class="k">auto</span> [v, c] : g[u]) <span class="k">if</span> (dist[v] &gt; d + c) {',
  '      dist[v] = d + c; pq.push({-dist[v], v});',
  '    }',
  '  }',
  '  cout &lt;&lt; dp[n - <span class="n">1</span>][<span class="n">0</span>] &lt;&lt; <span class="s">"\\n"</span>;',
  '  <span class="k">return</span> <span class="n">0</span>;',
  '}',
];
document.querySelectorAll('.code').forEach((el) => {
  const rows = [];
  for (let i = 0; i < 30; i++) rows.push(SRC[i % SRC.length]);
  el.innerHTML = rows.join('\n');
});

document.querySelectorAll('.gold').forEach((el) => {
  const t = el.textContent;
  el.classList.add('gwrap');
  el.innerHTML = `<span class="under">${t}</span><span class="g">${t}</span>`;
});

document.querySelectorAll('[data-sparks]').forEach((el) => {
  let seed = Number(el.dataset.sparks) || 7;
  const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
  for (let i = 0; i < 26; i++) {
    const s = document.createElement('i');
    s.className = 'spark';
    const z = 4 + rnd() * 9;
    Object.assign(s.style, { left: `${rnd() * 1920}px`, top: `${rnd() * 760}px`, width: `${z}px`, height: `${z}px`, opacity: 0.35 + rnd() * 0.6 });
    el.appendChild(s);
  }
});

// 둥근 테두리: 글자 둘레에 그림자를 원형으로 깔아 만든다 (text-stroke는 모서리가 각져 보임)
function ring(color, r) {
  const out = [];
  for (const rr of [r, r * 0.66, r * 0.33]) {
    const steps = Math.max(12, Math.round(rr * 2.4));
    for (let i = 0; i < steps; i++) {
      const a = (2 * Math.PI * i) / steps;
      out.push(`${(Math.cos(a) * rr).toFixed(1)}px ${(Math.sin(a) * rr).toFixed(1)}px 0 ${color}`);
    }
  }
  return out.join(',');
}

// 제목 글씨: SVG 글자로 다시 그린다. 아래부터 돌출(입체), 그림자, 흰 테두리, 테두리, 채움 순서.
// 모양은 제목(또는 조상)의 CSS 변수로 고른다. 기본값은 예전 모양(굵은 검은 테두리 + 흰 테두리).
//   --t-stroke: .22        테두리 두께 (글자 크기 대비)
//   --t-stroke-color: #000
//   --t-rim: normal | wide | none   테두리 바깥 흰 선 (data-rim-wide면 wide)
//   --t-shadow: 0.03 0.05 #000      딱딱한 그림자 (x y 글자 크기 대비, 색)
//   --t-extrude: 8 0.01 0.014 #111  입체 돌출 (겹 수, 한 겹당 x y, 색)
//   --t-skew: -8                    기울임 (도)
//   --t-grad: #fff36b #ff8a00       위에서 아래로 그라데이션 채움
//   --t-fill: #111                  채움 색 (gold/w 기본색 대신)
const NS = 'http://www.w3.org/2000/svg';
let gradId = 0;
function outlined(el, fill) {
  const text = el.textContent;
  const cs = getComputedStyle(el);
  const v = (k, d) => (cs.getPropertyValue(k).trim() || d);
  const fs = parseFloat(el.style.fontSize) || 160;
  const strokeR = parseFloat(v('--t-stroke', '.22'));
  const strokeC = v('--t-stroke-color', '#000');
  const rim = v('--t-rim', el.closest('[data-rim-wide]') ? 'wide' : 'normal');
  const shadow = v('--t-shadow', '').split(/\s+/).filter(Boolean);
  const extrude = v('--t-extrude', '').split(/\s+/).filter(Boolean);
  const skew = parseFloat(v('--t-skew', '0'));
  const grad = v('--t-grad', '').split(/\s+/).filter(Boolean);
  const black = Math.round(fs * strokeR);
  const reach = black / 2 + (rim === 'none' ? 0 : fs * 0.06)
    + Math.max(shadow.length ? fs * Math.hypot(+shadow[0], +shadow[1]) : 0,
      extrude.length ? fs * +extrude[0] * Math.hypot(+extrude[1], +extrude[2]) : 0);
  const pad = Math.ceil(reach) + 16 + Math.ceil(Math.abs(Math.tan(skew * Math.PI / 180)) * fs);
  const svg = document.createElementNS(NS, 'svg');
  svg.classList.add('ttl');
  const g = document.createElementNS(NS, 'g');
  const base = pad + fs * 0.88;
  if (skew) g.setAttribute('transform', `translate(0,${base}) skewX(${skew}) translate(0,${-base})`);
  svg.appendChild(g);
  const mk = (attrs, dx = 0, dy = 0) => {
    const t = document.createElementNS(NS, 'text');
    t.textContent = text;
    Object.entries({ x: pad + dx, y: pad + fs * 0.88 + dy, 'font-family': cs.fontFamily, 'font-weight': cs.fontWeight === '400' ? 1000 : cs.fontWeight, 'font-size': fs, 'letter-spacing': fs * -0.02, 'stroke-linejoin': 'round', ...attrs })
      .forEach(([k, val]) => t.setAttribute(k, val));
    g.appendChild(t);
    return t;
  };
  const filter = rim === 'none' ? null : rim === 'wide' ? 'url(#rimw)' : 'url(#rim)';
  if (extrude.length) {
    const [n, ex, ey, ec] = extrude;
    for (let i = +n; i >= 1; i--) mk({ fill: ec, stroke: ec, 'stroke-width': black }, fs * ex * i, fs * ey * i);
  }
  if (shadow.length) mk({ fill: shadow[2] || '#000', stroke: shadow[2] || '#000', 'stroke-width': black }, fs * shadow[0], fs * shadow[1]);
  if (black > 0) mk({ fill: strokeC, stroke: strokeC, 'stroke-width': black, ...(filter ? { filter } : {}) });
  let paint = v('--t-fill', fill);
  if (grad.length) {
    const id = `tg${gradId++}`;
    const defs = document.createElementNS(NS, 'defs');
    defs.innerHTML = `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">${grad.map((c, i) => `<stop offset="${i / (grad.length - 1)}" stop-color="${c}"/>`).join('')}</linearGradient>`;
    svg.prepend(defs);
    paint = `url(#${id})`;
  }
  const top = mk({ fill: paint });
  el.replaceWith(svg);
  const w = top.getComputedTextLength();
  svg.setAttribute('width', Math.ceil(w + pad * 2));
  svg.setAttribute('height', Math.ceil(fs * 1.12 + pad * 2));
  svg.style.margin = `${-pad}px ${-pad}px`;
}
// 흰 테두리는 검은 테두리를 살짝 부풀려 만든다. 검은 테두리가 메운 좁은 틈에는 흰색이 들어가지 않는다.
document.body.insertAdjacentHTML('beforeend', `<svg width="0" height="0" style="position:absolute"><filter id="rim" x="-10%" y="-20%" width="120%" height="140%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="16" result="d"/>
  <feMorphology in="d" operator="erode" radius="16" result="closed"/>
  <feMorphology in="closed" operator="dilate" radius="6" result="big"/>
  <feFlood flood-color="#fff"/><feComposite in2="big" operator="in" result="white"/>
  <feFlood flood-color="#000"/><feComposite in2="closed" operator="in" result="black"/>
  <feMerge><feMergeNode in="white"/><feMergeNode in="black"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="rimw" x="-20%" y="-40%" width="140%" height="180%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="48" result="d"/>
  <feMorphology in="d" operator="erode" radius="48" result="closed"/>
  <feMorphology in="closed" operator="dilate" radius="6" result="big"/>
  <feFlood flood-color="#fff"/><feComposite in2="big" operator="in" result="white"/>
  <feFlood flood-color="#000"/><feComposite in2="closed" operator="in" result="black"/>
  <feMerge><feMergeNode in="white"/><feMergeNode in="black"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter></svg>`);
document.fonts.ready.then(() => {
  document.querySelectorAll('.title .gwrap').forEach((el) => {
    const fs = el.querySelector('.g').style.fontSize || el.style.fontSize;
    const span = document.createElement('span'); span.textContent = el.querySelector('.g').textContent; span.style.fontSize = fs;
    el.replaceWith(span); outlined(span, '#ffe414');
  });
  document.querySelectorAll('.title .w').forEach((el) => outlined(el, '#ffffff'));
});
