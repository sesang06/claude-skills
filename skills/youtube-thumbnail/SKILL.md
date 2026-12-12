---
name: youtube-thumbnail
description: 유튜브 썸네일 시안 만들기. 영상 주제와 대본을 읽고 15가지 형식(The Retention Lab "15 Thumbnail Formats")을 기준(레퍼런스)으로 삼아 형식마다 참고 그림의 구도 규칙을 따르는 구상을 계획한 뒤, 형식마다 HTML을 새로 짜서 1920x1080 PNG로 뽑는다. 저세상개발자 자캐, 직접 그린 SVG, theSVG 브랜드 로고, 무료 스톡 사진을 쓰고 형식마다 글꼴과 제목 효과를 고른다. 사용자가 "썸네일", "썸네일 시안/후보", "썸네일 형식", "제목 글꼴/효과"를 말할 때, 또는 발표(presentation 스킬)나 영상의 썸네일이 필요할 때 사용.
---

# 유튜브 썸네일

## 철칙
- **레퍼런스는 The Retention Lab "15 Thumbnail Formats" 두 장이다. 모든 시안은 이 그림의 형식 규칙을 따른다.** 작업을 시작할 때마다 먼저 두 장을 열어 본다:
  - `references/thumbnail-formats-15-examples.jpg`: 실제 썸네일판 (MrBeast 등 실제 사례)
  - `references/thumbnail-formats-15-silhouette.jpg`: 구도만 남긴 실루엣판 (남색 바탕, 보라 실루엣, 노랑 강조)
  - 원본: theretentionlab.com/thumbnail (무료 자료). 남의 저작물이라 GitHub 저장소에는 넣지 않고 이 PC의 스킬 폴더에만 둔다. 파일이 없으면 작업 전에 사용자에게 두 장을 받아 그 자리에 저장한다.
  - 형식마다 지킬 구도 규칙은 아래 "15가지 형식" 표에 옮겨 두었다. 계획(PLAN.md)의 각 줄과 검토 때 이 표와 그림에 대 본다. 규칙을 벗어나면 이유를 PLAN.md에 적는다.
- **고정 템플릿에 글귀만 바꿔 끼우지 않는다.** 주제마다 15가지 형식 각각에 맞는 장면을 **그때그때 구상하고 계획한 다음**, 형식마다 HTML 파일을 새로 짠다. `kit/example-lang/`은 예시일 뿐 복사해서 쓰는 틀이 아니다.
- **보여 주기 전에 내가 먼저 본다.** 찍어서 직접 보고 → 넘침, 겹침(제목이나 로고가 캐릭터 얼굴, 손을 가림), 잘림, 작은 글자, 안 보이는 장식을 고치고 → 다시 찍어 확인한다. 그다음 **형식마다 어울리는 글꼴과 제목 효과를 다시 골라** 한 번 더 찍어 확인한다. 이 두 번을 거친 다음에 보여 준다.
- **웹 편집기는 만들지 않는다.** 고칠 때는 HTML을 직접 고쳐 다시 찍는다.
- **그림은 저작권 걱정 없는 것만:** 저세상개발자 자캐(사용자 본인 캐릭터), 직접 그린 SVG와 도형, theSVG 로고(주제를 가리키는 용도로만, 모양은 바꾸지 않음), Unsplash, Pexels, Pixabay 무료 사진. 사이트 캡처, 책 표지, 남의 그림은 쓰지 않는다. 받은 로고와 사진은 출처를 `assets/logos/SOURCES.md`, `assets/photos/SOURCES.md`에 적는다.
- **글귀는 대본 원문에서만.** 짧게, 사용자가 준 말 그대로. 가운뎃점(·)과 대시(—, –, ─)는 쓰지 않는다.

## 순서
1. **재료 모으기:** 대본에서 쓸 말(제목, 질문, 숫자, 인용 한 마디), 자캐 포즈(`~\.hyperframes-studio\시로 파인튜닝\assets\dev\dev-<sit|point|think|smug|no|me>.png`를 `thumbnails/assets/`로), 직접 그릴 인포그래픽 카드(`assets/*.svg`), 필요한 로고와 사진.
2. **구상 계획:** 참고 그림 두 장을 열어 보고, `thumbnails/<주제>/PLAN.md`에 표로 적는다. 칸: 형식, 이 주제로 구상(무엇이 어디에, 어떤 감정), 글꼴과 효과. 15개가 서로 다른 장면이 되게 하고, 주제와 안 맞는 형식은 억지로 채우지 말고 이유를 적는다.
3. **형식마다 HTML:** `thumbnails/<주제>/<번호>-<형식>.html`. 머리에 `../thumb.css`, `../base.css`, 끝에 `../kit.js`, `../thumb.js`. 그 안의 배치는 매번 새로 짠다.
4. **찍기:** dev 서버를 띄우고 `node thumbnails/render.mjs <주제> [파일 이름 일부...]` → `thumbnails/out/<주제>/<파일>.png`와 3열 모아보기 `contact.png`.
5. **보고 고치기 두 번** (철칙). 첫 번째 볼 때 참고 그림과 아래 형식 규칙에 맞는지부터 대 본다. 360px, 246px 폭(유튜브 목록 크기)에서도 제목과 큰 숫자가 읽혀야 한다.
6. 모아보기를 보여 주고, 사용자가 고른 형식을 다듬는다.

## 준비 (프로젝트마다 한 번)
- Vite 프로젝트(presentation 스킬의 덱 등)에서 `npm i -D playwright-core`. `kit/`의 `base.css`, `kit.js`, `render.mjs`, `thumb.js`, `thumb.css`를 `thumbnails/`로 복사.
- 글꼴은 `public/fonts/display/`(dev 서버에서 `/fonts/display/`)에 받아 둔다. 저장소에 올리지 않는다(`.gitignore`에 `public/fonts`). base.css의 `@font-face` 이름과 파일:
  - `Gmarket` GmarketSansBold.woff, `SBAggro` SBAggroB.woff, `Jalnan` Jalnan.woff (눈누 noonnu.cc의 상업용 무료 글꼴)
  - `BlackHanSans`, `DoHyeon` (Google Fonts, OFL), `PretendardBlack` (cdn.jsdelivr.net/npm/pretendard 의 OTF)
  - `OmniGothic` (`/fonts/OmniGothic-055.ttf`, 사용자 라이선스 글꼴)

## 재료 가져오기 (MCP)
- **로고: theSVG MCP** (`@thesvg/mcp-server`, 사용자 설정에 `thesvg`로 등록). 8천 개쯤의 브랜드, 클라우드 아이콘을 찾아 SVG를 준다. 브랜드마다 default, mono, light, dark, wordmark 판이 있다. 흰 원판이나 밝은 바탕에 올릴 때 default가 흰색이면(Go, Rust 등) `light` 판을 쓴다. MCP가 없으면 같은 곳에서 직접 받는다: `https://cdn.jsdelivr.net/gh/glincker/thesvg@v0.6.0/public/icons/<slug>/<판>.svg`. `thumbnails/assets/logos/<slug>.svg`로 저장하고 SOURCES.md에 라이선스(theSVG 표기)를 적는다(예: `kit/logos/SOURCES.md`).
- **사진: stock-images MCP** (`stock-images-mcp`, 사용자 설정에 `stock-images`로 등록). Pexels, Unsplash, Pixabay를 한 번에 찾고 받는다. 키는 사용자가 직접 발급해 Windows 사용자 환경 변수 `PEXELS_API_KEY`, `UNSPLASH_API_KEY`, `PIXABAY_API_KEY`에 넣는다(Claude는 키를 받거나 입력하지 않는다). 받는 위치는 `STOCK_IMAGES_DOWNLOAD_DIR`(없으면 `./downloads`). 받은 사진은 `thumbnails/assets/photos/`로 옮기고 작가, 출처 주소, 라이선스를 SOURCES.md에 적는다. Unsplash는 작가 이름 표기가 권장이다.
- MCP가 아직 안 뜬 세션(키를 넣은 직후 등)에서는 API를 직접 부른다. 키는 사용자 환경 변수에서 읽고 출력하지 않는다(PowerShell: `[Environment]::GetEnvironmentVariable('UNSPLASH_API_KEY','User')`, 헤더 `Authorization: Client-ID <키>`). `search/photos?orientation=landscape&query=...`로 후보를 찾아 작은 미리보기 모아보기로 직접 보고 고른다. 받을 때는 Unsplash API 규칙대로 그 사진의 `links.download_location`을 한 번 부르고, `urls.raw`에 `&w=1920&h=1080&fit=crop&q=82`를 붙여 받는다. PowerShell 5의 `Invoke-RestMethod`는 작가 이름의 한글, 폴란드어 글자 등을 깨뜨리므로 SOURCES.md를 확인한다.
- 사진은 글자와 다투지 않게 `.photo soft`(살짝 흐리게)로 깔고, 사진이 어두우면 `light`(덮개를 옅게)를 더한다. 사진 파일은 저장소에 올리지 않는다(예시 출처: `kit/example-lang/PHOTOS.md`).
- 키가 없으면 사진 없이 직접 그린 배경(그라데이션, SVG 풍경, 코드 카드)으로 만든다.

## base.css 부품
- **제목:** `<div class="title s-clean" style="top:..;font-family:SBAggro"><span class="w" style="font-size:150px">흰 글씨</span><span class="gold" style="font-size:200px">노란 글씨</span></div>`. 줄바꿈은 `<br>`, 왼쪽 맞춤은 `title l`(그리고 `left:`), 오른쪽은 `title r`. thumb.js가 SVG 글자로 다시 그린다(둥근 테두리, 효과).
  | 효과 | 모양 | 어울리는 곳 |
  |---|---|---|
  | `s-clean` | 얇은 테두리(.12) + 딱딱한 그림자. 흰 글씨에 노랑 강조 | 기본. 오늘코딩 채널 같은 깔끔함 |
  | `s-thin` | 더 얇은 테두리 | 작은 부제 |
  | `s-extrude` | 기울임 + 갈색 입체 돌출 | 숫자 하나, `???`, 놀람 |
  | `s-grad` | 노랑에서 주황 그라데이션 + 굵은 테두리 | 사람 없이 제목이 주인공 |
  | `s-ink` | 테두리 없는 검은 글씨 | `.band`(라임 띠) 위 질문 |
  | `s-heavy` | 예전 굵은 검정 + 흰 테두리 | 쓰지 않음(글꼴 차이가 안 보이고 투박) |
  글꼴: G마켓(깔끔), SB 어그로(힘, 기울임과 잘 맞음), 잘난체(둥글고 귀여움), Black Han Sans(포스터).
- **로고:** `.chip`(색 알약 + 흰 원 속 로고 + 이름, `--c`로 색, JS처럼 밝은 색은 `ink`), `.row`(칩 한 줄, 너비를 넘지 않게 글자 크기로 맞춤), `.disc`(흰 원판 속 로고), `.logo`(로고만).
- **바탕:** `.bg`(직접 그라데이션), `.fade`(아래 어둡게), `.photo`(스톡 사진, 왼쪽을 어둡게 덮음, `soft` 흐리게, `light` 덮개 옅게), `.glow`.
- **기타:** `.dev`(자캐), `.svgcard` + `data-svg="../assets/x.svg"`(kit.js가 인라인으로 넣어 SVG 글자에 웹폰트가 먹게), `.bubble`(말풍선, `--tail`로 꼬리 위치), `.band`(라임 띠).

## 15가지 형식 (참고 그림의 규칙을 기본으로 따른다)
**시작할 때마다 참고 그림 두 장을 먼저 열어 본다:** `references/thumbnail-formats-15-silhouette.jpg`(구도만 남긴 실루엣판), `references/thumbnail-formats-15-examples.jpg`(실제 썸네일판). The Retention Lab 저작물이라 저장소에는 없고 이 PC의 스킬 폴더에만 있다. 없으면 사용자에게 받아 그 자리에 둔다. 구상(PLAN.md)과 검토 때 형식마다 아래 규칙을 하나씩 대 보고, 어긋나면 고치거나 이유를 PLAN.md에 적는다.

**모든 형식 공통 (실루엣판에서 읽은 것)**
- 볼 곳은 하나. 주인공(사람이나 사물) 하나와 강조 하나만 크게 둔다.
- 바탕은 어둡고 단순하게(짙은 남색, 보라), 강조색은 노랑 하나. 나머지는 차분한 한 가지 색.
- 글자는 1~3단어, 많아야 두 줄. 굵은 고딕(기울임이 잘 어울림), 흰 글씨에 강조 한 단어만 노랑. 글자가 없는 형식은 넣지 않는다.
- 사람이 나오면 얼굴과 표정을 크게, 화면 한쪽(왼쪽이나 오른쪽 3분의 1)에 둔다. 우리는 사람 대신 자캐.

| 번호 | 형식 | 구도 규칙 (참고 그림) | 글자 | 우리 식으로 옮기는 법 |
|---|---|---|---|---|
| 01 | Impossible | 말이 안 되는 동작이나 결과를 노란 궤적, 화살표로 그려 보인다(공이 휘어 골대로, 샌드백 위 공중제비). 놀란 얼굴이 한쪽에 크게 | 없거나 아주 짧게 | 자캐(no, 놀람) 크게 + 노란 궤적이 말이 안 되게 움직이는 장면 |
| 02 | Proximity | 큰 것이 작은 것에 닿기 직전(발 아래 큐브, 바나나 껍질). 그 틈이 핵심. 바탕 단순 | 없음 | 큰 물체와 작은 대상 사이 틈을 화면 가운데에. 틈을 가리지 않는다 |
| 03 | Lead text + emphasis | 사람 없이 글자가 주인공. 작은 앞말 + 아주 큰 강조어 하나, 강조어의 글자 하나를 그림으로 바꾸거나 꾸민다(SU/CASE의 사람, Flow의 불꽃) | 앞말 작게, 강조어 크게 | 강조어 한 글자 자리에 로고나 아이콘을 넣는 식의 꾸밈 |
| 04 | Blur | 정답을 흐리게(모자이크) 가리고 `???`. 가려진 것 = 별처럼 궁금증. 순위 배지 같은 맥락 표시 | `??? ` 또는 "The worst..." 같은 짧은 말 | 흐린 로고, 흐린 카드 + `???`, 고민하는 자캐 |
| 05 | Transformation | 하는 중인 사람(운동, 작업)이 한쪽, 반대쪽에 굵은 글자 2~3줄, 한 줄만 노랑. 초록 체크 | 2~3줄, 한 줄 노랑 | 자캐가 하는 중인 포즈 + 결과를 말하는 2~3줄 + 체크 |
| 06 | Poster | 영화 포스터 같은 한 장면. 풍경 속 사람, 분위기가 전부 | 없음 | 직접 그린 풍경이나 스톡 사진 속 작은 자캐 |
| 07 | Conversation topic | 두 사람이 양쪽에서 가운데를 본다. 가운데에 빛나는 이야깃거리 하나(동전, 해) | 없음 | 자캐 둘(하나는 좌우 반전) + 가운데 빛나는 물체(로고 등) |
| 08 | Context question | 사람 없음. 진한 보라 단색, 왼쪽에 짧은 질문(흰 글씨에 노랑, 기울임), 오른쪽에 단순한 점 3x3 | 질문 한 줄 | 단색 바탕 + 질문 + 단순한 반복 무늬(점, 로고 격자) |
| 09 | Head with two sides | 가운데 고민하는 사람(손으로 턱), 위 양쪽에 고를 것 둘(국기, 애플과 윈도), 머리 위 `???` | `???`만 | 자캐(think) 가운데 + 양쪽 칩 둘 + `???` |
| 10 | Name | 사람 옆모습이 한쪽에 크게, 반대쪽에 이름을 두 줄로 크게. 작은 맥락 표시(방송 이름), 필름 띠 장식 | 이름 두 줄 | 주제 이름 두 줄 + 자캐 옆모습 + 필름 띠 |
| 11 | Recreation | 유명한 장면, 게임을 현실에서 다시 만든다(인생 게임판 위 사람, 노란 선 위를 걷는 사람). 따옴표 한 마디 | `"한 마디"` | 대본 속 장면을 자캐로 재연 + 따옴표 인용 |
| 12 | Title about head | 위에 큰 제목, 아래는 화면을 꽉 채운 풍경, 그림(강 항공 사진) | 제목 한 줄 | 위 제목 + 아래 가득 찬 카드나 사진 |
| 13 | Outlier | 똑같은 무리를 노란 고리로 묶고, 떨어져 있는 하나만 다르게(색, `?`). 위에 짧은 질문 | `SMARTEST?` 같은 한 단어 | 같은 색 실루엣 무리 + 노란 고리 + 컬러 자캐 하나 |
| 14 | Enhance circle | 장면 속 한 곳을 원(돋보기 아이콘)으로 짚고 빨간 화살표로 가리킨다. 숨은 것을 보여 준다. 작은 라벨(INSIDE!) | 라벨 한 단어 | 카드 한 곳을 노란 원으로 짚고 큰 원에 확대 |
| 15 | Mid action with reference | 사람이 표정 짓는 순간을 크게, 반대쪽에 큰 숫자나 알려진 이름(60 MINUTES, the office) | 숫자 하나 + 작은 설명 | 자캐 크게 + 대본 속 숫자 아주 크게 + 작은 설명 |

자주 고친 것: 칩 한 줄이 화면 밖으로 나감(글자 크기와 간격을 줄임), 로고나 칩이 캐릭터 머리에 겹침(캐릭터를 줄이거나 옮김), 어두운 바탕 위 어두운 장식이 안 보임(밝게), 실루엣 무리가 한 덩어리로 뭉침(포즈를 섞고 두 색으로 번갈아), 노을 하늘이 산에 가려짐(그라데이션을 위쪽에 몰기).

## 해 보고 버린 것
- **Fabric.js 웹 편집기**(끌기, 크기, 형식별 글꼴): 사용자가 웹 편집은 필요 없다고 해서 뺐다. 형식을 고정 장면 목록으로 두는 방식이라 주제마다 새로 구상하는 데도 안 맞았다.
- **modern-text**: 한글 띄어쓰기가 사라지고 OTF가 깨지고 테두리 뒤에 검은 상자가 생긴다.
- **PixiJS + pixi-filters**: 네온, 금속, 번쩍임은 좋지만 정지 썸네일에는 과하다. 필요하면 그 형식 하나만 따로 쓴다.
- 굵은 검정 + 흰 테두리(`s-heavy`)만 쓰던 예전 방식: 글꼴 차이가 안 보여서 효과를 고르는 방식으로 바꿨다.
