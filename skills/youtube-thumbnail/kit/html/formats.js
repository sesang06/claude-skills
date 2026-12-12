// 썸네일 15가지 형식. buildFormats(topic, cardSvg) → { '01-impossible': '<html 조각>', ... }
// 형식은 references/thumbnail-formats-15-*.jpg (The Retention Lab, 15 Thumbnail Formats)를 따른다.
// 남의 사진 대신 자캐(assets/dev-*.png)와 직접 그린 도형, 인포그래픽만 쓴다.
// 편집기(editor.html)가 이 조각을 .t 안에 넣고, 사용자가 옮긴 위치는 topic.edits에 저장된다.

export function buildFormats(T, cardSvg) {
  const [a, b, c] = T.bg || ['#1d4a8a', '#0b1a3a', '#050b1a'];
  const bg = (at = '50% 40%', extra = '') =>
    `<div class="shade" style="${extra}background:radial-gradient(ellipse at ${at},${a} 0%,${b} 50%,${c} 100%)"></div>`;
  const title = (style, inner) => `<div class="title" data-rim-wide style="${style}">${inner}</div>`;
  const gold = (text, size) => `<span class="gold" style="font-size:${size}px">${text}</span>`;
  const white = (text, size) => `<span class="w" style="font-size:${size}px">${text}</span>`;
  const chip = (name, color, size = 64, extra = '') => {
    const fg = ['#f0c419', '#ffe414', '#f7df1e'].includes(color.toLowerCase()) ? '#1a1a1a' : '#fff';
    return `<span class="chip" style="background:${color};color:${fg};font-size:${size}px;${extra}">${name}</span>`;
  };
  const box = (style, inner) => `<div class="box" style="position:absolute;${style}">${inner}</div>`;
  const dev = (pose, style, { flip = false, sil = false } = {}) =>
    `<img class="dev${sil ? ' sil' : ''}" src="assets/dev-${pose}.png" style="${flip ? 'transform:scaleX(-1);' : ''}${style}">`;
  const card = (style) => `<div class="card" style="${style}">${cardSvg}</div>`;
  const ov = (inner) => `<svg class="ov" viewBox="0 0 1920 1080">${inner}</svg>`;

  const TS = T.title_size || 200;
  const items = T.items;
  const pick = items[T.pick || 0];
  const [L, R] = [T.left, T.right];
  const q = T.question.split(' ');
  const F = {};

  // 01 Impossible: 말이 안 되는 궤적을 노란 화살표로, 놀란 얼굴
  F['01-impossible'] = bg('30% 40%') + card('left:90px;top:80px;width:1000px;height:556px;transform:rotate(-3deg)') +
    ov('<path d="M180 560 C 420 220, 760 760, 980 260 S 1200 200, 1180 420" fill="none" stroke="#ffe414" stroke-width="22" stroke-linecap="round"/><path d="M1150 380 l40 70 l40 -70" fill="none" stroke="#ffe414" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>') +
    dev('no', 'right:20px;bottom:-40px;height:980px') +
    title('bottom:50px;left:60px;right:auto;text-align:left', gold(T.title, TS - 20));

  // 02 Proximity: 큰 것이 작은 것 바로 위에 닿기 직전
  F['02-proximity'] = '<div class="shade" style="background:linear-gradient(180deg,#e9e6df 0%,#cfcac0 100%)"></div>' +
    '<div class="shade" style="top:860px;background:linear-gradient(180deg,#bdb7ab,#a9a294)"></div>' +
    card('left:360px;top:-50px;width:1200px;height:667px;transform:rotate(2deg);border-width:10px') +
    box('left:0;right:0;top:640px;text-align:center', chip(pick[0], pick[1], 150)) +
    dev('me', 'right:-40px;bottom:-60px;height:720px');

  // 03 Lead text + emphasis: 제목 한 줄이 주인공, 한 단어만 강조
  F['03-lead-emphasis'] = '<div class="shade" style="background:#07070d"></div>' + bg('50% 50%', 'opacity:.6;') +
    title('top:380px', `${white(T.lead, TS)} ${gold(T.emph, Math.round(TS * 1.25))}`) +
    box('left:0;right:0;top:700px;text-align:center', items.map(([n, col]) => chip(n, col, 56, 'margin:0 12px;')).join(''));

  // 04 Blur: 정답을 흐리게 가리고 ???
  F['04-blur'] = bg('70% 40%') +
    title('left:110px;top:120px;right:auto;text-align:left', white(T.emph, 150)) +
    box('left:120px;top:380px;filter:blur(18px)', chip(pick[0], pick[1], 210)) +
    title('left:200px;top:410px;right:auto', gold('???', 230)) +
    dev('think', 'right:30px;bottom:-40px;height:960px');

  // 05 Transformation process: 하는 중인 몸짓 + 제목 + 체크
  F['05-transformation'] = bg('75% 45%') + '<pre class="code" style="opacity:.25"></pre>' +
    dev('point', 'right:-30px;bottom:-60px;height:1040px') +
    title('left:90px;top:170px;right:auto;text-align:left;line-height:1.12', `${white(T.lead, 170)}<br>${gold(T.emph, TS)}`) +
    box('left:120px;top:560px;width:420px;height:360px', '<svg viewBox="0 0 420 360" width="420" height="360"><path d="M30 200 l110 110 l230 -260" fill="none" stroke="#000" stroke-width="74" stroke-linecap="round" stroke-linejoin="round"/><path d="M30 200 l110 110 l230 -260" fill="none" stroke="#3ad16b" stroke-width="44" stroke-linecap="round" stroke-linejoin="round"/></svg>');

  // 06 Poster: 화면 전체가 한 장의 그림, 글자 거의 없음
  F['06-poster'] = '<div class="shade" style="background:linear-gradient(180deg,#8fb7ff 0%,#5d7fd8 55%,#2a3f8c 100%)"></div>' +
    ov('<path d="M0 620 L300 300 L520 520 L820 200 L1120 560 L1420 260 L1920 640 L1920 1080 L0 1080Z" fill="#4b63b8"/><path d="M0 760 C 500 600, 1200 900, 1920 700 L1920 1080 L0 1080Z" fill="#2c3b80"/>') +
    items.map(([n, col], i) => box(`left:${180 + i * 280}px;top:${800 - (i % 2) * 40}px`, chip(n, col, 44))).join('') +
    dev('sit', 'left:700px;top:140px;height:640px');

  // 07 Conversation topic: 둘이 마주 보고 가운데 이야깃거리
  F['07-conversation'] = bg('50% 50%') +
    '<div class="glow" style="left:760px;top:300px;width:400px;height:400px;background:rgba(255,228,20,.55)"></div>' +
    dev('me', 'left:-80px;bottom:-80px;height:900px', { flip: true }) + dev('smug', 'right:-80px;bottom:-80px;height:900px') +
    box('left:0;right:0;top:420px;text-align:center', chip(pick[0], pick[1], 110, 'box-shadow:0 0 0 12px #fff,0 0 80px 30px rgba(255,228,20,.6)'));

  // 08 Context question: 사람 없이 질문 한 줄과 단순한 도형
  F['08-question'] = '<div class="shade" style="background:#5b2bd6"></div>' +
    title('left:100px;top:330px;right:auto;text-align:left;line-height:1.15', `${white(q[0], 140)}<br>${gold(q.slice(1).join(' '), 140)}`) +
    box('right:150px;top:250px;display:grid;grid-template-columns:repeat(3,170px)',
      Array.from({ length: 9 }, (_, i) => `<i style="display:block;width:44px;height:44px;margin:63px;border-radius:50%;background:${items[i % items.length][1]};box-shadow:0 0 0 8px #fff"></i>`).join(''));

  // 09 Head with two sides: 가운데 얼굴, 양쪽에 고를 것
  F['09-two-sides'] = bg('50% 40%') +
    box('left:110px;top:200px;transform:rotate(-6deg)', chip(L[0], L[1], 130)) +
    box('right:110px;top:200px;transform:rotate(6deg)', chip(R[0], R[1], 130)) +
    title('top:30px', gold('???', 150)) +
    dev('think', 'left:490px;bottom:-80px;height:900px');

  // 10 Name: 주제 이름을 크게 + 옆모습
  F['10-name'] = '<div class="shade" style="background:linear-gradient(90deg,#0a0a12 0%,#1b1f3d 100%)"></div>' +
    box('left:-40px;bottom:-40px;width:260px;height:520px;transform:rotate(18deg);background:repeating-linear-gradient(180deg,#ffe414 0 60px,#111 60px 90px);border:18px solid #ffe414;opacity:.9', '') +
    dev('smug', 'right:-60px;bottom:-80px;height:1060px') +
    title('left:220px;top:330px;right:auto;text-align:left;line-height:1.1', `${white(T.lead, 190)}<br>${white(T.emph, 190)}`);

  // 11 Recreation: 대본 속 장면 연출 + 따옴표 한 마디
  F['11-recreation'] = bg('40% 50%') +
    ov('<path d="M-40 1000 L1300 620" stroke="#ffe414" stroke-width="46" stroke-linecap="round"/>') +
    dev('point', 'left:380px;top:120px;height:700px') +
    title('right:70px;left:auto;top:120px;text-align:right', gold(`“${T.quote}”`, 120));

  // 12 Title about head: 위에 제목, 아래는 꽉 채운 그림
  F['12-title-above'] = '<div class="shade" style="background:#0b1a3a"></div>' +
    card('left:-20px;top:300px;width:1960px;height:1100px;border:none;border-radius:0') +
    '<div class="shade" style="background:linear-gradient(180deg,rgba(5,11,26,.95) 0%,rgba(5,11,26,.6) 30%,transparent 50%)"></div>' +
    title('top:60px', gold(T.title, TS + 20));

  // 13 Outlier: 똑같은 무리 속에 하나만 다르다
  F['13-outlier'] = bg('70% 50%') +
    Array.from({ length: 5 }, (_, i) => dev('me', `left:${40 + i * 230}px;bottom:-40px;height:620px`, { sil: true })).join('') +
    box('left:0;top:950px;width:1240px;height:140px', '<svg viewBox="0 0 1240 140" width="1240" height="140"><ellipse cx="620" cy="70" rx="610" ry="60" fill="none" stroke="#ffe414" stroke-width="14"/></svg>') +
    dev('point', 'right:40px;bottom:-40px;height:860px') +
    title('top:60px', gold(T.title, TS - 30));

  // 14 Enhance circle: 한 곳을 돋보기 원으로 확대
  F['14-enhance'] = bg('50% 50%') + card('left:180px;top:150px;width:1300px;height:722px;transform:rotate(-2deg)') +
    box('left:880px;top:450px;width:440px;height:170px', '<svg viewBox="0 0 440 170" width="440" height="170"><line x1="130" y1="70" x2="420" y2="20" stroke="#ffe414" stroke-width="16" stroke-linecap="round"/><circle cx="80" cy="80" r="70" fill="none" stroke="#ffe414" stroke-width="16"/></svg>') +
    box('right:90px;top:90px;width:560px;height:560px;border-radius:50%;background:#fff;border:22px solid #ffe414;box-shadow:0 0 0 14px #000,0 30px 60px rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;overflow:hidden',
      `<span style="font:900 92px OmniGothic;color:#1d1d1f;text-align:center;line-height:1.1">${T.zoom}</span>`) +
    dev('me', 'left:-60px;bottom:-60px;height:600px');

  // 15 Mid action with reference: 얼굴 크게 + 숫자 하나
  F['15-mid-action'] = bg('75% 40%') + dev('smug', 'right:-40px;bottom:-60px;height:1060px') +
    title('left:120px;top:250px;right:auto;text-align:left;line-height:1', gold(T.number, 420)) +
    title('left:130px;top:760px;right:auto;text-align:left', white(T.unit, 96));

  return F;
}

// 편집기에서 옮길 수 있는 것: 배경(.shade, .code, .glow, 반짝이, 전체 화면 svg)이 아닌 .t의 자식
export const EDITABLE = ':scope > .card, :scope > .dev, :scope > .title, :scope > .box, :scope > .kicker';
