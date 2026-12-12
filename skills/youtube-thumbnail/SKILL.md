---
name: youtube-thumbnail
description: 유튜브 썸네일 시안 만들기와 편집. 저세상개발자 자캐 + 직접 그린 인포그래픽 + 굵은 한글 제목으로 15가지 형식(The Retention Lab "15 Thumbnail Formats")의 시안을 모두 만들고, Fabric.js 편집기(끌기, 크기, 회전, 형식별 글꼴과 제목 효과)로 고쳐 1920x1080 PNG로 뽑는다. 사용자가 "썸네일", "썸네일 시안/후보", "썸네일 형식", "썸네일 편집기", "제목 글꼴/효과"를 말할 때, 또는 발표(presentation 스킬)나 영상의 썸네일이 필요할 때 사용.
---

# 유튜브 썸네일 (Fabric.js 편집기)

## 철칙
- **처음엔 15가지 형식 시안을 모두** 만든다. 사용자가 고른 형식을 다듬는다.
- **보여 주기 전에 내가 먼저 본다.** 모아보기를 찍어 직접 보고 → 넘침, 겹침(제목이나 칩이 캐릭터 얼굴, 손을 가림), 잘림, 작은 글자를 고치고 → 다시 찍어 맞는지 확인한다. 그다음 **형식마다 어울리는 글꼴과 제목 효과를 다시 골라**(`LOOKS`) 한 번 더 찍어 확인한다. 이 두 번을 거친 다음에 사용자에게 보여 준다.
- **이미지는 저작권 걱정 없는 것만.** 저세상개발자 자캐(사용자 본인 캐릭터)와 직접 그린 SVG 인포그래픽, 도형만 쓴다. 사이트 캡처, 책 표지, 남의 그림과 사진은 쓰지 않는다.
- **글귀는 대본 원문에서만.** 짧게, 사용자가 준 말 그대로. 가운뎃점(·)과 대시(—, –, ─)는 쓰지 않는다.
- 사용자가 편집기를 열어 둔 탭은 건드리지 않는다(이동하면 저장 안 한 편집이 날아간다). 확인은 헤드리스 Chrome(Playwright)으로 따로 한다.

## 준비 (프로젝트마다 한 번)
1. Vite 프로젝트(presentation 스킬의 덱 등)에서 `npm i -D fabric playwright-core`.
2. `kit/`의 `fabric.html`, `fabric-editor.js`, `fabric-formats.js`, `fabric-build.js`, `vite-thumb-plugin.js`를 `thumbnails/`로, `topic-example.json`을 `thumbnails/topic-<이름>.json`으로, `example-card.svg`(또는 직접 그린 카드)를 `thumbnails/assets/`로 복사한다.
3. vite.config.js에 `import { thumbPlugin } from './thumbnails/vite-thumb-plugin.js'`, `plugins: [thumbPlugin()]`.
4. 캐릭터: `~\.hyperframes-studio\시로 파인튜닝\assets\dev\dev-<sit|point|think|smug|no|me>.png`를 `thumbnails/assets/`로 복사.
5. 글꼴은 `public/fonts/display/`(dev 서버에서 `/fonts/display/`)에 받아 둔다. 저장소에 올리지 않는다(`.gitignore`에 `public/fonts`). 무료 글꼴과 받는 곳:
   - Google Fonts(OFL): Black Han Sans, Do Hyeon, Jua, Gothic A1 Black 등
   - Pretendard Black: `cdn.jsdelivr.net/npm/pretendard` 의 OTF
   - 눈누(noonnu.cc)에 올라온 상업용 무료: G마켓 산스 Bold, SB 어그로 B, 여기어때 잘난체 등 woff
   - 옴니고딕(`/fonts/OmniGothic-055.ttf`)은 사용자 라이선스 글꼴
   `fabric-formats.js`의 `FONTS`가 이름과 경로를 정한다. 파일명이 다르면 거기를 고친다.

## 편집기
- `npm run dev` 후 `http://localhost:5173/thumbnails/fabric.html?t=<이름>`: 15가지 형식 모아보기. 위의 글꼴, 효과 칸을 고르면 15개 모두 바뀐다("형식별"은 기본값으로). "전부 PNG로 저장"은 `thumbnails/out/thumb-<이름>-<형식>.png` 15장.
- 하나를 누르면 편집 화면(`&f=<형식>`): 요소를 눌러 끌기, 모서리로 크기, 위 동그라미로 회전, 방향키 1px(Shift 10px), 가운데 맞춤 자석. 글꼴과 제목 효과는 **이 형식만** 바뀐다. Ctrl+S는 위치 저장, "PNG 저장"은 캔버스 그대로 PNG.
- 저장 위치(`topic-<이름>.json`): 위치는 `fedits[형식][레이어 id]`, 형식별 글꼴과 효과는 `looks[형식]`. 저장할 때마다 최신 파일을 읽어 이 창이 바꾼 것만 합치므로 모아보기와 편집 창을 같이 열어도 서로 덮어쓰지 않는다.
- 글귀와 색은 편집 화면 오른쪽 JSON 칸에서 고치고 "글귀 적용". 칸: `title`, `title_size`, `lead`/`emph`(제목을 앞말과 강조어로), `question`, `quote`, `number`/`unit`, `items`(이름과 색), `pick`, `left`/`right`, `card`, `zoom`, `bg`(배경 세 색).
- 형식의 배치 규칙은 `fabric-formats.js`의 `buildScenes`(레이어 목록), 그리는 법은 `fabric-build.js`.
- 직접 확인: Playwright로 모아보기를 열고 `#all`을 눌러 15장을 저장한 뒤 3x5 모아보기를 만든다. 1920x1080 원본과 함께 360px, 246px 폭(유튜브 목록 크기)에서도 제목과 큰 숫자가 읽혀야 한다.

## 제목 효과 (`STYLES`, fabric-build.js `titleObject`)
| 키 | 모양 | 어울리는 곳 |
|---|---|---|
| `clean` | 흰 글씨 + 노랑 강조어, 얇은 바깥 테두리(글자 크기 × .12, `paintFirst: 'stroke'`), 딱딱한 그림자 | 기본. 오늘코딩 채널 같은 깔끔한 느낌 |
| `extrude` | 기울임 -10도 + 갈색 입체 돌출 8겹 | 숫자 하나, `???`, 놀람 |
| `grad` | 노랑에서 주황 그라데이션 + 검정, 흰 두 겹 테두리 + 번진 그림자 | 사람 없이 제목이 주인공인 형식 |
| `band` | 라임 띠 위 검은 글씨 | 단색 바탕의 질문 |
| `arc` | 위로 휜 곡선 글자(한 줄만) | 따옴표 한 마디 |
| `heavy` | 예전 굵은 검정 + 흰 테두리 | 비교용. 글꼴 차이가 안 보이고 투박해서 기본으로 쓰지 않는다 |

글꼴은 굵은 고딕이 잘 읽힌다: G마켓 산스 Bold(깔끔), SB 어그로(힘, 기울임과 잘 어울림), 여기어때 잘난체(둥글고 귀여움), Black Han Sans(포스터).

## 15가지 형식과 기본 글꼴, 효과 (`LOOKS`)
참고 그림은 로컬에만 있다(`references/thumbnail-formats-15-*.jpg`, The Retention Lab 저작물이라 저장소에 올리지 않음). 우리 식 결과 예: `references/example-contact-sheet.png`.
| 번호 | 형식 | 우리 식 구성 | 글꼴, 효과 |
|---|---|---|---|
| 01 | Impossible | 카드 위로 말이 안 되는 노란 궤적 화살표, 놀란 자캐(no), 제목 | SB 어그로, extrude |
| 02 | Proximity | 큰 카드가 핵심 칩 바로 위에 닿기 직전, 밝은 바닥, 자캐 구경 | G마켓, clean |
| 03 | Lead text + emphasis | 제목 한 줄이 주인공, 강조어만 노랑, 아래 칩 줄 | G마켓, grad |
| 04 | Blur | 흐린 정답 칩 위에 `???`, 고민하는 자캐(think) | 잘난체, clean |
| 05 | Transformation | 하는 중인 자캐 + 두 줄 제목 + 초록 체크 | G마켓, clean |
| 06 | Poster | 직접 그린 풍경 한 장, 칩 물결, 자캐 작게 | Black Han Sans, clean |
| 07 | Conversation | 자캐 둘이 마주 보고 가운데 빛나는 칩 | G마켓, clean |
| 08 | Context question | 단색 바탕 질문 두 줄 + 점 격자 | SB 어그로, band |
| 09 | Two sides | 가운데 고민하는 얼굴, 양쪽 칩 둘, 위에 `???` | SB 어그로, extrude |
| 10 | Name | 주제 이름 두 줄(둘째 줄 노랑) + 자캐 + 필름 띠 | 잘난체, clean |
| 11 | Recreation | 노란 선 위 자캐 + 위로 휜 따옴표 한 마디 | 잘난체, arc |
| 12 | Title above | 위에 제목, 아래 화면을 채운 카드 | G마켓, grad |
| 13 | Outlier | 실루엣 무리를 노란 고리로 묶고 하나만 컬러 자캐 | SB 어그로, clean |
| 14 | Enhance | 카드 한 곳을 노란 원으로 짚고 큰 돋보기 원 | G마켓, clean |
| 15 | Mid action | 자캐 크게 + 숫자 하나 아주 크게 + 작은 설명 | SB 어그로, extrude |

자주 고친 것: 칩은 `chips` 레이어로 폭에 맞춰 늘어놓는다(고정 간격이면 긴 이름끼리 겹침). 양쪽 칩과 캐릭터 머리가 겹치면 칩을 올리고 캐릭터를 줄인다. 실루엣 무리는 포즈를 섞고 두 가지 색으로 번갈아야 덩어리로 안 뭉친다.

## 라이브러리를 고른 이유
- **Fabric.js 7**(채택): 브라우저 글자 렌더링이라 한글 띄어쓰기와 모든 글꼴이 정상. 바깥 테두리(`paintFirst`), 곡선 글자(`path`), 글자별 색(`styles`), 그라데이션, 그림자, 편집(선택, 끌기, 크기, 회전)이 한 라이브러리에 있다. 기본 기준점이 가운데라서 `FabricObject.ownDefaults.originX/Y`를 `left/top`으로 바꿔 쓴다.
- **PixiJS + pixi-filters**: 네온, 금속 경사면, 번쩍임 같은 필터 효과는 좋지만 편집 기능이 없다. 비교 페이지 `kit/lib-lab.html`.
- **modern-text**: 한글 띄어쓰기가 사라지고 OTF가 깨지고 테두리 뒤에 검은 상자가 생겨 쓰지 않는다.
- SVG/CSS 방식(`kit/html/`: thumb.js `outlined`, Moveable 편집기 editor.html, formats.js)은 예전 방식. 두꺼운 검정 테두리 때문에 글꼴 차이가 안 보였다. 예전 썸네일을 고칠 때만 쓴다(thumb.js의 `--t-*` CSS 변수로 효과를 고를 수 있다).
