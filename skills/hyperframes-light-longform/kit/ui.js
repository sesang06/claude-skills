/*
 * 밝은 롱폼 스타일 키트의 표시 도우미 — '시로 파인튜닝' assets/js/ui.js에서 영상마다 다른 부분(보고서 칸·JSON)을 뺀 것.
 * 프로젝트 assets/js/ui.js로 복사해 루트 head에서 장면보다 먼저 읽는다. 스타일은 kit/style.css.
 * 애니메이션은 각 장면 타임라인이 한다 (여기는 HTML 문자열만 만든다).
 */
window.HFUI = (function () {
  function esc(s) {
    return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  }

  // 시로·사보텐 대사 태그 → 화면은 한국어 (JSONL 편집기 lib/tags.ts의 라벨과 같은 말). 다른 캐릭터면 고친다
  const EMO_KO = { neutral: "평온", pleasure: "기쁨", excitement: "신남", surprise: "놀람", anger: "화남", sorrow: "슬픔", shame: "부끄럼" };
  const BEH_KO = { nod: "끄덕", shake: "도리도리", wink: "윙크", dizzy: "어질" };
  const OUTFIT_KO = { glasses: "안경", horn: "뿔", cat_ear: "고양이 귀", longhair: "긴 머리" };
  // 밝은 배경에서 읽히는 진한 톤
  const TAG_COLOR = { neutral: "#6b7280", pleasure: "#16a34a", excitement: "#db2777", surprise: "#d97706", anger: "#dc2626", sorrow: "#2563eb", shame: "#9333ea" };
  const BEHAVIOR_COLOR = "#0284c7", OUTFIT_COLOR = "#ca8a04", SIGNAL_COLOR = "#64748b";
  function outfitKo(tag) {
    const m = tag.match(/^(.+)_(on|off)$/);
    if (m && OUTFIT_KO[m[1]]) return `${OUTFIT_KO[m[1]]} ${m[2] === "on" ? "씀" : "벗음"}`;
    return OUTFIT_KO[tag] || EMO_KO[tag] || tag;
  }

  /** 칩 하나. kind = emo | beh | outfit | signal | 아무 이름. 감정 칩은 원래 태그를 data-emo에 남긴다 (Live2D 표정 cue용) */
  function chip(kind, label, color) {
    const emo = kind === "emo" && EMO_KO[label] ? ` data-emo="${label}"` : "";
    const text = emo ? EMO_KO[label] : kind === "beh" ? BEH_KO[label] || label : kind === "outfit" ? outfitKo(label) : label;
    return `<span class="hf-chip hf-chip-${kind}"${emo} style="--c:${color || TAG_COLOR[label] || SIGNAL_COLOR}">${esc(text)}</span>`;
  }

  /** 대사 문자열의 [감정] (동작) <의상> {신호}를 칩으로, 문장 조각은 span.hf-seg로 (조각마다 하나씩 등장시키기 좋게) */
  function markup(text) {
    const re = /\[(neutral|surprise|anger|sorrow|pleasure|excitement|shame)\]|\((nod|shake|wink|dizzy)\)|<([a-zA-Z_]+)>|\{([^}]*)\}/g;
    let out = "", last = 0, m;
    while ((m = re.exec(text))) {
      if (m.index > last) out += `<span class="hf-seg">${esc(text.slice(last, m.index).trim())}</span>`;
      if (m[1]) out += chip("emo", m[1], TAG_COLOR[m[1]]);
      else if (m[2]) out += chip("beh", m[2], BEHAVIOR_COLOR);
      else if (m[3]) out += chip("outfit", m[3], OUTFIT_COLOR);
      else out += chip("signal", `{${m[4]}}`, SIGNAL_COLOR);
      last = re.lastIndex;
    }
    if (last < text.length) out += `<span class="hf-seg">${esc(text.slice(last).trim())}</span>`;
    return out;
  }

  /**
   * 얼굴 = shadcn Avatar. src = 이미지 경로, size = 지름 px. 모든 인물·캐릭터가 같은 원·같은 크기 규칙.
   * Live2D 얼굴을 쓰는 영상이면 img 대신 <canvas data-face>를 넣고 프레임마다 그린다 ('시로 파인튜닝' assets/js/avatar.js drawFaces 참고).
   */
  function face(src, size, cls) {
    return `<span data-slot="avatar" class="ui-avatar${cls ? " " + cls : ""}" style="width:${size}px;height:${size}px">`
      + `<img data-slot="avatar-image" class="ui-avatar-image" src="${src}" alt=""></span>`;
  }
  /** 로고도 같은 Avatar 원에 (안쪽 여백) */
  function logoAvatar(src, size) {
    return face(src, size, "ui-avatar-logo");
  }

  /**
   * 채팅 말풍선 = shadcn-chat ChatBubble. variant "sent"(오른쪽·진한) | "received"(왼쪽·연한).
   * avatarHtml이 ""이면 같은 폭의 빈자리. opt.cls = 줄 class, opt.msgCls = 말풍선 class("ui-bubble-sys" = 점선 입력 신호), opt.id.
   * 말풍선 묶음은 <div class="ui-chat">에 넣는다. 크기는 묶음에 --ui-avatar, --ui-bubble-max, font-size로.
   */
  function bubble(variant, avatarHtml, bodyHtml, opt) {
    const o = opt || {};
    const av = avatarHtml || `<span class="ui-avatar-spacer"></span>`;
    return `<div data-slot="chat-bubble" class="ui-bubble ${variant}${o.cls ? " " + o.cls : ""}"${o.id ? ` id="${o.id}"` : ""}>${av}`
      + `<div data-slot="chat-bubble-message" class="ui-bubble-message${o.msgCls ? " " + o.msgCls : ""}">${bodyHtml}</div></div>`;
  }

  /** 카드 = shadcn Card (제목·설명·내용). 제목·설명은 짧게, 없으면 빼도 된다 */
  function card(o) {
    const head = o.title || o.desc
      ? `<div class="ui-card-header">${o.title ? `<div class="ui-card-title">${o.title}</div>` : ""}${o.desc ? `<div class="ui-card-desc">${o.desc}</div>` : ""}</div>`
      : "";
    return `<div class="ui-card${o.cls ? " " + o.cls : ""}"${o.id ? ` id="${o.id}"` : ""}${o.style ? ` style="${o.style}"` : ""}>${head}`
      + `<div class="ui-card-content">${o.body || ""}</div></div>`;
  }

  const fmt = (n) => n.toLocaleString("ko-KR");

  return { esc, chip, markup, face, logoAvatar, bubble, card, fmt, EMO_KO, BEH_KO, TAG_COLOR };
})();
