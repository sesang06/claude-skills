---
name: hyperframes-motion
description: HyperFrames 영상의 애니메이션 키트와 규칙 — 손그림 MOV 26종과 틴트, 요소 등장, 퇴장, 재배치(HFM motion.js), 장면 전환 표(SEAMS), 화려한 인트로와 절제된 본문, 긴 내용의 스크롤, 그리고 저세상개발자 자캐(상반신 포즈 6장)가 구석에 나와 자막 줄마다 flip/mirror/pop/hop/swap으로 포즈를 바꾸는 cameo. HyperFrames 장면을 만들거나 움직임을 고칠 때, "애니메이션", "등장/퇴장", "트랜지션", "전환", "재배치", "자캐", "저세상개발자", "캐릭터 넣어줘", "포즈", "플립" 등을 말할 때 사용. hyperframes-house-rules, hyperframes-light-longform과 함께 쓴다.
---

# HyperFrames 애니메이션 (HFM 키트)

사용자가 여러 영상에서 고쳐 온 움직임을 한 키트로 모은 것. 기술 규약(결정론, `window.__timelines`)은 `hyperframes-house-rules`,
화면 스타일은 `hyperframes-light-longform`. 화면 확인은 사용자가 Studio에서 한다(프레임 캡처로 스스로 검토하지 않는다).

## 손그림 모션 오버레이
- O, X, 체크, 화살표로 관계나 선택을 짚을 때 [사용자가 고른 MOV 26종](references/handdrawn.md)을 먼저 확인한다. 1~63의 고정 번호를 사용한다. 원본 파일 앞의 번호는 폴더마다 중복된다.
- 적절한 선을 골라 원래 필압과 투명도를 보존한다. 필요할 때 [가져오기 도구](scripts/ink_mov.py)로 방향과 색을 맞춘다. 사용자가 번호를 지정하면 해당 소스를 우선한다. 얼굴과 자막에 표식을 겹치지 않는다.

## 키트 넣기
- `kit/motion.js` → 프로젝트 `assets/js/motion.js`로 복사, GSAP 다음에 읽는다(`window.HFM`). 장면 html에서도 같은 파일을 읽는다.
- 모든 움직임은 장면 타임라인 위의 tween이다. 벽시계, 시드 없는 난수, 이전 재생 상태에 기대지 않는다.
- 움직일 때마다 `tl.__hfm`에 기록이 남아 `hyperframes-sfx`가 효과음 자리로 읽는다. 효과음은 영상과 분리한 WAV로만 만든다.

## 등장, 퇴장, 재배치 (본문 장면)
| 함수 | 쓰는 곳 |
|---|---|
| `HFM.enter(tl, 대상, at, {kind, stagger, dur})` | kind: rise(기본), drop, left, right, pop(108%→95%→100%), zoom. 흐림이 걷히며 길게 감속 |
| `HFM.exit(tl, 대상, at, {dir})` | dir: up, down, left, right, shrink. 들어올 때보다 짧게(0.35초) 가속 |
| `HFM.move(tl, 대상, at, {x, y, scale}, dur)` | 새 요소가 들어올 때 있던 요소가 비켜 주는 재배치. 이징 cubic-bezier(0.8,0,0.2,1) |
| `HFM.stage(tl, 대상, {x, y, scale})` | 처음엔 가운데 크게 두었다가 나중에 `move(..., {x:0, y:0, scale:1})`로 CSS 자리로 |
| `HFM.press(tl, 대상, at)` | 선택, 클릭, 강조: 90%로 눌렸다 돌아옴 |
| `HFM.fan(tl, 카드들, at)` | 카드가 겹쳐 나타났다가 제자리로 펼쳐짐 |
| `HFM.outro(tl, "#장면루트", DURATION, {targets, skip})` | 장면 끝에 위에서부터 차례로 퇴장 |

- 마지막 자리는 항상 CSS 자리(사용자가 맞춘 레이아웃). cue 값과 레이아웃을 바꾸지 않고 움직임만 얹는다.
- 강조는 반짝임, 깜빡임, 테두리 색 바꾸기 대신 `press`와 주변 흐리게(다른 카드 opacity 0.3)로.
- CSS에 `transform`(translate(-50%) 등)이 있는 요소에 x/y를 걸면 가운데 맞춤이 깨진다. 감싸는 요소에 건다.
- 긴 목록, 대화, 예시는 잘라 내지 말고 천천히 스크롤해 보여 준다: 줄 높이를 고정해 `translateY`를 계산하고, 스크롤바 썸네일도 같이 움직인다.
  대화는 같은 채팅 UI를 다시 쓰고 말풍선이 차례로 들어오며 스크롤된다.

## 장면 전환 (루트 index.html)
```js
const SEAMS = [["intro", "s1", "flash"], ["s1", "s2", "pop"], ["s2", "s3", "push"], ["s3", "s4", "swap"]];
HFM.seams(tl, SEAMS, { firstContent: { s3: 0 } });
```
- pop = 장이 넘어감(새 단락), push = 이어지는 단계, swap = 짧은 흐림 교차, flash = 인트로 끝 섬광 뒤 자리 잡기.
- **색 셰이더 와이프 전환(초록, 분홍 등)은 쓰지 않는다.** 사용자가 모두 지웠다. 장면 사이는 위 네 가지로만.
- 표 이름은 `SEAMS` 그대로 둔다(hyperframes-sfx가 읽는다).

## 인트로와 본문
- **인트로(첫 장면, 훅)만 화려하게**: 비트마다 파티클, 충격 링, 카메라 밀기, 숫자 굴리기, 스탬프. 셰이더 바탕은 GSAP 시계(setter)로 그린다.
  난수는 시드 고정, 노드는 미리 만든 풀에서. 색 와이프 전환은 인트로에도 넣지 않는다.
- **본문은 절제**: 위 키트의 등장, 퇴장, 재배치, 전환만. 요청 없는 장식(글로우, 플래시, 파티클)은 넣지 않는다.

## 저세상개발자 자캐 (cameo)
사용자의 자캐 상반신 포즈 6장을 돌려쓴다. **그림은 git에 올리지 않는다**(`~/.hyperframes-studio/.gitignore`의 `**/assets/dev/`).
원본은 `F:\저세상개발자 관련\sesang06-짚톡-모음\`(커미션 1, 2-1~2-3, 3-1, 3-2). 프로젝트에는 `assets/dev/dev-<포즈>.png`로 복사한다.
이미 받아 둔 사본: `~\.hyperframes-studio\시로 파인튜닝\assets\dev\`.

| 포즈 | 그림 | 쓰는 비트 |
|---|---|---|
| sit | 앉아서 손을 내밂 | 자기소개, 장 시작, "이제 알아보죠" |
| point | 손가락으로 가리킴 | "이거 보세요", 화면 속 결과나 숫자 강조 |
| think | 턱 괴고 생각 | 질문, 고민, "왜 그럴까" |
| smug | 팔짱 끼고 미소 | 결과 자랑, "생각보다 잘 됐다" |
| no | X 팻말, 땀 | 안 됨, 실패, 문제점, 비용, 느림 |
| me | 엄지로 자기를 가리킴 | "제가 직접 했어요", 내 경험, 도전 |

```js
// 장면 스크립트: 타임라인을 만들기 전에 마크업을 넣는다
root.insertAdjacentHTML("beforeend", HFM.cameoMarkup("dev", { right: 60, bottom: 150, height: 440 }));
HFM.cameo(tl, "#dev", { at: 1.0, end: 18.4, pose: "sit", face: "left", side: "right", beats: [
  { at: 4.2, pose: "think", via: "flip" },   // 대사 줄 시작 시각(장면 기준)
  { at: 7.9, pose: "no", via: "hop" },
  { at: 12.3, pose: "smug", via: "pop" },
  { at: 15.0, pose: "point", via: "mirror" }, // 내용이 반대편으로 옮겨 가면 바라보는 쪽도 바꿈
] });
```
- **한 번 나오면 그 구간 동안 남아 있고, 대사(자막 줄)가 바뀌는 지점에서 포즈만 전환한다.** 구간이 끝나면 나온 쪽으로 나간다. 있는 동안은 숨쉬듯 살짝 위아래(`bob`).
- 전환 종류: flip(세로축으로 돌아 옆면일 때 그림 교체, 기본), mirror(좌우 뒤집기, 바라보는 쪽 바꿈), pop(눌렸다 커지며, 감탄, 자랑), hop(내려갔다 튀어 오르며, 놀람, 반전, 실패), swap(짧은 흐림 교차, 차분한 설명).
- 비트 시각은 장면 cue 표에 두고 SRT 줄 시작에서 가져온다(녹음을 다시 맞추면 같이 옮긴다). 자막 글자는 화면에 띄우지 않는다(Premiere에서 넣음).
- 포즈 고르기: 줄 내용을 읽고 정한다. 물음표나 "왜" → think, 부정이나 "안 돼" → no, "제가", "직접" → me, "이거", "보시면" → point, 결과나 자랑 → smug.
  같은 포즈가 이어지는 줄은 묶고, 한 포즈는 최소 2초 정도.
- 배치: 한 번에 한 캐릭터, 상반신 크기(높이 400~480px), 자막 띠(y 950) 위 구석, 내용을 가리지 않게. 바라보는 쪽은 내용 쪽(`face`).
  같은 장면에 여러 번 꺼내지 않는다(사용자가 등신대, 캐릭터를 여러 번 지움). 뜻이 맞는 구간에만.
- 그림이 원래 보는 쪽은 `HFM.NATIVE`(sit, point, think, me = right, smug, no = left). 그림을 바꾸면 여기만 고친다.
- 효과음: flip, mirror는 swoosh, pop, hop은 pop으로 `hyperframes-sfx`가 놓는다.

## 타이밍
- 새 녹음에 맞출 때: 비트 cue를 SRT 시각으로 옮기고, 화면 전체 클립이 끼는 장면은 클립 뒤 cue를 클립 길이만큼 미룬다(장면은 클립 밑에서 계속 흐른다).
  자캐 beats도 같이 옮긴다. 그다음 효과음을 다시 뽑는다(`hyperframes-sfx`).
- 사용자가 맞춘 cue 값, `data-start`/`data-duration`은 관련 없는 움직임 수정 때 바꾸지 않는다.
- 수정 뒤에는 `npx hyperframes lint`만. 화면은 사용자가 Studio에서 본다.
