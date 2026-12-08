---
name: hyperframes-light-longform
description: 사용자의 HyperFrames 롱폼(1920x1080) 화면 스타일 — 밝은 종이색 바탕·옴니고딕 글꼴·shadcn Avatar/ChatBubble/Card·한국어 태그 칩·글자 최소·Live2D 캐릭터. '시로 파인튜닝' 영상에서 사용자가 정한 것을 다른 영상에도 쓰도록 뽑은 키트(kit/)와 규칙. 새 HyperFrames 롱폼을 만들거나 "시로 파인튜닝 스타일", "그 스타일로", "밝은 롱폼", "shadcn 채팅/카드", "옴니고딕"을 말할 때, 또는 시로·사보텐·개발자 캐릭터가 나오는 HyperFrames 영상을 만들 때 사용. hyperframes-house-rules와 함께 쓴다(충돌하면 사용자의 최신 요청 > 이 스킬 > 하우스 룰의 일반 규칙).
---

# 밝은 롱폼 스타일 (HyperFrames)

원본: `~\.hyperframes-studio\시로 파인튜닝\` (2026-11-22~28). 그 영상의 `PROJECT-NOTES.md`에
사용자가 직접 지정한 화면 규칙이 있다. 이 스킬은 그중 **영상과 상관없이 다시 쓰는 것**만 담는다.
기술 규약(data-* 타이밍, `window.__timelines`, 결정론)과 협업 원칙은 `hyperframes-house-rules`를 따른다.

## 사용자가 정한 화면 규칙
- **글자는 최소로.** 꼭 필요한 데만 짧은 라벨. 나중에 내레이션(더빙)으로 말할 수 있는 설명·문장은 화면에서 빼거나 이미지·아이콘·숫자로 바꾼다.
  만든 뒤 화면마다 "이 글자는 내레이션이 대신할 수 있나?"를 따져 줄인다. 글자 수 배지('N자') 같은 메타 숫자도 쓰지 않는다.
- **밝은 바탕.** 어두운 배경 금지(숏츠용 검정 규칙은 Premiere 합성 소재에만). 종이색 `#f4f2ed` + 점 격자 + 천천히 떠다니는 색 번짐 두 개.
  예외: 실제 앱 화면을 옮기는 장면은 그 앱의 색(예: 에디터 다크 테마)을 그대로 쓴다.
- **인트로(첫 장면, 훅)는 항상 화려하게.** 2026-12-03 사용자 지시. 하우스 룰의 '요청 없는 장식 금지'는 인트로에는 적용하지 않는다:
  파티클·충격 링·카메라 밀기·숫자 굴리기·스탬프 같은 효과를 비트마다 넣는다. 그래도 밝은 바탕, 글자 최소, 사용자 cue 타이밍, 결정론(시드 고정 난수, 미리 만든 노드 풀)은 지킨다. 본문 장면은 기존처럼 절제.
  예시: `시로 파인튜닝\compositions\s0hook-intro.html`과 셰이더 바탕 `assets\js\intro-fx.js`(오로라, 비트 물결, 대각선 분할; GSAP 시계 setter로 그림).
  색 셰이더 와이프 전환(초록, 분홍 등)은 인트로에도 쓰지 않는다(2026-12-05 사용자가 모두 지움). 장면 전환과 요소 움직임, 자캐 등장은 `hyperframes-motion` 스킬.
- **글꼴은 전부 옴니고딕**(015·025·035·045·055 다섯 굵기). 코드·숫자·칩도 같은 글꼴.
- **가운뎃점(·)을 화면 글자에 쓰지 않는다.** 나열은 쉼표나 줄바꿈으로. 실제 데이터 원문에 있는 것은 그대로 둔다.
- **코드를 직접 인용하지 않는다.** 코드 대신 그 결과(대화 카드, 숫자, 그림)로 보여 준다. 학습 데이터 형식처럼 '데이터 자체'를 보여 줄 때만 원문.
- **로고·그림은 이미지로.** 실제 로고는 웹 공식 출처(Wikimedia 등)에서 받고, 출처 없는 그림은 힉스필드 MCP의 Nano Banana 2.1(`nano_banana_2_1`, 기존 아이콘을 참고 이미지로, seed 고정, 프롬프트와 seed는 `assets/icons/PROMPTS.md`에 기록)로 만들어 `assets/`에 둔다. 생성 전에 장수와 크레딧 견적을 사용자에게 알린다. 흰 바탕 jpg 아이콘은 `.hf-icon`(곱하기)로 바탕에 녹인다.
- **얼굴은 모두 shadcn Avatar**(둥근 원). 캐릭터·개발자·로고가 같은 원·같은 크기 규칙. 썸네일은 작지 않게, 그림자·반경 같은 꾸밈 없이.
- **채팅은 shadcn-chat ChatBubble.** 나/개발자 = sent(오른쪽·진한), 캐릭터·모델 = received(왼쪽·연한), 침묵·후원·시청자 채팅 같은 입력 신호 = 얼굴 없이 점선.
- **카드는 shadcn Card**(제목·설명·내용). 반경·테두리·그림자는 `--ui-card-*` 변수만 쓴다. 강조는 테두리를 바꾸지 말고 ring.
- **태그는 한국어 칩.** `[excitement]` 같은 영어 태그 이름을 화면에 쓰지 않는다: 평온·기쁨·신남·놀람·화남·슬픔·부끄럼, 끄덕·도리도리·윙크·어질, '고양이 귀 씀'.
- **캐릭터는 실제 Live2D로 움직인다.** 이름 박힌 캡처 이미지 금지. 표정은 앱(유니티)의 감정 프리셋, idle은 유니티에서 넣은 idle 애니메이션을 구워서. 아래 'Live2D'.
- **"실제로 했다"는 장면은 진짜 화면과 진짜 데이터로.** 사용자의 도구(예: JSONL 편집기)를 HTML로 그대로 옮기고, 실제 데이터(R2 등)를 받아 목록이 스르르 스크롤되고 클릭·편집·저장 표시가 뜨게. 시청자 닉네임·후원자 이름은 가린다.
- 화면에 실존 인물 이름·닉네임은 넣지 않는다.

## 새 프로젝트에 키트 넣기
1. 글꼴 복사: `%LOCALAPPDATA%\Microsoft\Windows\Fonts\210 옴니고딕 {015,025,035,045,055}.ttf`
   → `assets/fonts/OmniGothic-{015,…}.ttf` (원본 유지, 복사만).
2. `kit/style.css` 내용을 루트 `index.html`의 `<style>`에 붙인다(`kit/template-index.html`이 바탕·번짐 타임라인까지 있는 시작점).
   강조색 `--accent-a`/`--accent-b`만 영상에 맞게 바꾼다.
3. `kit/ui.js` → `assets/js/ui.js`, 루트 head에서 장면보다 먼저 읽는다. 쓰는 것:
   `HFUI.face(src, size)`, `logoAvatar(src, size)`, `bubble("sent"|"received", avatarHtml, bodyHtml, {cls, msgCls, id})`,
   `card({title, desc, body, cls, id, style})`, `chip(kind, label, color)`, `markup(대사)`(태그 → 칩, 문장 → `span.hf-seg`), `esc`, `fmt`.
4. 장면은 `kit/template-scene.html`처럼: `<style>` 맨 위에 @font-face 다섯 줄, 맨 위 `CUES` 표, 말풍선 묶음은 `.ui-chat`에 넣고
   크기는 묶음의 `font-size`·`--ui-avatar`·`--ui-bubble-max`로 정한다. 조각(`.hf-seg`·칩)을 하나씩 등장시키면 대사가 읽히는 속도로 나온다.
5. shadcn 원본 참고: `kit/shadcn/avatar.json`(Avatar), `kit/shadcn/chat-bubble.tsx`(shadcn-chat), `kit/shadcn/message.json`.
   다른 shadcn 컴포넌트가 필요하면 shadcn 레지스트리에서 받아 같은 방식으로 HTML·CSS로 옮긴다(토큰은 `--sc-*`).
6. 수정 후 `hyperframes lint`만 돌린다(화면 확인은 사용자가 Studio에서). validate의 대비 경고 중 스크롤 칸 밖에 숨은 줄은 오탐이다.

## 캐릭터 자료 (시로·사보텐·개발자)
- 얼굴 PNG(Live2D를 못 불러올 때의 대체·개발자 얼굴): `시로 파인튜닝\assets\faces\{siro,saboten,dev}.png`.
- 개발자 캐릭터 그림(사용자가 준 원본 6장을 PNG로): `시로 파인튜닝\assets\dev\dev-{me,no,point,sit,smug,think}.png`. 얼굴 `dev.png`는 `dev-smug.png`에서 자른 것.
  저세상개발자 자캐라 git에 올리지 않는다(`**/assets/dev/` 무시). 포즈별 쓰는 때와 자막 따라 포즈 전환은 `hyperframes-motion` 스킬.
- Live2D 모델·표정·idle: `시로 파인튜닝\assets\live2d\{siro,saboten}\`, `assets\data\idle-bake.js`, `assets\js\avatar.js`
  (원본은 `~\PycharmProjects\tts_subscribe` — 읽기만).

## Live2D (pixi 6.5.10 + pixi-live2d-display 0.4.0 + Cubism Core)
- Cubism Core(`live2dcubismcore.min.js`)는 라이선스 파일이라 사용자가 받은 SDK에서 `assets/vendor/`로 복사한다.
- **두 모델 이상을 올리면 첫 moc를 읽기 전에 `Live2DCubismCore.Memory.initializeAmountOfMemory(64 * 1024 * 1024)`.** 기본 16MB면 먼저 만든 모델이 굳는다(움직이지 않음).
- Core 6.x + 0.4.0은 `drawables.renderOrders` 심(shim)이 필요하다(`avatar.js` 참고).
- 그리기는 시간으로만: Studio는 onUpdate를 끄고 시크하므로 `clock` 객체의 setter로 그 시각을 그린다(`compositions/avatar.html`). 벽시계·이전 재생 상태에 의존하지 않는다.
- 표정 = 앱 `siro-launcher/Assets/ExpressionAnimation/*.anim` 값. 파라미터 ID 뜻이 모델마다 다르므로 다른 캐릭터에는 cdi3 이름으로 뜻을 맞춰 옮긴다.
- 위치·표정 cue는 장면 기준(`scene` + `at`초)으로 두어, Studio에서 장면을 옮겨도 따라가게.
- 말풍선 얼굴도 같은 모델을 얼굴만 잡아 `<canvas data-face>`에 매 프레임 그린다(`drawFaces`). 다른 장면 요소를 찾을 땐 `document.documentElement.ownerDocument`.

## 실제 앱 화면 장면 (예: `시로 파인튜닝\compositions\s2b-editor.html`)
- 앱 소스의 색 토큰(globals.css)·컴포넌트 클래스(헤더·목록 줄·배지·말풍선·툴바)를 읽어 같은 모양으로, 크기만 영상에서 읽히게 키운다.
- 데이터는 작은 JS 파일로 미리 뽑는다(`tools/build-*.mjs` → `data/*.js`). 런타임에 원본 대용량을 읽지 않는다. 닉네임·이름 가림은 뽑을 때.
- 스크롤은 줄 높이를 고정해 계산으로(`translateY`), 스크롤바 썸네일도 같이. 마우스 포인터가 실제로 가서 누르고, 결과(활성 줄, 편집됨, 저장 중…→저장됨, 목록 배지)가 앱처럼 바뀐다.
- 요소 위치는 `offsetLeft/Top` 사슬로(화면 배율 무관), 글꼴에 따라 바뀌는 위치는 GSAP 함수 값으로 트윈 시작 때 잰다.
