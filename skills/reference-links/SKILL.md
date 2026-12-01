---
name: reference-links
description: 참고자료 정리 — 대본/메모 속에 섞여 있는 URL을 모두 뽑아 쿼리 파라미터를 지우고, 하나씩 실제로 열어 내용을 확인한 뒤 어울리는 한국어 제목을 붙여 `- 제목 URL` 한 줄 목록으로 정리한다. 사용자가 "참고자료 정리", "출처 정리", "링크 정리", "url 정리", "레퍼런스 정리", "파라미터 지우고 제목 붙여" 등을 말하며 URL이 들어간 대본·텍스트를 줄 때 사용.
---

# 참고자료 정리

대본이나 메모에 흩어진 URL을 출처 목록으로 만든다. 대본 본문은 고치지도, 요약하지도 않는다.

## 절차

1. **URL 추출**: 붙여넣은 텍스트에서 URL을 전부 뽑는다. 마크다운 링크 `[..](url)` 안의 URL도 포함한다.
2. **정규화**:
   - `?` 뒤의 쿼리 파라미터를 전부 지운다(`utm_source=chatgpt.com`, `pvs=21` 등). `#` 뒤 프래그먼트도 지운다.
   - **예외: YouTube `watch?v=ID`는 `v`만 남긴다** (`https://www.youtube.com/watch?v=ID`). `t`, `list`, `si` 같은 나머지는 지운다. `youtu.be/ID?si=..`는 `?` 뒤만 지운다.
   - **예외: 위키 `index.php?...&title=문서명`처럼 파라미터가 곧 문서 주소인 경우**는 `/wiki/문서명` 형태로 바꾼다(모바일 전환 등 나머지 파라미터는 버림).
   - 경로 뒤의 슬래시는 원문을 그대로 둔다. 페이지 번호 경로(`/2/`, `/2`)는 서로 다른 페이지이므로 별개로 취급한다.
3. **중복 제거**: 정규화한 결과가 같은 URL은 처음 나온 하나만 남긴다. 사용자가 여러 목록을 주고 "합쳐줘"라고 하면 이전 목록까지 합쳐 중복을 뺀다.
4. **하나씩 열어 확인**: 모든 URL을 실제로 연다. 추측으로 제목을 붙이지 않는다.
   - 먼저 WebFetch를 쓰고, 본문이 비거나 잘리면(JS 렌더링 페이지) 내장 브라우저(`mcp__Claude_Browser__navigate` + `get_page_text`)로 다시 연다.
   - YouTube는 WebFetch로 영상 제목만 확인해도 된다.
   - Reddit처럼 차단된 사이트, Notion처럼 인증이 필요한 링크는 억지로 열지 않는다. 제목은 URL 주소 문구로 붙이고, 응답 끝에 열지 못했다고 한 줄 적는다. Notion 개인 페이지 링크(`notion.so`, `app.notion.com`)는 목록에서 뺀다.
   - 여러 URL은 병렬로 한 번에 연다.
5. **한국어 제목**: 원제를 직역하기보다 내용에 맞는 자연스러운 한국어 제목을 붙인다.
   - 게임명·인명은 한국에서 통용되는 표기(하데스, 슬레이 더 스파이어, 아이작의 번제, 데릭 유 등)를 쓴다.
   - 같은 기사의 여러 페이지는 `(1부)`, `(2부)`처럼 구분한다.
   - GDC 강연은 제목 앞에 `GDC 2017`처럼 연도를 붙여도 된다(확인된 경우만).
   - 매체명, 저자, 요약은 넣지 않는다.

## 출력 형식

설명 없이 아래 형식의 목록만 낸다. 순서는 대본에 처음 나온 순서이고, 섹션 제목은 붙이지 않는다.

```
- Frostbite의 헤어 렌더링 및 시뮬레이션 https://www.ea.com/frostbite/amp/news/frostbite-hair-rendering-and-simulation-2
- 헤어 카드 생성기를 사용한 헤어 카드 및 LOD 생성 https://dev.epicgames.com/documentation/unreal-engine/creating-hair-cards-and-lods-using-hair-card-generator
- 언리얼 엔진의 헤어 물리 https://dev.epicgames.com/documentation/unreal-engine/hair-physics-in-unreal-engine---overview
```

- URL은 꺾쇠나 마크다운 링크로 감싸지 않고 제목 뒤에 공백 하나를 두고 그대로 붙인다.
- 열지 못한 링크가 있을 때만 목록 아래에 한 줄로 알린다. 예: `Reddit 링크는 접근이 막혀 URL 주소로 제목을 붙였습니다.`
- 사용자가 따로 요청하지 않으면 파일로 저장하지 않고 채팅으로만 답한다.
