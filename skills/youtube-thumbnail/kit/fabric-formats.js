// 썸네일 15가지 형식을 Fabric 장면 설명(레이어 목록)으로 만든다.
// 형식은 references/thumbnail-formats-15-*.jpg (The Retention Lab, 15 Thumbnail Formats)를 따른다.
// 남의 사진 대신 자캐(assets/dev-*.png)와 직접 그린 도형, 인포그래픽만 쓴다.
//
// 레이어 종류 (fabric-editor.js의 build()가 Fabric 객체로 바꾼다)
//   bg     { kind:'radial'|'linear'|'solid', colors, at, top, height }   배경, 고를 수 없음
//   glow   { x, y, r, color }                                            흐린 빛, 고를 수 없음
//   img    { id, src, x, y|bottom, h, flip, sil }                        캐릭터
//   card   { id, x, y, w, angle, border }                                인포그래픽 카드 (topic.card)
//   title  { id, segs:[[글자, 색]], size, x, y, align, line2? }           제목 (글꼴과 효과는 스타일이 정한다)
//   chip   { id, text, color, size, x, y, angle, glow }                  색 칩
//   chips  { id, items:[[글자, 색]], size, x(가운데), y, gap, wave }       색 칩 한 줄
//   path   { id, d, stroke, width, fill, x, y }                          선, 화살표
//   zoom   { id, text, x, y, r }                                         돋보기 원
//   dots   { id, x, y, colors }                                          점 격자
//   band   { id, x, y, w, h, color, angle }                              색 띠

export const W = 1920, H = 1080;
export const YELLOW = '#ffe414';

export function buildScenes(T) {
  const [a, b, c] = T.bg || ['#1d4a8a', '#0b1a3a', '#050b1a'];
  const radial = (at = [0.5, 0.4]) => ({ type: 'bg', kind: 'radial', at, colors: [a, b, c] });
  const fade = { type: 'bg', kind: 'linear', colors: ['rgba(3,6,16,0)', 'rgba(3,6,16,.9)'], top: 540, height: 540 };
  const TS = T.title_size || 200;
  const items = T.items;
  const pick = items[T.pick || 0];
  const [L, R] = [T.left, T.right];
  const q = T.question.split(' ');
  const two = (lead, emph) => [[lead + ' ', '#fff'], [emph, YELLOW]];
  const S = {};

  S['01-impossible'] = [radial([0.3, 0.4]), fade,
    { type: 'card', id: 'card', x: 90, y: 80, w: 1000, angle: -3 },
    { type: 'path', id: 'arrow', d: 'M180 560 C 420 220, 760 760, 980 260 S 1200 200, 1180 420 M1140 380 L1180 450 L1220 380', stroke: YELLOW, width: 22 },
    { type: 'img', id: 'dev', src: 'no', x: 1100, bottom: -40, h: 980 },
    { type: 'title', id: 'title', segs: [[T.title, YELLOW]], size: TS - 20, x: 60, y: 820 }];

  S['02-proximity'] = [{ type: 'bg', kind: 'linear', colors: ['#e9e6df', '#cfcac0'] },
    { type: 'bg', kind: 'linear', colors: ['#bdb7ab', '#a9a294'], top: 860, height: 220 },
    { type: 'card', id: 'card', x: 360, y: -50, w: 1200, angle: 2 },
    { type: 'chip', id: 'chip', text: pick[0], color: pick[1], size: 150, x: 960, y: 700, center: true },
    { type: 'img', id: 'dev', src: 'me', x: 1450, bottom: -60, h: 720 }];

  S['03-lead-emphasis'] = [{ type: 'bg', kind: 'solid', colors: ['#07070d'] }, radial([0.5, 0.5]),
    { type: 'title', id: 'title', segs: [[T.lead + ' ', '#fff'], [T.emph, YELLOW]], size: TS, x: 960, y: 380, align: 'center' },
    { type: 'chips', id: 'chips', items, size: 66, x: 960, y: 730, gap: 36 }];

  S['04-blur'] = [radial([0.7, 0.4]), fade,
    { type: 'title', id: 'title', segs: [[T.emph, '#fff']], size: 150, x: 110, y: 120 },
    { type: 'chip', id: 'chip', text: pick[0], color: pick[1], size: 210, x: 120, y: 380, blur: true },
    { type: 'title', id: 'q', segs: [['???', YELLOW]], size: 230, x: 200, y: 410 },
    { type: 'img', id: 'dev', src: 'think', x: 1000, bottom: -40, h: 960 }];

  S['05-transformation'] = [radial([0.75, 0.45]), fade,
    { type: 'img', id: 'dev', src: 'point', x: 900, bottom: -60, h: 1040 },
    { type: 'title', id: 'title', segs: [[T.lead, '#fff']], line2: [[T.emph, YELLOW]], size: 180, x: 90, y: 170 },
    { type: 'path', id: 'check', d: 'M150 760 L260 870 L490 610', stroke: '#3ad16b', width: 44, outline: '#000' }];

  S['06-poster'] = [{ type: 'bg', kind: 'linear', colors: ['#8fb7ff', '#5d7fd8', '#2a3f8c'] },
    { type: 'path', id: 'm1', d: 'M0 620 L300 300 L520 520 L820 200 L1120 560 L1420 260 L1920 640 L1920 1080 L0 1080Z', fill: '#4b63b8', locked: true },
    { type: 'path', id: 'm2', d: 'M0 760 C 500 600, 1200 900, 1920 700 L1920 1080 L0 1080Z', fill: '#2c3b80', locked: true },
    { type: 'chips', id: 'chips', items, size: 48, x: 960, y: 860, gap: 60, wave: 40 },
    { type: 'img', id: 'dev', src: 'sit', x: 700, y: 140, h: 640 }];

  S['07-conversation'] = [radial([0.5, 0.5]),
    { type: 'glow', x: 960, y: 500, r: 260, color: 'rgba(255,228,20,.45)' },
    { type: 'img', id: 'devL', src: 'me', x: -80, bottom: -80, h: 900, flip: true },
    { type: 'img', id: 'devR', src: 'smug', x: 1200, bottom: -80, h: 900 },
    { type: 'chip', id: 'chip', text: pick[0], color: pick[1], size: 110, x: 960, y: 500, center: true, glow: true }];

  S['08-question'] = [{ type: 'bg', kind: 'solid', colors: ['#5b2bd6'] },
    { type: 'title', id: 'title', segs: [[q[0], '#fff']], line2: [[q.slice(1).join(' '), YELLOW]], size: 140, x: 100, y: 330 },
    { type: 'dots', id: 'dots', x: 1300, y: 300, colors: items.map((i) => i[1]) }];

  S['09-two-sides'] = [radial([0.5, 0.4]), fade,
    { type: 'chip', id: 'left', text: L[0], color: L[1], size: 116, x: 70, y: 210, angle: -6 },
    { type: 'chip', id: 'right', text: R[0], color: R[1], size: 116, x: 1850, y: 210, angle: 6, anchorRight: true },
    { type: 'title', id: 'q', segs: [['???', YELLOW]], size: 150, x: 960, y: 30, align: 'center' },
    { type: 'img', id: 'dev', src: 'think', x: 600, bottom: -80, h: 800 }];

  S['10-name'] = [{ type: 'bg', kind: 'linear', colors: ['#0a0a12', '#1b1f3d'], horizontal: true },
    { type: 'band', id: 'film', x: 40, y: 620, w: 220, h: 480, color: YELLOW, angle: 18, stripes: true },
    { type: 'img', id: 'dev', src: 'smug', x: 1000, bottom: -80, h: 1060 },
    { type: 'title', id: 'title', segs: [[T.lead, '#fff']], line2: [[T.emph, YELLOW]], size: 170, x: 140, y: 330 }];

  S['11-recreation'] = [radial([0.4, 0.5]),
    { type: 'path', id: 'line', d: 'M-40 1000 L1300 620', stroke: YELLOW, width: 46 },
    { type: 'img', id: 'dev', src: 'point', x: 300, y: 330, h: 760 },
    { type: 'title', id: 'title', segs: [[`“${T.quote}”`, YELLOW]], size: 110, x: 960, y: 50, align: 'center' }];

  S['12-title-above'] = [{ type: 'bg', kind: 'solid', colors: ['#0b1a3a'] },
    { type: 'card', id: 'card', x: -20, y: 300, w: 1960, angle: 0, border: 0 },
    { type: 'bg', kind: 'linear', colors: ['rgba(5,11,26,.95)', 'rgba(5,11,26,0)'], top: 0, height: 560 },
    { type: 'title', id: 'title', segs: [[T.title, YELLOW]], size: TS + 20, x: 960, y: 60, align: 'center' }];

  S['13-outlier'] = [radial([0.7, 0.5]),
    ...Array.from({ length: 5 }, (_, i) => ({ type: 'img', id: `crowd${i}`, src: ['me', 'think', 'sit', 'no', 'smug'][i], x: -20 + i * 250, bottom: -40 - (i % 2) * 40, h: 520, sil: i % 2 ? '#3f4b78' : '#56649a' })),
    { type: 'path', id: 'ring', d: 'M10 1020 A 610 60 0 1 0 1230 1020 A 610 60 0 1 0 10 1020', stroke: YELLOW, width: 14 },
    { type: 'img', id: 'dev', src: 'point', x: 1240, bottom: -40, h: 860 },
    { type: 'title', id: 'title', segs: [[T.title, YELLOW]], size: TS - 30, x: 960, y: 60, align: 'center' }];

  S['14-enhance'] = [radial([0.5, 0.5]),
    { type: 'card', id: 'card', x: 180, y: 150, w: 1300, angle: -2 },
    { type: 'path', id: 'pointer', d: 'M1010 520 L1290 470 M1030 530 A 70 70 0 1 0 890 530 A 70 70 0 1 0 1030 530', stroke: YELLOW, width: 16 },
    { type: 'zoom', id: 'zoom', text: T.zoom, x: 1550, y: 370, r: 280 },
    { type: 'img', id: 'dev', src: 'me', x: -60, bottom: -60, h: 600 }];

  S['15-mid-action'] = [radial([0.75, 0.4]), fade,
    { type: 'img', id: 'dev', src: 'smug', x: 920, bottom: -60, h: 1060 },
    { type: 'title', id: 'num', segs: [[T.number, YELLOW]], size: 420, x: 120, y: 230 },
    { type: 'title', id: 'unit', segs: [[T.unit, '#fff']], size: 96, x: 130, y: 760 }];

  return S;
}

// 형식마다 어울리는 기본 글꼴과 제목 효과. 편집기에서 바꾸면 topic.looks[형식]에 저장된다.
export const LOOKS = {
  '01-impossible': { font: 'SBAggro', style: 'extrude' },
  '02-proximity': { font: 'Gmarket', style: 'clean' },
  '03-lead-emphasis': { font: 'Gmarket', style: 'grad' },
  '04-blur': { font: 'Jalnan', style: 'clean' },
  '05-transformation': { font: 'Gmarket', style: 'clean' },
  '06-poster': { font: 'BlackHanSans', style: 'clean' },
  '07-conversation': { font: 'Gmarket', style: 'clean' },
  '08-question': { font: 'SBAggro', style: 'band' },
  '09-two-sides': { font: 'SBAggro', style: 'extrude' },
  '10-name': { font: 'Jalnan', style: 'clean' },
  '11-recreation': { font: 'Jalnan', style: 'arc' },
  '12-title-above': { font: 'Gmarket', style: 'grad' },
  '13-outlier': { font: 'SBAggro', style: 'clean' },
  '14-enhance': { font: 'Gmarket', style: 'clean' },
  '15-mid-action': { font: 'SBAggro', style: 'extrude' },
};

// 고를 수 있는 글꼴과 제목 효과
export const FONTS = {
  Gmarket: ['G마켓 산스 Bold', '/fonts/display/GmarketSansBold.woff'],
  SBAggro: ['SB 어그로', '/fonts/display/SBAggroB.woff'],
  Jalnan: ['여기어때 잘난체', '/fonts/display/Jalnan.woff'],
  BlackHanSans: ['Black Han Sans', '/fonts/display/BlackHanSans-Regular.ttf'],
  PretendardBlack: ['Pretendard Black', '/fonts/display/Pretendard-Black.otf'],
  OmniGothic: ['옴니고딕', '/fonts/OmniGothic-055.ttf'],
};
export const STYLES = {
  clean: '흰+노랑, 얇은 바깥 테두리, 그림자',
  heavy: '굵은 검은 테두리 + 흰 테두리 (예전)',
  extrude: '기울임 + 입체 돌출',
  grad: '그라데이션 + 두 겹 테두리',
  band: '라임 띠 위 검은 글씨',
  arc: '위로 휜 곡선',
};
