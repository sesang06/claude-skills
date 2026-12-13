# 숏츠 → 롱폼(가로) 전환 작업 인수인계

작성: 2026-10-17 (Claude Code 세션). 프로젝트: `F:\숏츠 편집\베지에 곡선_2.prproj`

## 1. 목표와 원칙
- 각 숏츠 시퀀스 `<제목>` 옆에 `<제목> (가로)` (1920×1080) 시퀀스를 두고, 코드로 만든 인포그래픽(Motion Canvas `anniversary` / manim)을 **가로 레이아웃으로 다시 렌더**해서 `(가로)`에만 교체한다.
- 원본 숏츠 시퀀스와 원본 코드는 건드리지 않는다. 가로 사본은 `*-landscape` / `*_landscape.py`로 새로 만든다. 예외: 사용자 요청으로 초창기 PNG 시퀀스 오버레이(018/025/027/032)와 021 kart는 **세로 원본도** 재렌더본으로 교체했다.
- Premiere GUI가 아니라 **`.prproj`(gzip XML)를 직접 편집**한다. 이 세션에는 화면 조작 도구가 없어서, Premiere 화면 확인은 사용자 스크린샷에 의존한다.
- 기준 시퀀스: 사용자가 직접 만든 **`노가다를 없애는 게임의 보상 설계법 (가로)`** (186).

## 2. 현재 상태
| 구간 | 상태 |
|---|---|
| 018~098 | 가로 렌더 교체 완료, 사용자 확인 완료(085까지 명시 확인) |
| 100~186 | 가로 렌더 대부분 생성, **프로젝트 swap 미적용** |
| 전체 (가로) 50개 | 자막 텍스트 복구, 롱폼 제목(한 줄, 상단 중앙), 게임 제목 언급 위치, 텍스트 그래픽 1920×1080 프레임 분리 완료 |
| 스타일 | 이름 정리, 세로 자막 최신 스타일로 통일 완료 (아래 4절) |

### 100~186 남은 작업
- 렌더 산출물: `C:\Users\sesan\WebstormProjects\examples\examples\anniversary\output\landscape-exports\*-landscape.mp4`
- 렌더 완료: fps-raycast, raycasting, proc-anim, flowfield, pixel-art, risk-reward, matchmaking, waves, netcode, game-feel-corrections, mario-horizontal-movement-short, lag-compensation-short, speed-perception, path-manipulation-short, game-audio-effects-short, voxel-dual-contouring-short, health-recovery-short (+ 이후 대기열: world-scale, smoke-techniques, input-randomness, heel-height, mc-biomes — 로그 확인 필요)
- **렌더 실패 → 재시도 필요**: pokemon-save-system-short(3600프레임 후 오류), grass-rendering-pipeline-short, reflection-techniques-short, interior-mapping-short, destructible-wall-short, hair-card-short, doorway-collision-short. 대부분 `Failed to fetch dynamically imported module` → vite 서버 재시작 후 재시도, 그래도 실패하면 해당 `*-landscape.tsx` 컴파일 오류 확인.
- raycasting(105): 정사각형 장면이라 1920×1080으로 바꾸면 위아래가 잘림 → **교체하지 않고** 현재 정사각형 맞춤 배치 유지하기로 함. proc-anim도 같은 기준으로 판단 필요.
- 각 렌더는 **레이아웃 확인(시트)** 후 **오프셋 측정 → 길이·오디오 맞춘 파일 생성 → swap** 순서.
- manim: 128(Skybox/Worley/MinecraftClouds), 143(InteriorMappingCubeNet)은 16:9 프레임만 바꾼 `*_landscape.py` 미리보기만 렌더됨(`*_preview.mp4`). 배치 확인 후 1920×1080 본 렌더 필요.
- 139는 `(가로)` 시퀀스 없음. 130 forward-view-camera, 080 dead-zone/smooth-follow, 075 Perlin은 원래 가로라 작업 불필요. 186은 기준 시퀀스(사용자 제작).
- 사용자가 만든 기존 가로 Motion Canvas 프로젝트(dead-zone, smooth-follow, proc-anim, fps-raycast, raycasting, mario-horizontal-movement…)는 새로 만들기 전에 재사용 검토. 단 mario-horizontal-movement는 숏츠판과 내용이 다른 이전 버전이라 숏츠 장면 기반 가로판을 새로 만듦.

## 3. 표준 절차 (한 숏츠)
1. `python codeuse.py <번호>` — 코드 미디어 목록과 `(가로)`에서의 사용 구간.
2. 가로 렌더 만들기
   - Motion Canvas: `python autoland.py <project>` (장면·크기 상수 있는 모듈 재귀 복사, 1080/1920 치환) 또는 `mkland.py`/`commonswap.py`. 렌더: anniversary 폴더에서 `node output/landscape-export.cjs <project>-landscape 9013 --fps=60` (vite는 `../../node_modules/.bin/vite --port 9013 --strictPort --host 127.0.0.1`).
   - manim: 원본 클래스를 상속하고 config를 1920×1080 / 16×9로 바꾼 `*_landscape.py`. `.venv/Scripts/manim.exe -r 1920,1080 ...`.
3. `bash sheet.sh <video> out.jpg`로 레이아웃 확인 (가로에 맞게 실제로 배치를 고칠 것 — 사용자 요구).
4. `python offset.py <세로원본> <가로렌더>` → 오프셋 측정. `bash mkswap.sh <세로원본> <가로렌더> <offset> "<폴더>/<이름> 가로.mp4"` (길이 맞춤 + 원본 오디오 mux). `cmp.sh`로 프레임 비교.
5. Premiere: 창 제목에 `*`가 없으면 `CloseMainWindow`로 종료, 있으면 **사용자에게 저장·종료 요청**. `_백업`에 복사.
6. `python landscape_all.py swap <in> <out> swap.json` (`--portrait`면 세로 원본에 교체·Motion 유지). 항목 이름은 파일명과 다를 수 있음(예: `kart.mp4` → `kart_001.mp4`).
7. **`python integrity.py <out>` 필수** — "hashes without data 0" 확인. 0이 아니면 `rehydrate.py`.
8. 프로젝트 교체 후 Premiere 다시 열기.

## 4. 스타일 (2026-10-17 정리)
- 자막 트랙 스타일: **세로 자막**(구 '폰트 크기 조절', 142~186 기준, 글자 70) / **가로 자막**(구 '가로형 텍스트 자막').
- 텍스트: **세로 제목 / 가로 제목**, **세로 게임제목 / 가로 게임제목**. 옛 스타일은 `(구)` 접두어(썸네일·녹음 작업 시퀀스만 사용).
- 가로 제목: 한 줄(CR→공백), 텍스트 레이어 위치 (0.5, 146px), 비율 30%, 클립 Motion·벡터 모션은 기본값.
- 가로 게임제목: (51px, 240px), 클립 Motion·벡터 모션 기본값.
- 가로 자막: 세로 자막 데이터에서 세로 전용 위치 오프셋(float, `CAP_PAT` 뒤)을 0으로.
- 미완: 018~140 세로 자막은 글자 크기만 최신(70)으로 맞춤. 최신에만 있는 서식 필드(그림자/배경 추정)와 018의 위치 필드는 바이너리 재구성이 필요해 미적용.

## 5. 함정 (반드시 읽을 것)
- **BinaryHash**: 바이너리(자막·텍스트·스타일)는 해시당 한 번만 데이터가 저장되고 나머지는 빈 참조. 데이터 담긴 요소를 바꾸면 참조들이 고아가 됨 → (1) 자막 2171개가 빈칸이 됨, (2) "프로젝트 손상" 으로 열리지 않음. 수정한 데이터에는 새 해시(무작위 12바이트 + `len+12` 8자리 hex), 쓰기 후 `integrity.py`/`rehydrate.py`.
- **교체 미디어 메타**: 복제한 Media는 RelativePath(여러 개), VideoStream FrameRect, CodecType, `IsNumberedStills`(PNG 시퀀스) 를 새 파일에 맞춰야 함. 안 그러면 Media offline. 길이·오디오도 원본과 맞출 것.
- **PNG 시퀀스는 Premiere가 30fps로 해석** — `.mov`로 바꿀 때 30fps로 인코딩해야 타이밍 유지(일부는 클립 속도 200%).
- **그래픽 프레임**: 세로에서 복사된 텍스트 그래픽은 세로와 MasterClip/Media(1080×1920)를 공유 → 가로에서 텍스트가 잘리고 중심선이 어긋남. `graphicframe.py`로 가로 전용 1920×1080 사본을 만들어 연결함.
- 이전 세션의 `fix_caption`(landscape_all.py)은 위 해시 문제를 일으킨 코드 — 재사용 금지.
- Premiere에 저장 안 된 변경(`*`)이 있으면 절대 파일을 쓰지 말 것.
- 프로젝트가 커져(압축 해제 약 111MB) 열기가 느림. 필요하면 (가로) 시퀀스를 별도 롱폼 프로젝트로 분리 제안.

## 6. 파일 위치
- 스크립트: 이 폴더. 모두 `landscape_all.py`를 같은 폴더에서 읽음.
  2026-12-01 `F:\숏츠 편집\_가로전환_도구`에서 claude-skills 저장소의 `skills\shorts-landscape\tools\`로 옮김
  (`~\.claude\skills\shorts-landscape\tools\`로 접근). 아래 기록의 옛 경로는 이 폴더로 읽는다.
- 백업: `F:\숏츠 편집\_백업\베지에 곡선_2 *.prproj` (단계별). 손상본: `... CORRUPT-after-stylefix.prproj`, 복구본: `... repaired.prproj`(현재 프로젝트와 동일).
- 교체 파일: 각 숏츠 소스 폴더의 `* 가로.mp4`, `* 가로.mov`, `*.mov`(세로 재렌더), `kart_001 재렌더.mp4`.
- Motion Canvas: `C:\Users\sesan\WebstormProjects\examples\examples\anniversary\src\projects\*-landscape.ts`, `src\scenes\**\*-landscape.tsx`.
- manim: `C:\Users\sesan\PycharmProjects\manim\*_landscape.py`.
- 메모리: `C:\Users\sesan\.claude\projects\F--youtube-source\memory\shorts-landscape-conversion.md`.

## 7. 2026-10-17 밤 추가 작업: 프로젝트 분할 + 자막 서식 통일

### 프로젝트 분할 (프리미어가 너무 느려서)
- 마스터 `베지에 곡선_2.prproj`(압축 해제 ~111MB)는 그대로 두고, 번호 순서로 쪼갠 **작업용 프로젝트 4개**를 `F:\숏츠 편집\`에 만들었다 (미디어 경로가 상대경로라 같은 폴더에 둬야 함).
  | 청크 | 파일 | 포함 숏츠 |
  |---|---|---|
  | 1 | `가로전환 1 (018-090).prproj` | 018~090 (16개) — **자막 서식 통일 완료·저장됨** |
  | 2 | `가로전환 2 (091-125).prproj` | 091~125 (15개) — 대기 |
  | 3 | `가로전환 3 (128-154).prproj` | 128~154 (15개, 145 두 개) — 대기 |
  | 4 | `가로전환 4 (157-186).prproj` | 157~186 (6개) — 대기 |
- 도구: `python splitproject.py <in.prproj> <out.prproj> <lo-hi|n,n,...>` — 해당 번호 빈 + `_공용`,`_라이브러리`만 남기고 도달 불가능 객체를 제거(GC), 고아 BinaryHash는 입력 프로젝트에서 복원, `OpenSequenceGuidList` 탭 항목 정리. 입력은 수정 안 함. `integrity.py` 통과 확인(dangling 1건 `Second`은 원래부터 있던 것).
- 프리미어가 열 때 청크에 "복구된 클립" 빈(정지 이미지 6개)을 자동 생성한다. 무해.
- **주의: 청크에서 한 수정은 마스터에 자동 반영되지 않는다.** 청크 단위로 작업·내보내기를 하고, 필요하면 나중에 마스터와 다시 합치는 도구가 필요하다.

### 자막 서식 통일 (186(가로) 기준) — 중요 발견
- 186(가로) 자막 블록은 최신 서식이다: 개별 세로 오프셋 필드(`CAP_PAT`)가 **없고**, 트랙 스타일 '가로 자막'의 기본 위치(하단)와 **검은 둥근 배경 박스**를 따른다.
- 018~140의 옛 자막 블록은 오프셋 필드를 0으로 만들면 **화면 중앙**에 놓이고 배경 박스도 없었다. (설문 `specsurvey.py`가 "OK"라고 해도 시각적으로는 다름.)
- 바이너리를 직접 재구성하려 했으나(`capgen.py`) 텍스트 길이뿐 아니라 글자 수 등에 따라 헤더 패딩이 달라져 일반 규칙으로 못 만들었다 → **프리미어 GUI로 해결**: 시퀀스를 열고 → `\` 로 전체 보기 → 자막 행(C1)을 마키 선택 → Properties의 Track Style을 '세로 자막'으로 바꿨다가 '가로 자막'으로 되돌린다. 프리미어가 자막 블록을 네이티브로 재생성한다 (하단 위치 + 박스).
- 청크 1의 16개 (가로) 모두 적용·저장 완료. 검증: 각 시퀀스의 자막 블록 중 옛 서식(`CAP_PAT` 포함)이 0개.
- **청크 2~4 (091~186)는 아직 이 절차를 적용하지 않았다.** 142~186은 세로 원본이 이미 최신 서식이라 이미 맞을 가능성이 있으니 먼저 눈으로 확인. 

### GUI 절차 메모 (이 세션에서 쓴 좌표, 1456x819 기준, Premiere 2026 한국어 UI, 프로젝트 패널 좌하단)
- 루트 목록으로 돌아가기: 패널 경로 왼쪽 폴더 아이콘 `(13,416)`. (**`(113,431)`은 '검색 저장소 만들기'이니 누르지 말 것**)
- 빈 더블클릭 → 안에서 `(가로)` 시퀀스 더블클릭(행 위치는 빈마다 달라 줌으로 확인).
- 자막 마키: 시퀀스 열고 타임라인 빈 곳 클릭 → `\` → 드래그 `(1140,462)→(530,440)`.
- Track Style 드롭다운 `(1285,428)`, 목록의 '세로 자막' `(1230,645)`, '가로 자막' `(1230,512)`.

### 새 도구
`splitproject.py`, `specsurvey.py`(제목/게임제목/자막 규격 설문), `capcmp.py`·`capanalyze.py`·`capgen.py`(자막 블록 비교·분석 — capgen은 일반 재구성에는 쓸 수 없음).

## 8. 2026-10-18: 바이너리 서식 블록을 XML에서 직접 편집 (fb.py)
- 자막(FormattedTextData)·텍스트 그래픽(소스 텍스트 StartKeyframeValue) 블록은 12바이트 헤더(크기, 0, 매직 `44 33 22 11`) + 표준 FlatBuffer.
- `fb.py`: 스키마 없이 읽어 트리(Table/Str/Vec/Raw)로 만들고, 다시 FlatBuffer로 직렬화. 청크 1의 블록 1975개 전부 왕복 시 트리 동일(`fbcheck.py`). 프리미어가 재직렬화한 블록을 정상 인식함을 확인.
- 저장 시 새 BinaryHash = 무작위 24hex + `len+12`(8hex). 쓰기 후 orphan 재수화 + `integrity.py`.
- `titlefix.py <in> <out> <186이 든 프로젝트> [lo hi]`: 제목 텍스트 레이어 루트에 186의 배경 필드 17(검정)·18(켜짐)·20(크기 63.77)·34(모서리 100)를 넣음 (불투명도 75는 기본값). 청크 1의 16개 적용 완료.
- `capmerge.py <in> <out> [lo hi] --chars=24`: (가로) 자막을 이어 붙임. 문장/어구 끝(. , ? ! … ~ : ; 또는 다·요·죠·까·네로 끝)에서는 끊고, 6단어·24자(한 줄 한계, 글자 약 65px, 자막 영역 1536px)·간격 0.25초 이내만 합침. 청크 1: 780 → 489개.
- 자막 블록 구조: 루트[0][0] = 런 벡터, 런[0] = 텍스트. 옛 서식 → 최신 서식은 최신 블록(청크 1의 자막)을 템플릿으로 텍스트만 바꿔 만들 수 있으므로, 청크 2~3의 옛 자막도 GUI 없이 XML로 바꿀 수 있다(아직 스크립트는 안 만듦).

## 9. 2026-10-18 오후: 4개 청크 전체 정규화 (XML 직접 편집, GUI 없음)
- `textnorm.py <in> <out> <186 기준 프로젝트>`: 제목은 186 제목 블록을 복제해 텍스트만 교체(흰 부분 194.72 / 노란 부분 211.34, 배경 박스, 공백 한 칸). 자막은 186 자막 블록(최신 서식: 하단, 검은 박스)을 복제해 텍스트만 교체 → 청크 2~4의 옛 서식 자막도 변환됨. 그 외 텍스트는 공백만 정리(이중 공백, 줄바꿈 주변 공백, 앞뒤 공백). 186은 기준이라 제외.
- `capmerge.py --chars=24`를 청크 2~4에도 적용 (642→492, 601→454, 266→207). 청크 1은 이전에 적용(780→489).
- `graphicframe_all.py`: 도형 등 **모든** 그래픽 클립을 (가로) 전용 1920×1080(018은 3840×2160) 프레임으로 분리 → 빨간 사각형 같은 도형이 잘리던 문제 해결. 위치는 수학적으로 그대로 유지됨.
- `textsurvey.py`: 4개 청크 전부 186 기준과 차이 0 확인. `integrity.py` 4개 모두 정상.
- 백업: `_백업\가로전환 N before-textnorm / before-graphicframe-all / before-capmerge / before-titlefix`.

## 10. 2026-10-18 새벽: 098 아이작 특수방 수정 + 게임 출처 라벨(한국어 정발명)
### 098 isaac-gen
- 사용자 규칙: **모든 특수 아이콘 방(보스·보물·상점·주사위)은 1x1 방에만** 생긴다. `common/isaacVisuals.tsx`(원본)와 `isaacVisuals-landscape.tsx` 둘 다 수정: 특수방 후보 = 1칸짜리 막다른 방. 4개가 안 나오면 실제 게임처럼 다음 시드로 맵을 다시 생성(`generateIsaacFloor` → `generateFloorOnce(seed+n)`). 기존 시드 맵은 1칸 막다른 방이 3개뿐이라 맵 모양이 바뀜(방 14→15, 단계 49→62, `assignSpecials` 큐 안에 확장이 끝남).
- 재렌더 `output/landscape-exports/isaac-gen-landscape.mp4` (이전: `.before-dicefix.mp4`, `.dicefix1.mp4`). 프로젝트가 이미 `098…\isaac-gen 가로.mp4`를 참조하므로 그 파일만 `mkswap.sh`로 교체(오프셋 0). 이전 파일: `_백업\098 isaac-gen 가로 before-dicefix.mp4`. 세로 원본 isaac-gen.mp4는 재렌더 안 함.
### 게임 라벨
- 186 등 사용자가 만든 라벨: 위치 (51/1920, 240/1080), 텍스트 레이어 비율 100, 게임 영상 구간과 같은 길이, 같은 게임 연속 클립은 하나로, 스톡/밈/코드 렌더/커미션 그림엔 없음.
- `gametitles.json`: 영상 파일명 → 한국어 정발명. 여기 있는 파일만 라벨이 붙는다(근거가 약한 녹화본은 일부러 뺌: 격투게임 히트박스 녹화, 포켓몬 세이브 화면 녹화, Hair Clipping, RNG Basics, 2026-06-14 녹화).
- `addlabels.py <in> <out> <186 든 프로젝트>`: 186 라벨 클립(그래픽 마스터 포함)을 한 번 가져와서 구간마다 복제(텍스트 fb.py, Start/End, 클립 Out). 트랙은 게임 클립보다 위·제목보다 아래의 빈 트랙, 없으면 맨 위에 새 비디오 트랙 추가. 라벨이 이미 있는 시퀀스(154·157·161·170·180·186)는 건너뜀.
- `fix4k.py`: 4K 시퀀스(018)에서 제목·라벨 그래픽 프레임을 3840×2160으로, 비율을 2배(30→60, 100→200). 018 제목이 작게 보이던 것도 이걸로 고침.
- 조사 도구: `gamesurvey.py`, `gamedump.py`, `labeldump.py`, `labeltrack.py`. 백업: `_백업\가로전환 N before-gamelabels`, `가로전환 1 before-fix4k`.

## 11. 033 (가로) 메모리 인포그래픽을 Motion Canvas로 재제작
- 세로판 14.23~50.70초는 Premiere 그래픽(마스크 상자 2개 + 내장 이미지 + 잘난체 스티커 + 화살표)이라 자동 재배치로는 상자가 겹치고 내용이 잘렸다.
- `anniversary/src/scenes/gamepad-memory-landscape.tsx` (+ `projects/gamepad-memory-landscape.ts/.meta`, 소재 `src/images/gamepad-memory/`, 폰트 `src/fonts/Jalnan.ttf`): 세로 좌표(1080×1920)를 0.9배로 가로 중앙에 옮기고, 클립 경계·0.167초 디졸브·회전 퇴장·화살표 키프레임을 033 타임라인 절대 시각 그대로 재현(시간 신호 하나로 구동, 결정적).
- 렌더 `output/landscape-exports/gamepad-memory-landscape.mp4` → `033…\gamepad-memory 가로.mp4`.
- `infoswap.py <in> <out> <시퀀스> <렌더> <t0> <t1> --keep=… --place=파일:x:y:비율[:회전]`: 구간 안 그래픽 24개·트랜지션 38개 제거, V1에 렌더 클립 배치, rem 짤 5개는 유지하고 새 배치에 맞게 이동. 백업 `_백업\가로전환 1 before-033-infographic.prproj`.
- 조사 도구: `seqdump.py <prproj> <시퀀스> [t0 t1]` (클립·컴포넌트·텍스트·키프레임 덤프).

## 12. 079 EulerJumpShort / 080 CameraDampingGraphShort manim 가로판 (세로 구성 유지)
- 079 (가로)는 세로 EulerJumpShort.mp4를 177.8%로 키워 위아래가 잘렸고, 080의 기존 가로판은 그래프·수식을 좌우로 나눈 배치였다.
- 방식: 원본 장면 클래스를 상속하고 **카메라 프레임만** 넓힘(16:9, frame_height 키우고 frame_center 이동) → 객체·애니메이션·타이밍이 세로판과 동일, Premiere 컷 in point 그대로 맞음(offset 0). 콘텐츠는 제목(~175px) 아래·자막(~950px) 위.
  - 079: `C:\Users\sesan\manim-shorts\jump-euler-shorts\scenes\euler_jump_landscape.py` (zip `Downloads\jump-euler-shorts.zip`에서 .venv 제외하고 풂, 렌더는 `PycharmProjects\manim\.venv` 의 manim 0.20.1). frame 12.8, 중심 (-0.15, 0.25). 마지막 정리 화면은 세로판이 Premiere에서 250px 올린 것 대신 FINAL_SHIFT로 처음부터 위에 배치.
  - 080: `PycharmProjects\manim\camera_damping_graph_landscape.py` (이전 좌우 배치판은 `.bak-sidebyside`). frame 10.8, 중심 (-0.35, 0.27).
- 렌더 → `mkswap.sh`(오프셋 0) → 079: `EulerJumpShort 가로.mp4` + `swap_079.json`으로 swap(클립 4개, 100%), 080: `CameraDampingGraphShort 가로.mp4` 파일 교체(이전 파일 `_백업\080 CameraDampingGraphShort 가로 before-portrait-layout.mp4`). 백업 `_백업\가로전환 1 before-079-landscape.prproj`.

### 12-1. (갱신) 079/080 진짜 가로 레이아웃으로 재제작 — 12절의 "카메라만 넓힘" 방식은 폐기
- 사용자 지적: 가로판이 세로 구성을 축소한 것뿐이라 가로에 맞게 재배치되지 않았음 → 레이아웃을 새로 짬. 애니메이션 호출·run_time은 원본 그대로라 offset 0, 길이 동일(079 42.6초, 080 13.17초).
  - 공통: 왼쪽 열(x≈-4.3, 폭 ≤6) = 수식·계산 스택, 오른쪽 = 레인 + 큰 그래프(중심 x≈3.9~4.05). 제목(~175px) 아래·자막(~950px) 위.
  - 079: `C:\Users\sesan\PycharmProjects\manim\euler_jump_landscape.py` (같은 폴더의 `euler_jump_short.py` import — 사용자 요청으로 원본 manim 프로젝트로 이동, 에셋 `assets\euler_jump\`). 오일러 단계 스택은 v/y 블록을 세로로 쌓고 1.3배, Δt→0은 왼쪽 열, 마지막 정리는 공식 왼쪽 + 큰 마리오 오른쪽. `manim-shorts\jump-euler-shorts`의 사본은 보존(더 이상 사용 안 함).
  - 080: `C:\Users\sesan\PycharmProjects\manim\camera_damping_graph_landscape.py` (수식 1.4배, 폭 5.6, 그래프 x_length 6.7).
- 렌더: `PycharmProjects\manim\.venv\Scripts\manim.exe -r 1920,1080 --fps 30 <file> <Scene> -o <new>.mp4` → `EulerJumpLandscape_v4.mp4`, `CameraDampingGraphLandscape_v6.mp4`. `mkswap.sh`(offset 0)로 `EulerJumpShort 가로.mp4`, `CameraDampingGraphShort 가로.mp4` 덮어씀(프로젝트 수정 없음). 이전 파일: `_백업\079 EulerJumpShort 가로 before-relayout.mp4`, `_백업\080 CameraDampingGraphShort 가로 before-relayout.mp4`.
- 검증: portraitcheck(가로전환 1) 깨끗, integrity 정상, Premiere에서 079 16/27/37초, 080 25/31초 확인.
- landscape_all.py swap 패치(세로와 공유하는 MediaSource를 먼저 분리)는 드라이런에서 오류 없이 실행됨. 단 실제 공유 사례로는 아직 시험 안 됨 — 다음 swap 후 portraitcheck.py 필수.

## 13. 128-1 / 128-2 새 숏츠 추가 (2026-10-18)
- 출처: `Downloads\복사_새작업들_1.zip`(맥 Premiere 프로젝트 `새작업들_1.prproj`, 시퀀스 '녹음'·'녹음음악', 한글 NFD) + `Downloads\anniversary.zip`(Motion Canvas 장면). 풀어둔 곳 `Downloads\_unz\`.
- 128-1 게임 그래픽을 실감나게 하는 마법 (normal-map, 50초), 128-2 게임 음악에 적용되는 신기한 전환 기법 (adaptive-audio, 70초). 소재는 `베지에 곡선 소스\128-1 …`, `128-2 …`(내레이션은 `<제목> 내레이션.mp3`). `export_list.json`에 128 다음으로 추가(도구들의 `int(num)`은 `128-1` 처리하도록 수정).
- `seqmedia.py`(시퀀스별 사용 미디어) → `importseq.py <대상> <출력> <원본> import_128x.json`(마스터·청크3) → `seqrename.py`(시퀀스 내부 이름도 제목으로) → `landscape_all.py clone --titles=titles_128x.json` → `fixlongform.py`(스타일 '가로 제목' 허용하도록 수정) → `textnorm.py` → `capmerge 128 128` → `addlabels --only=128-1,128-2` (피크민 1+2, 옥토패스 트래블러 추가).
- anniversary: normal-map*, adaptive-audio* 장면/공용/이미지/오디오 추가. 가로판 `normal-map-landscape`, `adaptive-audio-landscape`(autoland 후 수동 재배치: overlay 기사 3.6배·간격 ±420, 조명 궤도 820×330, 비교 패널 1.39배 / 인트로 플레이어·게임플레이 좌우 배치, 수직 믹싱 y+45, 전체 경로 0.58배). 오프셋 0, `mkswap` → `normal-map 가로.mp4`, `adaptive-audio 가로.mp4`, `swap_128x.json`.
- 주의: 작업 중 사용자가 청크 3을 Premiere에서 열어 저장 안 된 상태였음 → 사용자가 저장·종료 후 swap 재적용. **프로젝트를 쓰기 직전에 Premiere 창 제목으로 그 파일이 열려 있는지 확인할 것.**
- 오일러(079): 원본 manim 프로젝트 `PycharmProjects\manim\euler_jump_short.py`(에셋 `assets\euler_jump\`)로 옮김.
- 세로→가로 절차는 스킬 `~/.claude/skills/shorts-landscape/SKILL.md`로 정리.

## 14. 제목 글자 크기 211로 통일 (2026-10-18, 사용자 요청)
- `titlesize.py <in> <out> [--size=211]`: (가로) 제목(0.5, 146/1080)의 모든 런 크기를 211로. 4개 청크 53개(186 포함) 적용, 백업 `_백업\가로전환 N before-titlesize211.prproj`.
- `textnorm.py`도 제목을 만든 뒤 211로 맞추고, `textsurvey.py`의 기준도 [211, 211].

## 15. 119 netcode 가로판: 내/상대 화면 좌우 배치 (2026-10-18)
- `NetcodeScene-landscape.tsx`: 세로처럼 위아래로 쌓던 두 PlayerScreen을 좌우(x=±430, y=-20, 0.85배)로 재배치. 패킷 화살표는 가로(하늘 띠 y≈-147, 짧은 ±400 / 긴 ±780), 공격 버튼 내 화면 왼쪽 위, 로딩·동기화 링 각 화면 중심, 타이머 두 화면 사이. 화면 밖(y=650)이던 최종 Delay/Rollback 요약은 y=320, 0.75배로 올림. 큐·타이밍 불변.
- 렌더 `output/landscape-exports/netcode-landscape.mp4` (이전: `.before-sidebyside.mp4`). 오프셋 0 → `mkswap` → `119…\netcode 가로.mp4`, `swap_119.json`으로 청크 2에 swap(refs 7, items 6). 백업 `_백업\가로전환 2 before-119-sidebyside.prproj`. integrity OK, portraitcheck OK. 마스터에는 미반영.

## 16. 121 game-feel-corrections 가로판 재배치 + swap (2026-10-18)
- 원인: 기존 `game-feel-*-landscape.tsx`는 autoland 사본(VIEW 상수만 교체, scale 2 그대로)이라 위아래가 잘렸고, 100~186 swap 미적용 구간이라 (가로)에 들어가지도 않았음.
- 장면별 외곽 Node만 조정(큐·트윈 불변): strict/correctness `y=-14, scale 1.15`, 패널 4000², 바닥 폭 1700 / dash-corner `x=40, y=-380, scale 1.75` / wall-jump `x=-160, y=-41, scale 1.35`, 바닥 x=-255 폭 1290, 벽 y=-215 높이 970(화면 위로 이어짐) / lift-momentum `y=-112, scale 1.6`.
- 렌더 `game-feel-corrections-landscape.mp4`(이전 `.before-relayout.mp4`), 오프셋 0 → `121…\game-feel-corrections 가로.mp4`, `swap_121.json`으로 청크 2 swap(refs 6, items 5). 백업 `_백업\가로전환 2 before-121-landscape.prproj`. integrity OK, portraitcheck OK. 마스터 미반영.

## 17. 마스터 반영 + 100~186 가로 교체 현황 조사 (2026-10-18)
- 119·121 swap을 마스터 `베지에 곡선_2.prproj`에도 적용(백업 `_백업\베지에 곡선_2 before-119-121.prproj`, integrity/portraitcheck OK).
- (가로)가 아직 세로용 코드 영상을 쓰는 숏츠: 100 105 106 107 110 111 114 116 124 125 128 129 131 133 135 137 140 142 143 145×2 152 154 157 161 170 178 180. (075·080 dead-zone·130은 원래 가로 영상이라 OK)
- 가로 렌더 시트 판정: 그대로 써도 되는 것 fps-raycast, flowfield, pixel-art, path-manipulation, voxel, waves, speed-perception, matchmaking(작음), proc-anim(첫 장면만 꽉 참). 재배치 필요: risk-reward(위로 잘림), mario(조작 아이콘이 제목 영역), lag-compensation(위 라벨 잘림·총이 자막 영역), health-recovery(세로 기둥), pokemon(위아래 잘림), heel-height·mc-biomes(일부 장면 머리/동굴 잘림), game-audio-effects(빈 프레임 다수 — 확인 필요).
- 렌더 없음: 137 grass, 142 reflection, 143 interior(+manim), 145 destructible, 145 hair, 152 doorway, 154 world-scale, 157 smoke, 161 randomness, 128 manim(미리보기만).

## 18. 그대로 쓸 수 있는 가로 렌더 8개 일괄 swap (2026-10-18)
- 오프셋 전부 0(speed-perception은 밝기 상관이 낮아 같은 시점 프레임 8장 대조로 확인). `mkswap` → 각 소스 폴더 `<이름> 가로.mp4`.
- 청크 2: 100 fps-raycast, 106 proc-anim, 107 flowfield, 110 pixel-art, 116 waves / 청크 3: 129 path-manipulation-short, 133 voxel-dual-contouring-short / 청크 4: 180 speed-perception-short. 마스터에도 같은 8개. swap 파일 `swap_batch_c2/c3/c4/master.json`. 백업 `_백업\가로전환 N before-batch-swap.prproj`, `_백업\베지에 곡선_2 before-batch-swap.prproj`. 모두 integrity OK, portraitcheck OK.
- **114 matchmaking 제외**: 가로 프로젝트가 세로와 같은 장면을 그대로 쓰는데 현재 코드 렌더가 95.2초(세로 영상 78.7초, 25초 이후 어긋남). 세로 영상이 예전 타이밍 렌더라 컷이 안 맞음 → 세로 렌더 시점 타이밍을 찾거나 가로를 다시 맞춰야 함. 레이아웃도 세로 장면 그대로라 재배치 대상.

## 19. 재배치 9개 + swap (2026-10-18)
모두 `*-landscape` 사본만 수정(세로 원본·공용 기본값 불변), 오프셋 0, `mkswap` → `<이름> 가로.mp4`, `swap_relayout_c2/c3/c4/master.json`. 백업 `_백업\* before-relayout-swap.prproj`. integrity/portraitcheck OK. 이전 렌더는 `output/landscape-exports/*.before-relayout.mp4`.
- 111 risk-reward: 새 `RiskRewardScene-landscape.tsx`(+meta). 갈림길 좌표를 x1.55·y0.7로 펼치고(스프라이트 크기 유지) 무대 1.2배, 카메라 이동은 `focus()`로 안전 영역 중심 계산. 그래프 0.78배.
- 124 mario: 장면 3개 `-landscape` 사본, SHORT_* 상수만 변경(원래 가로 설계로: 그래프 왼쪽·마리오 오른쪽, 입력 표시를 안전 영역 안으로).
- 125 lag-compensation: 공용 landscape에 SCENE_S/X/Y·GUN_DX/DY·gunPoint 추가. 적 그룹 왼쪽, 총 그룹(총·섬광·탄피) 오른쪽, 트레이서 시작점도 이동. corner 장면은 벽 왼쪽에서 쏘도록 자체 값. network-delay는 상대→서버→나 가로 일렬.
- 140 health-recovery: 아레나 바닥·격자 전체 폭, 내용 0.78(ambush 0.74)배.
- 135 pokemon: 장면별 바깥 배율(1.18~1.25, 슬롯 0.88·간격 ±330), blackout은 게임 화면만. 프로젝트에 `experimentalFeatures: true`(경고가 export 검증을 막음). 요약 장면은 (가로)에서 안 씀.
- 170 heel-height: `heelHeightStage`에 선택 인자 `zoomScale`(기본 1) 추가, 가로 장면은 1.38.
- 178 mc-biomes: BiomeGrid 0.8배, 단면 0.72배, 옥타브 3D zoom×1.5.
- 131 game-audio-effects: 빈 프레임은 세로 원본과 동일 → 기존 렌더 그대로 swap.
- 114 matchmaking: 세로 mp4(6/20 렌더)가 현재 코드보다 16.5초 짧음 → 가로 사본 4장면 + `elo-landscape.meta`만 옛 타이밍으로(elo_formula 0, 이후 큐 −16.5초). 렌더 78.7초로 세로와 완전 일치. elo는 공식|그래프|표 한 줄, 다른 장면은 안전 영역 중심·간격 확대.
- (10-19 추가) 125: 2번째 장면부터 총이 너무 낮다는 요청 → 공용 GUN_DY −181→−517(총 중심 화면 y≈270, 첫 장면과 같은 높이), timelines 장면은 +155 보정, corner는 GUN_DX 82→−12(총구가 벽 왼쪽 유지). 재렌더 후 `lag-compensation-short 가로.mp4` 파일만 교체(이전 파일 `_백업\125 lag-compensation-short 가로 before-gun-raise.mp4`), 프로젝트 수정 없음.
- (10-19 추가2) 125: 총과 겹치지 않게 세 캐릭터·시점 표시·벽을 왼쪽으로 → 공용 SCENE_X −250→−400, GUN_DX 364→540(총 화면 위치 그대로). corner도 공용 값 사용(궤적은 벽 앞에 그려짐). 파일만 다시 교체.

## 20. 렌더 없던 숏츠 10개 재배치·렌더·swap (2026-10-19)
대상 128(manim 3) 137 142 143(+manim) 145 파괴 145 머리 152 154 157 161. 모두 `*-landscape` 사본/`*_landscape.py`만 수정(세로 원본·공용 기본값 불변). 오프셋 전부 0(장면 경계 프레임 대조), `mkswap` → 각 소스 폴더 `<이름> 가로.mp4`, `swap_render_c3/c4/master.json`. 백업 `_백업\* before-render-swap.prproj`. integrity(hashes 0, dangling Second 1은 원본에도 있음)/portraitcheck OK.
- 렌더 실패 원인: `autoland.py`가 `1080 / 1920`을 `1920 /\x8880`으로 바꾸는 버그(`'\2' + '1080'`이 8진수 `\210`으로 읽힘) → Three 장면 22개 컴파일 실패. 사본 수정, autoland는 `\g<2>1080`으로 고침.
- 공용 헬퍼 `src/scenes/common/landscapeFrame.ts`(새 파일): `frameCamera(camera, zoom, dy, dx)` = Three 카메라 zoom + setViewOffset으로 화면 확대·이동(안전 영역 중심 y=+22). 대부분 3D 장면은 이것으로 맞춤.
- 세로 mp4가 옛 타이밍: **161 input-randomness**(세로 34.2초, 현재 meta 54.5초), **154 world-scale**(세로 46.9초, 현재 21.6초). 세로 mp4의 움직임 구간(`output/landscape-preview/activity.py`)과 트윈 길이로 큐를 역산해 가로 사본 meta만 복원. MC는 큐를 `floor(t*60)` 프레임으로 자르므로 장면 끝은 `n/60+0.0005`로 줘야 장면 경계가 프레임까지 맞음.
- 161: 카드 테이블 카메라를 손패 줄 중심으로, 덱은 왼쪽·버린 카드는 오른쪽(DECK_X/DISCARD_X)으로 옮겨 가로 일렬, 주사위 장면 별도 프레이밍, 전투는 주사위 왼쪽·대결 3줄 오른쪽(0.78배).
- 154: 지형 시야 fov 112→84(가로 왜곡), 지도는 세로로 긴 추상 지도를 -90° 회전·0.8배.
- 157: 빌보드 두 패널 860×740 좌우, 나머지 줌. 볼륨 장면 광원 표시만 y 5.4로 내림(조명 방향은 원래 위치 기준).
- 145 파괴: 3D와 2D(총·탄도·탄피)를 같은 변환으로 묶음 — 카메라 zoom `1920/1080*K`(세로 픽셀 배율 × K) + 2D Node `scale K`, 같은 y. 벽 장면 K 1.4, 데칼·보로노이 K 0.75 / y 40, W-A 0.85.
- 137: culling 1.35배 오른쪽 이동, LOD 다이어그램 좌우 ±470·0.85배, LOD 3D·instancing 위로, vertex shader 0.8배. 142: planar 0.8배(아래 가림 Rect도 환산), cubemap 1.1배, SSR tracing 0.82배. 152: FOV 가이드 선 y 770/−520 → 370/−320, 계단 위로. 143: 다이어그램 그대로, 건물 3D 0.82배(파사드가 화면보다 커서 위아래 일부는 원래처럼 화면 밖).
- manim: 큐브 넷 2개 `LANDSCAPE_ZOOM 1.2` + `frame_center=UP*0.29`, Worley·구름 0.85배. 결과 `media/videos/*_landscape/1080p{60,30}/*Landscape.mp4`.
- 렌더 요령: 미리보기는 `output/landscape-preview/prev.sh <tag> <project…>`(9015에 새 vite를 띄워 10fps), 최종은 `final.sh`(9014 전용 vite). vite 모듈 그래프에 들어간 파일을 고치면 그 서버의 모든 페이지가 full-reload되어 렌더가 끊기므로, 렌더용 서버를 따로 두면 다른 장면을 편집하며 렌더할 수 있다(단 렌더 중인 프로젝트와 `landscapeFrame.ts`는 편집 금지).

## 21. 편집 후 소재 경로 정리 도구 relink.py (2026-10-19)
- 스킬 `~/.claude/skills/premiere-post-edit/SKILL.md`. `relink.py <in> <out> <제목> [--dry] [--rename=a=b]`: `<제목>`/`<제목> (가로)`가 쓰는 미디어 중 소스 폴더·_공용·_라이브러리 밖의 것을 `베지에 곡선 소스\<번호> <제목>\`로 복사(원본 유지)하고 경로·Title·빈 이름을 다시 연결. 녹음 파일은 기존 폴더와 같은 규칙: `<제목> 원본 (녹음 N)`, 내보낸 mp3는 `내레이션`/`내레이션 2`, srt는 `자막`/`자막 2`. 숏츠 빈에 든 클립도 대상.
- 145 게이머를 속이는 게임의 파괴 연출 (가로), 청크 3: 4개 복사·재연결 — `녹음 (188).m4a` → `… 추가 원본 (녹음 188).m4a`, `destructiblemonacobuildingwithbranding.gif`, anniversary `output\destructible-wall-graph-short.mp4`(Motion Canvas 프로젝트 destructible-wall-graph-short 렌더), `F:\동영상\DYNAMISM UPGRADE ｜ THE FINALS PRIME TIME [Zm9sF-ijcB4].mp4`. 백업 `_백업\가로전환 3 (128-154) before-relink-145.prproj`. integrity 백업과 동일.
- 주의: 첫 실행 때 `--dry`가 무시되는 버그(landscape_all 머리말 exec가 DRY를 덮어씀)로 Premiere가 청크 3을 연 상태에서 바로 적용됨(창 제목에 * 없음). 버그 수정(RDRY). Premiere에서 청크 3을 저장하면 재연결이 덮이므로, 저장하지 말고 닫았다 다시 열어야 함.
- 마스터 `베지에 곡선_2.prproj`에는 이 편집이 없음.
- (갱신) 사용자 지적: 다른 폴더는 `추가`를 쓰지 않음(091·170·180처럼 `원본 (녹음 N)` 여러 개, 186처럼 `자막 2`). 규칙 수정 → 145는 `… 원본 (녹음 188).m4a`로 이름 변경, 빈에만 있던 `녹음 (188).srt` → `… 자막 2.srt` 복사 예정.
- (적용) 청크 3에 재적용: `… 추가 원본 (녹음 188).m4a` → `… 원본 (녹음 188).m4a` 이름 변경, `녹음 (188).srt` → `… 자막 2.srt` 복사·재연결. Premiere 시퀀스 `녹음 (188)`은 다른 숏츠처럼 그대로 둠. 백업 `_백업\가로전환 3 (128-154) before-relink-145-2.prproj`.

## 22. `녹음…` 항목 이름을 숏츠 제목으로 (2026-10-19, rawrename.py)
- 사용자 요청: 시퀀스 `녹음 (N)`, `녹음 (N).m4a/.mp3/.srt`, `녹음_내보내기.mp3` 같은 이름을 전부 각 숏츠 제목에 맞게.
- `rawrename.py <in> <out> [--dry] [--owner=항목=번호]`: 주인 = 숏츠 빈 → 시퀀스 소스 폴더 → 사용하는 시퀀스 → 녹음 번호. 시퀀스는 `<제목> (녹음 N)`(내부 Sequence/MasterClip 이름도), 정리된 파일을 가리키는 항목은 파일 이름으로, `녹음 (N)` 파일은 같은 폴더에 `<제목> 원본 (녹음 N)` / `<제목> 자막 (녹음 N).srt`로 복사·재연결(원본 유지 — `베지에 곡선.prproj`/`_1` 옛 사본이 참조).
- 마스터 16개 적용(백업 `_백업\베지에 곡선_2 before-rawrename.prproj`, integrity 동일): 이전 버전 시퀀스 018/021/022×2/025/027/033/180/186, 139 `내적 (제목 미정) (녹음 139)`, `_미사용` 파일 022 원본 (녹음 22/23), 070 자막 (녹음 70), 157 원본 (녹음 159)(녹음 160 3분 전 녹음이라 157로 판단), 128-1/128-2 내레이션 항목 이름.
- 청크 1·2·4: 해당 없음. **청크 3은 미적용** — Premiere가 열어 저장 안 된 상태(*)였음. 남은 것: 145 `녹음 (188)` 시퀀스, 139 `녹음 (139)`, 128-1/128-2 `녹음_내보내기`/`녹음음악_내보내기` 항목.
- (청크 3 적용, 03:20 저장본) 사용자가 142 거울에 녹음 189를 새로 넣어서 먼저 `relink.py 142` → `… 원본 (녹음 189).m4a`, `… 자막 2.srt`로 복사·재연결(백업 `before-relink-142`). 이어 `rawrename.py` 5개: 시퀀스 139/145(188)/142(189), 128-1/128-2 내레이션 항목(백업 `before-rawrename`). integrity 동일, 소스 폴더 밖 파일 0개.

## 23. 142 거울 가로: planar 장면 아래 검은 띠 수정 (2026-10-19)
- 증상: 가로판에서 바닥을 가리는 Rect가 y=492에서 끝나 화면 아래(540)와의 사이로 바닥이 줄처럼 보임(세로판은 440~960, 화면 끝까지).
- `reflection-planar-short-landscape.tsx` Rect: 높이 290·(1−s), y 403+145·s (위 258에서 화면 아래까지, 같은 큐·트윈).
- 재렌더(이전 `output/landscape-exports/reflection-techniques-short-landscape.before-coverfix.mp4`) → `mkswap` 오프셋 0 → `142…\reflection-techniques-short 가로.mp4` 파일만 교체(이전 파일 `_백업\142 reflection-techniques-short 가로 before-coverfix.mp4`). 프로젝트 수정 없음. 길이 54.5초·3270프레임 동일.

## 24. 합본 1 (가로 13편) + 옛 마스터 정리 (2026-10-19, concat.py)
- 사용자 요청: 원래 합본(통합 마스터) 말고 **청크에서 편집한 (가로)**를 이어서 새 프로젝트. 스킬 `~/.claude/skills/shorts-compilation/SKILL.md`.
- 결과: `F:\숏츠 편집\합본 1.prproj` — 맨 위 `합본 1` 빈/시퀀스(V1 영상·A1 스테레오 중첩 클립 13개, 총 12:36 = 756.28초). 목록 `합본\합본 1 목록.txt`, 북마크 `합본\합본 1 북마크.txt`.
- 만든 방법: `splitproject.py 청크3 → 142,143,145,152` → `importseq.py`로 청크1(021,080,083)·청크2(091,119+A1/A2,121+A1/A2+중2병 릿카 짤 중첩,125+A1/A2)·청크4(170)의 (가로) → `concat.py`.
- `concat.py <in> <out> <list.txt> <이름> <chapters.txt> [--dry]`: 첫 (가로) 시퀀스의 설정·트랙만 복제(클립 없이, Export/모니터 속성 제거), 각 (가로)를 기본 모션/볼륨의 중첩 클립(빈 ComponentChain = 기본값)으로 V1/A1에 이어 붙임. 길이는 시퀀스 안 마지막 클립 끝(OriginalDuration·LoggingInfo는 낡은 값이라 안 씀). 북마크 `M:SS 제목`.
- 확인: integrity(dangling Second 1만, hashes 0), 시퀀스 트리 13+13개, 세로 내보내기 길이와 일치(145 파괴 +19.2초·142 거울 +1.5초는 오늘 청크 3에서 늘린 편집). 사용자가 Premiere에서 열어 정상 확인(2026-10-19).
- 옛 마스터 `베지에 곡선.prproj`, `_1`, `_2`(+ .prin, .before_rescue) → `F:\숏츠 편집\_안씀\`으로 이동(삭제 아님). 이후 작업 기준은 청크 1~4. `내보내기\_내보내기용.prproj`는 그대로.
- (추가) 참고자료: `refs.py <합본.prproj> <목록> <북마크> <폴더> <합친파일>` — `숏츠_대본_유튜브_매핑.xlsx`의 J(더보기)·K(노션 보충) + (가로)가 쓰는 `[유튜브ID]` 영상 파일을 숏츠별로 정리. 결과 `합본\합본 1 참고자료.txt`(북마크 시각별) + `합본\합본 1 참고자료\NN 제목.txt` 13개. 021·080은 시트에 기록 없음.
- (갱신) 사용자 요청으로 영상 출처에서 효과음·젤다 OST 등 오디오 파일 제외(오디오 확장자 + OST/효과음/SFX/BGM 이름). 합본 1 참고자료 다시 생성.
- (갱신) 사용자가 합본 1에서 3D처럼(021) 클립을 40.62→49.58초로 늘리고 끝에 아웃트로.mp4(8.4초) 추가. `chapters.py <합본.prproj> <시퀀스> <목록> <북마크>`(저장된 타임라인 V1에서 시각 계산)로 북마크 재생성 → 거울부터 +9초(6:04…11:35), 총 12:53. 참고자료도 재생성. 이전 북마크 `_백업\합본 1 북마크 before-3d-edit.txt`.

## 25. 193 게임은 네트워크로 어떻게 동기화할까 — 편집 후 경로 정리 (2026-10-24, 청크 4)
- 사용자가 청크 4 `가로전환 4 (157-186).prproj`에 193을 `녹음 (193)` 시퀀스·`네트워크` 빈으로 편집해 둠. 제목은 사용자 지정 `게임은 네트워크로 어떻게 동기화할까`.
- `export_list.json`에 `193 게임은 네트워크로 어떻게 동기화할까` 추가(백업 `export_list.json.bak-before-193`), 소스 폴더 `베지에 곡선 소스\193 게임은 네트워크로 어떻게 동기화할까\` 생성.
- 항목 이름: 시퀀스 `녹음 (193)` → `게임은 네트워크로 어떻게 동기화할까`(seqrename.py로 내부 Sequence/MasterClip 이름도), 빈 `네트워크` → `193 게임은 네트워크로 어떻게 동기화할까`. 백업 `_백업\가로전환 4 (157-186) before-name-193.prproj`.
- `relink.py 193` 11개 복사·재연결(백업 `before-relink-193`): `녹음 (193).srt` → `… 자막.srt`, `녹음 (193)_내보내기.mp3` → `… 내레이션.mp3`, `녹음 (195).m4a` → `… 원본 (녹음 195).m4a`, anniversary `output\network-sync-short.mp4`(Motion Canvas 프로젝트 network-sync-short 렌더 — 다시 렌더하면 이 사본 교체), `F:\동영상\` Age of Empires 2(9.6GB)·StarCraft Remastered 영상, 186 폴더의 `sesang06 커미션 2-1~2-3, 3-1, 3-2.png`.
- 확인: integrity 백업과 동일(dangling `Second` 1은 원래부터), relink 다시 dry → 밖에 있는 파일 0개, rawrename dry → 녹음 항목 0개. (가로) 시퀀스는 아직 없음. 청크 4 이름 범위(157-186) 밖 번호.

## 롱폼 편집 후 정리: 게임의 랜덤 · 템플릿 (2026-11-15)
- 도구: `longrelink.py` 새로 만듦 (relink.py + rawrename.py의 롱폼판, 아스트라 폴더 구조 기준).
- 게임의 랜덤: `F:\영상 편집\게임의 랜덤\무제.prproj` → `게임의 랜덤.prproj` (.prin도 이름 맞춤)
  - 소재 41개(4.68GB)를 `게임의 랜덤 소스\207 게임의 랜덤\{영상,오디오,이미지,자막}`, `게임의 랜덤 소스\_라이브러리\{브금,효과음}`으로 복사. 원본(다운로드·소리 녹음·F:\동영상·youtube_source·숏츠 소스·아스트라 소스·짚톡 모음)은 그대로.
  - 이름: 녹음 (207)_내보내기.mp3 → 게임의 랜덤 내레이션.mp3, 녹음 (207).srt → 게임의 랜덤 자막.srt, 녹음 (207) (1).srt → 게임의 랜덤 자막 2.srt. 나머지는 원래 이름.
  - 시퀀스: 녹음 (207) 513s → `게임의 랜덤`, 79s → `게임의 랜덤 (녹음 207)`. 빈: `207 게임의 랜덤`(시퀀스+하위 4빈), `_라이브러리`. 비게 된 AutoCloned 빈(161×4, 089, 163 아스트라…) 삭제.
  - 원래 경로 → 복사본 목록: `F:\영상 편집\게임의 랜덤\게임의 랜덤 소스 경로맵.json`
  - 코드 렌더 사본: `true-hit-short.mp4` (anniversary output). 다시 렌더하면 소스 폴더 사본도 교체.
  - 백업: `_백업\게임의 랜덤 무제 before-longrelink.prproj`. integrity 백업과 같음, hashes without data 0, 다시 돌리면 정리할 파일 0개.
- 템플릿: `F:\영상 편집\템플릿\무제.prproj` → `템플릿.prproj` (복사 없음, --nocopy)
  - 게임의 랜덤에서 온 항목 41개는 위 복사본(게임의 랜덤 소스)으로 다시 연결, 빈도 같은 구조(`207 게임의 랜덤`, `_라이브러리`).
  - 통째로 가져온 원본 폴더는 복사하지 않고 링크 그대로: 빈 `효과음` → `youtube_source`(F:\youtube_source), 루트에 흩어져 있던 짚톡 13개 → 빈 `sesang06-짚톡-모음`.
  - 시퀀스: `템플릿`, `템플릿 (녹음 207)` (루트).
  - 백업: `_백업\템플릿 무제 before-longrelink.prproj`. integrity 백업과 같음.

## 템플릿에 자막 스타일 이식 (2026-11-15)
- 도구: `importstyle.py <대상> <출력> <빈> <원본>=<스타일,...> ... [--dry]` 새로 만듦 (스타일 항목과 연결된 객체를 새 ID로 복제, 바이너리 데이터 포함; 같은 이름·같은 데이터면 건너뜀).
- `F:\영상 편집\템플릿\템플릿.prproj`(사용자 18:30 저장본 위)에 빈 `_스타일` 만들고 트랙 스타일 2개 추가:
  - `세로 자막` ← 가로전환 4 (157-186)
  - `가로 자막` ← 가로전환 1 (018-090). 청크 4에는 이 스타일 항목이 없지만, 청크 4 (가로) 자막 트랙의 서식 데이터(해시 23a7ef12…)는 청크 1에서 '가로 자막'을 쓰는 트랙과 똑같다.
- 백업 `_백업\템플릿 before-importstyle.prproj`. integrity 백업과 같은 결과(hashes without data 0), 객체만 늘어남.
- (추가) 같은 방법으로 제목 스타일 `가로 제목`, `세로 제목`, `세로 게임제목`을 가로전환 4에서 `_스타일` 빈으로 이식. `가로 게임제목`은 템플릿 루트에 같은 데이터가 이미 있어 건너뜀. 백업 `_백업\템플릿 before-importstyle-2.prproj`, integrity 백업과 같음.

## 템플릿 빈 정리 (2026-11-15, templatebins.py)
- 대상 `F:\영상 편집\템플릿\템플릿.prproj` (사용자가 22:43에 저장한 판). 백업 `_백업\템플릿 before-templatebins.prproj`.
- 게임의 랜덤 소스의 사본을 가리키던 6개(아웃트로 2, OpenTracks 4)를 youtube_source 원본(같은 크기)에 다시 연결 → 템플릿이 게임의 랜덤 폴더에 의존하지 않음.
- 같은 파일을 가리키는 중복 항목 12개 삭제(시퀀스가 쓰는 것은 남김).
- 루트: `_스타일`, `템플릿_Sub_01`, `브금\{자주쓰는, OpenTracks TOP100, 덕디 무료BGM}`, `효과음\{자주쓰는, 덕디 무료효과음\…}`,
  `모션 오버레이\{OX 체크 동그라미, 화살표 애니메이션\…}`, `채널\{인트로 아웃트로, 짚톡 모음}`. 디스크 파일은 옮기지 않음.
- integrity: hashes without data 0, dangling ObjectRef Second 1(백업에도 있던 것). 일회용 스크립트라 다시 돌리면 "빈 없음"으로 멈춤.
## 템플릿 공유 패키지 (2026-11-15, exportpkg.py)
- `F:\영상 편집\템플릿 공유\` = `템플릿.prproj` + `템플릿 소스\<빈 경로>\<파일>`(599개, 약 2.4GB, youtube_source 등에서 복사) + `읽어주세요.txt`.
- 원본 템플릿(22:53 사용자 저장판, 덕디 무료BGM 빈은 사용자가 지움)은 그대로. 사본의 Media는 모두 패키지 안을 가리키고 RelativePath는 상대경로.
- integrity: hashes without data 0, dangling Second 1(원본에도 있음). 폰트 이름은 스타일 바이너리에서 못 뽑음.
## 젤다 분석 공유 패키지 (2026-11-15)
- 원본: `문서\소리 녹음\녹음 (213).xml`(Vrew 내보내기 xmeml, 1920x1080 60fps, 자막 텍스트 + 오디오 3개)과 `녹음 (213).srt`. 원본 파일은 그대로 둠.
- `F:\영상 편집\젤다 분석 공유\` = `젤다 분석.xml`(pathurl 3개 → 패키지 경로, 시퀀스 이름 젤다 분석), `젤다 분석 자막.srt`, `읽어주세요.txt`,
  `젤다 분석 소스\오디오\{젤다 분석 원본 (녹음 213).m4a, 젤다 분석 내레이션.mp3(213_내보내기), 젤다 분석 원본 (녹음 220).m4a}`.
- `F:\영상 편집\젤다 분석\`은 빈 폴더라 건드리지 않음.
## 편집 후 정리: 힉스필드 · ai파인튜닝 (롱폼) + 청크 4의 186 (2026-12-13)
- `longrelink.py` 수정: `--keepbin=_스타일|브금|효과음|모션 오버레이|채널`처럼 `|`로 여러 루트 빈 유지(템플릿에서 시작한 프로젝트용, 이름 바꾸기는 하나일 때만). 같은 파일을 가리키는 Media가 여럿이면 한 번만 복사하고 모두 그 사본에 연결(전에는 ` (2)`…로 중복 복사됨).
- 힉스필드: `무제.prproj` → `힉스필드.prproj`(번호 228 = isekai-workflow NARRATION_PLAN의 녹음 228). 복사 2개 → `힉스필드 소스\228 힉스필드\{영상,자막}`: Downloads `isekai-workflow 2026-11-29 02.46.mp4`(HyperFrames 렌더), `.hyperframes-studio\isekai-workflow\assets\audio\narration_final.srt`. 템플릿 빈은 링크 그대로. 백업 `_백업\힉스필드 무제 before-longrelink.prproj`, 경로맵 `힉스필드 소스 경로맵.json`.
- ai파인튜닝: 최신본 `무제_오디오복원.prproj` → `ai파인튜닝.prproj`(번호 242). 옛 `무제.prproj`(12-05)는 손대지 않음. 복사 23개(Media 48개) → `ai파인튜닝 소스\242 ai파인튜닝\{영상,오디오,이미지,자막}`: `녹음 (242) 시로 파인튜닝 분리\{더빙.wav,효과음.wav,자막.srt}`, Downloads `시로 파인튜닝 2026-12-05 23.16.mp4`(HyperFrames 렌더), F:\동영상 방송 녹화 5개·디지몬/록맨 OP, F:\라이브편집 AI 버튜버 만담 후보 srt 4개, F:\캡처 9개. 백업 `_백업\ai파인튜닝 무제_오디오복원 before-longrelink.prproj`, 경로맵 `ai파인튜닝 소스 경로맵.json`.
- 확인: 두 프로젝트 integrity 백업과 같음(uid만 새 빈 수만큼 증가, hashes without data 0, dangling Second 1은 원래부터), 다시 dry → 정리할 파일 0개.
- 청크 4 `relink.py 186`: StarCraft Remastered Terran 4 영상 복사, 커미션 png 5개는 186 폴더의 같은 크기 파일에 연결. 백업 `before-relink-186`, integrity 같음, 다시 dry 0개.
- 남은 것: 청크 4의 새 숏츠 10편(빈 저장소/프레임/군중/카툰/고전게임/모자/깊이감/셰이더/공격타이밍/ui, 녹음 204·207·209·212·221·225·247 등)은 제목·번호가 export_list에 없어 정리 못 함. 161은 export_list 이름 끝의 `?` 때문에 소스 폴더(`?` 없음)를 못 찾아 relink가 멈춤.

## 청크 4 새 숏츠 10편 등록·경로 정리 (2026-12-13)
- 제목은 채널 업로드 제목에서 해시태그·`?`를 뺀 것, 번호 = 녹음 번호(빈 안의 녹음/보정 파일로 확인). `export_list.json`에 추가(백업 `export_list.json.bak-before-204-249`), 소스 폴더 생성.
  - 204 그림자를 만드는 게임의 신기한 기법(빈 저장소, 녹음 (204)) · 207 게임 프레임에 숨겨진 게임의 시간 계산법(프레임) · 209 게임 속 대도시에 사람이 없는 이유(군중) · 212 3D 게임이 카툰 렌더링하는 법(카툰) · 221 고전 애니 감성을 게임이 재현하는 법(고전게임, 시퀀스 03) · 225 머리통을 밀어버리는 게임의 모자 착용법(모자, 시퀀스 04) · 235 2D 게임이 깊이감을 주는 비법(깊이감, parallax-depth) · 241 게임 그래픽을 만드는 신기한 최적화 기법(셰이더, fragment-shader-short) · 247 게임 UI에 숨겨진 신기한 디자인 원리(ui, game-cognitive-load) · 249 플레이어를 봐주는 게임 몹의 공격 타이밍 조절(공격타이밍, enemy-fairness-short)
  - 루트 빈 → `<번호> <제목>`, 메인 시퀀스 → `<제목>`(seqrename으로 내부 이름도). 백업 `before-name-204-249`.
- `relink.py` 수정: `녹음 (N)_보정[k].wav` → `<제목> 내레이션.wav`, `_보정[k].srt` → `<제목> 자막.srt`(dubbing-fix 결과); 같은 파일의 Media 여럿은 한 번만 복사(`same`).
- relink 10편 적용(백업 `before-relink-<번호>`). 코드 렌더 사본(다시 렌더하면 교체): 204 shadow-mapping.mp4, 207 frame-rate.mp4, 209 npc-crowd-short.mp4, 212 toon-shading-short.mp4, 221 cuphead-flower-stages.mov, 225 hat-clipping-short.mp4, 235 parallax-depth.mov, 241 fragment-shader-short.mp4, 247 game-cognitive-load.mp4 + cognitive-load-sfx-20261210-2333\효과음.wav, 249 enemy-fairness-short.mp4 + enemy-fairness-sfx-20261213-1633\효과음.wav.
- 커미션 그림(sesang06 커미션 *.png)은 여러 숏츠가 같은 Media를 써서 한 숏츠 폴더로 옮기면 핑퐁 → 모두 `_라이브러리\캐릭터`로 연결(3-1, 3-2는 거기 복사; 미니캐 파일 이름은 NFD라 정규화해서 비교). 백업 `before-common-commission`(_공용으로 잘못 연결하기 직전 = 되돌린 기준), `before-library-character`, `-2`. 숏츠 폴더(186·193·204·207·209·221·247 등)에 생긴 커미션 사본은 이제 안 쓰지만 지우지 않음.
- 확인: integrity 백업과 같음(hashes 0, dangling Second 1), 청크 4 모든 숏츠 relink dry 0개, rawrename 녹음 항목 0개.
- 주의: `landscape_all.py`를 exec하는 일회용 스크립트에서 `DRY` 이름을 쓰면 exec가 덮어써 미리보기가 실제로 적용된다 → 다른 이름(MYDRY 등) 사용.
- 남은 것: export_list의 `?` 붙은 항목(124, 135, 152, 154, 161)은 소스 폴더 이름에 `?`가 없어 relink가 못 찾음.
