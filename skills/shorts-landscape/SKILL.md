---
name: shorts-landscape
description: 세로 숏츠(1080x1920)를 먼저 만들고 롱폼용 '<제목> (가로)' 1920x1080 버전으로 옮기는 작업 절차. 새 숏츠를 Premiere 마스터에 넣기, (가로) 시퀀스 만들기, 186 규격(제목·자막·게임 라벨) 맞추기, Motion Canvas / manim 인포그래픽을 가로 레이아웃으로 다시 만들어 교체하기. 사용자가 "가로 버전", "(가로)", "롱폼으로", "숏츠 추가/넣어줘", "가로로 재배치" 등을 말할 때 사용.
---

# 세로 숏츠 → 가로(롱폼) 작업 지침

사용자는 **항상 세로 숏츠를 먼저 완성**하고, 그다음 같은 내용을 1920x1080 `<제목> (가로)`로 만든다.
세로 원본(시퀀스·클립·코드)은 **절대 바꾸지 않는다.** 가로는 사본에서만 작업한다.

## 위치
- 청크(세로·가로 작업의 기준, 같은 폴더여야 상대경로가 맞음): `F:\숏츠 편집\가로전환 1 (018-090)`, `2 (091-125)`, `3 (128-154)`, `4 (157-186)`.
  예전 통합 마스터 `베지에 곡선*.prproj`는 2026-10-19 사용자 요청으로 `F:\숏츠 편집\_안씀\`으로 옮겼다. 더 이상 쓰거나 고치지 않는다(아래 "마스터"는 해당 청크로 읽는다).
- 여러 (가로)를 이어 붙인 합본은 `shorts-compilation` 스킬(`합본 N.prproj`).
- 소스 폴더: `F:\숏츠 편집\베지에 곡선 소스\<번호> <제목>\` (내레이션은 `<제목> 내레이션.mp3`, 자막 `<제목> 자막.srt`).
- 도구와 상세 기록: 이 스킬의 `tools\` 폴더(`~\.claude\skills\shorts-landscape\tools\`)와 그 안의 `HANDOVER.md` (작업마다 새 절을 덧붙인다).
  현재 위치는 `F:\숏츠 편집`으로 두고 스크립트를 전체 경로로 부른다(아래 `relink.py` 같은 이름은 모두 이 폴더의 파일):
  `$T = "$env:USERPROFILE\.claude\skills\shorts-landscape\tools"; python -I "$T\relink.py" ...`
  2026-12-01까지는 `F:\숏츠 편집\_가로전환_도구\`에 있었다.
  작업 대상(청크·`_백업\`·소스 폴더)은 그대로 `F:\숏츠 편집\` 아래다.
- 번호 목록: `tools\export_list.json`. 중간 삽입은 `128-1`, `128-2`처럼 붙인다(기존 번호를 밀지 않음).
- 가로 규격 기준 시퀀스: 청크 4의 `노가다를 없애는 게임의 보상 설계법 (가로)` (186, 사용자가 직접 만든 것). 186 자체는 고치지 않는다.
- Motion Canvas: `~\WebstormProjects\examples\examples\anniversary` (가로 사본은 `*-landscape.ts/.tsx`).
- manim: `~\PycharmProjects\manim` (`.venv\Scripts\manim.exe`, 가로판은 `*_landscape.py`가 세로 클래스를 상속).

## 1. 새 세로 숏츠를 마스터에 넣기 (다른 프로젝트/zip에서 올 때)
1. zip은 새 빈 폴더에 푼다(`.venv`, `node_modules`, `Media Cache`, `__MACOSX` 제외). 맥 프로젝트는 **한글이 NFD**라 이름 비교 전에 NFC로 정규화한다.
2. 시퀀스가 쓰는 미디어를 계산(`seqmedia.py`)하고 소스 폴더 `<번호> <제목>\`으로 복사(내레이션 이름 규칙 적용).
3. `importseq.py <대상> <출력> <원본.prproj> <spec.json>`으로 시퀀스+미디어 항목을 새 번호 빈에 가져온다(ID 새로 부여, 경로를 Windows 경로로, 빈은 지정한 빈 바로 뒤). 마스터와 해당 청크 둘 다. 이어서 `seqrename.py`로 시퀀스 내부 이름(타임라인 탭에 보이는 이름)을 제목과 맞춘다.
4. 장면 코드가 함께 오면 anniversary/manim에 **덮어쓰지 않고** 추가(같은 이름이 다르면 보고). 타입 체크.
5. `export_list.json`에 번호 순서대로 추가.

## 2. (가로) 시퀀스 만들기와 186 규격
순서대로, 각 단계 출력은 `_백업\`의 임시 파일로 쓰고 마지막에 설치한다.
1. `landscape_all.py clone <청크> <out> --titles=<json>` — 시퀀스 복제, 1920x1080, 1차 재배치.
2. `fixlongform.py` — 제목을 한 줄·상단 중앙(y=146px)·롱폼 스타일로.
3. `textnorm.py <in> <out> <청크4>` — 제목·자막 블록을 186 템플릿으로 재구성(제목 전체 211로 통일 — 사용자 지정, 반투명 검은 박스, 공백 정리, 자막 하단 박스).
4. `capmerge.py <in> <out> <lo> <hi> --chars=24` — 쇼츠용으로 잘게 나뉜 자막을 6단어·24자 이내로 합치되 문장/어구 끝(. , ? ! … ~ : ; 다 요 죠 까 네)에서는 끊는다.
5. `graphicframe_all.py` — 모든 그래픽을 시퀀스 프레임으로(도형 잘림 방지). 4K 시퀀스는 `fix4k.py`.
6. `addlabels.py <in> <out> <청크4> --only=<번호들>` — 게임 영상 구간마다 왼쪽 위 **한국어 정발명** 라벨. 이름표는 `gametitles.json`(파일명→정발명). 근거 없는 녹화본은 넣지 않는다.
7. 검사: `textsurvey.py`, `specsurvey.py`, **`integrity.py`(hashes without data 0)**, **`portraitcheck.py`(세로 시퀀스가 가로 미디어를 쓰면 안 됨)**.

## 3. 인포그래픽(코드로 만든 영상) 가로판
- 세로 영상을 키워 채우는 것(177.8% cover)은 **위아래가 잘려서 안 된다.** 반드시 가로 렌더로 교체한다.
- **가로 레이아웃으로 실제 재배치**해야 한다. 세로 구성을 그대로 축소해 가운데 두는 것도, 화면을 줌아웃하는 것도 사용자는 원하지 않는다. 넓은 폭을 쓰도록(예: 수식/설명은 왼쪽 열, 그래프·캐릭터는 오른쪽에 크게) 다시 배치하되, **애니메이션 순서·길이·큐 타이밍은 세로와 동일**하게(싱크로율) 유지해 Premiere 컷 in point가 그대로 맞게 한다.
- 안전 영역: 제목 박스 아래(약 175px)~자막 위(약 950px). 게임 라벨은 (51,240)px 근처.
- Motion Canvas: `autoland.py <project>`로 `-landscape` 사본 → 장면별로 배치 수정 → `node output/landscape-export.cjs <project>-landscape 9013 --fps=60` (vite: `../../node_modules/.bin/vite --port 9013 --strictPort --host 127.0.0.1`, 기존 출력은 덮어쓰지 않음).
- manim: 세로 클래스를 상속한 `*_landscape.py`에서 배치 메서드만 오버라이드, 같은 play()/run_time. `-r 1920,1080 --fps 30`.
- HyperFrames: 세로 프로젝트 폴더를 `<이름> (가로)`로 복사 → 루트·서브 컴포지션 `data-width="1920" data-height="1080"`, 배치(CSS·좌표)만 다시 짜고 cue 표·`data-start`/`data-duration`·트윈 길이는 그대로. `npx hyperframes render --fps 60`, 기존 출력은 덮어쓰지 않음. 세부 원칙은 `hyperframes-house-rules` 스킬.
- Premiere 그래픽으로 짠 인포그래픽(마스크 상자·스티커 등)이 깨지면 `seqdump.py`로 좌표·키프레임·트랜지션을 읽어 Motion Canvas 장면으로 다시 만들고 `infoswap.py`로 그 구간 그래픽을 렌더 클립 하나로 교체(033 사례).
- 렌더 확인: 시트(프레임 타일)에 제목/자막 띠를 그려 겹침을 확인하고, 세로판과 같은 시점끼리 비교.

## 4. 교체(swap)
1. `offset.py <세로원본> <가로렌더>` → 오프셋. `mkswap.sh <세로> <가로> <offset> "<폴더>/<이름> 가로.mp4"` (길이 맞춤 + 원본 오디오).
2. 이미 시퀀스가 `… 가로.mp4`를 참조하면 파일만 교체(이전 파일은 `_백업\`에 복사). 처음이면 `landscape_all.py swap <in> <out> swap.json`.
3. swap은 세로와 공유하는 MediaSource를 먼저 분리한다(2026-10-18 수정). 그래도 **항상 `portraitcheck.py`로 세로 원본이 안 바뀌었는지 확인**. 문제가 있으면 `unshare.py --ref="_백업\베지에 곡선_2 (일괄 가로 전).prproj"`.

## 공통 규칙
- prproj는 gzip XML. **쓰기 전에 `_백업\`에 복사**, 쓰고 나면 `integrity.py`. 블롭(BinaryHash) 데이터가 빠지면 재수화.
- **프로젝트 파일을 쓰기 직전마다** Premiere 창 제목으로 그 파일이 열려 있는지 확인한다(사용자가 작업 중 직접 열 수 있음). 열려 있으면 그 프로젝트 파일과 사용 중 미디어는 쓰지 않는다. 닫을 땐 창 제목에 `*`가 없을 때만 `CloseMainWindow`, 있으면 사용자에게 저장 요청.
- 확인은 Premiere 프로그램 모니터 타임코드(클릭→숫자→Enter)로 세로/가로를 같은 시점에서 비교. textinputhost·DDPM 창이 앞에 오면 `open_application`으로 Premiere를 다시 앞으로.
- 쇼츠 화면에는 사용자가 요청하지 않은 텍스트·장식 추가 금지(가로판도 세로판의 요소만).
- **Motion Canvas 쇼츠(세로·가로 모두)는 알파 MOV로 내보내므로 뒷배경은 투명**(2026-11-22 사용자 지정, 이전의 "순검정 `#000000`"을 대체). 단색 `view.fill`을 쓰지 않고, `project.meta`의 `background`는 `rgba(0,0,0,0)`, Three 배경/클리어색도 투명(알파 0). 내보내기는 `project.meta`의 `rendering.exporter`를 `anniversary/mov-alpha`(`codec: prores4444`, `transparent: true`, `includeAudio: true`)로 — 렌더 설정 UI의 "Video (MOV, alpha)", 출력은 `output/<프로젝트>.mov`. 설명에 필요한 그림(방 배경 위 셀, 비교용 게임 스크린샷 등)이나 카드·패널 자체의 채움은 내용이므로 남긴다. manim은 여전히 `background_color = BLACK`(남색·짙은 회색 같은 "거의 검정" 금지).
- **세로 숏츠 고정 띠(제목·자막)는 항상 비워 둔다.** 완성본(`F:\녹음 (204)_3.mp4`, 1080x1920)에서 잰 치수, 위에서부터 px / Motion Canvas 중심 기준 y:
  - 상단 제목 박스: 146–434px (y −814 ~ −526). 2줄 제목, 글자 182–399px, 좌우 약 88–992px.
  - 하단 자막 박스: 1290–1505px (y +330 ~ +545). 1줄 자막 글자는 1366–1434px(y +406 ~ +474), 2줄이면 박스 전체.
  - 씬이 쓸 수 있는 영역: **y −510 ~ +315** (높이 약 825px, 중심 약 y −100). 도식·3D 뷰·스프라이트·화살표가 이 밖으로 나가면 축소하고 옮긴다. 제목 위(y < −830)와 자막 아래(y > +560)는 보조 요소만 둔다(2026-11-14 사용자 지정, 이전의 "y > +500 비우기"를 대체).
- 응답은 간결한 한국어로: 바뀐 것, 확인한 것, 남은 한계.
