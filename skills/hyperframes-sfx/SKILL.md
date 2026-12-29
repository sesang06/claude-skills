---
name: hyperframes-sfx
description: 효과음 넣기 — earshot(github.com/Leonxlnx/earshot, 모델·네트워크 없이 말로 효과음을 만드는 CLI)으로 whoosh·pop·click·rise 같은 효과음을 만들고, HyperFrames 영상의 장면 전환과 요소 움직임에 맞춰 배치한 뒤 영상과 분리된 효과음 WAV(0초 = 영상 0초)로 뽑는다. 효과음은 영상 렌더에 넣지 않고 Premiere에서 후처리한다. 더빙 WAV와 영상 시각으로 옮긴 SRT도 같은 방식으로 뽑을 수 있다. 사용자가 "효과음", "효과음 넣어줘", "SFX", "earshot", "효과음 분리", "효과음 다시 맞춰줘", "더빙/자막/효과음 분리해서 줘" 등을 말할 때 사용. hyperframes-house-rules와 함께 쓴다.
---

# 효과음 넣기 (earshot + HyperFrames, 별도 오디오)

**원칙: 효과음은 항상 영상과 분리된 오디오로 만든다.** 사용자가 나중에 Premiere에서 음량·위치를 손본다.
- 렌더(MP4)에 효과음을 섞지 않는다. `index.html`에 효과음 `<audio>`를 남기지 않는다.
- 결과는 영상 길이의 `효과음.wav`(48kHz 24bit 스테레오, 0초 = 영상 0초)와 배치 목록 `data/sfx-cues.json`.
- 내레이션도 Premiere로 넘길 때는 `더빙.wav` + 영상 시각으로 옮긴 `자막.srt`를 따로 뽑는다(아래 5).
- 사용자가 Studio에서 들어 보겠다고 하면 `--preview`로 잠깐 넣고, 렌더 전에 꼭 `--remove`.

도구는 이 스킬의 `tools/`에 있다(`~\.claude\skills\hyperframes-sfx\tools\`). 프로젝트에 복사하지 않고 전체 경로로 실행한다.

## 1. earshot 확인
```powershell
earshot --version
```
없으면: `uv tool install git+https://github.com/Leonxlnx/earshot` (설치는 사용자 확인 후). 듣기 기능(`describe`, `match`, `--listen`)은 listen extra가 필요하다.

## 2. 소리 만들기 → `assets/sfx/`
같은 소리가 반복되지 않게 묶음마다 3개씩(`--n 3` → `<이름>_1..3.wav`). 이미 있으면 다시 만들지 않는다(덮어쓰기 금지, 새로 만들 땐 새 이름).
```powershell
earshot make "a short soft whoosh, quick air movement" --n 3 -o assets/sfx/whoosh.wav
earshot make "a soft swoosh coming in, a card sliding into place" --n 3 -o assets/sfx/swoosh-in.wav
earshot make "a small soft pop, a bubble or badge appearing" --n 3 -o assets/sfx/pop.wav
earshot make "a soft mouse click" --n 3 -o assets/sfx/click.wav
earshot make "a short rising swell into a bright hit" -o assets/sfx/rise.wav
```
어떤 소리가 있는지는 `earshot sounds`, 특정 디자인은 `--sound <id>`. 결과가 장면 분위기와 안 맞으면 `--bright`/`--hard`/`--size`(-1..1)로 다듬는다.
배치 스크립트가 소리마다 정점을 직접 재므로 정점 표는 필요 없다.

## 3. 움직임 기록 뽑기 → `data/motion-events.json`
미리보기 서버를 잠깐 띄워 장면 타임라인을 읽는다(화면 검토용이 아니라 데이터 추출용. 끝나면 끈다).
```powershell
npx hyperframes preview --background --no-open --port=3011
node ~\.claude\skills\hyperframes-sfx\tools\extract-motion-events.cjs "http://127.0.0.1:3011/api/projects/<URL 인코딩한 프로젝트 이름>/preview" data/motion-events.json
npx hyperframes preview --stop
```
- 장면 타임라인에 `tl.__hfm`(시로 파인튜닝의 `assets/js/motion.js` HFM 기록)이 있으면 그것을, 없으면 GSAP 트윈을 훑어
  "작게+투명에서 커지며 등장 = pop", "0.6초 이상 위치 이동 = move"로 분류한다.
- puppeteer-core·chrome-headless-shell은 npx 캐시와 `~\.cache\hyperframes\chrome`에서 자동으로 찾는다. 못 찾으면 3·4번째 인자로 준다.
- `pageerror`가 찍히면 장면 스크립트 오류다. 고치고 다시 뽑는다.

## 4. 배치하고 효과음 WAV 뽑기
```powershell
$out = "output/sfx-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
if (Test-Path -LiteralPath $out) { throw "이미 있는 폴더 $out" }
python "$HOME/.claude/skills/hyperframes-sfx/tools/build-sfx.py" . --tracks --out "$out"
```
- **`--tracks`를 기본으로 붙인다**(2026-12-27 사용자: 겹치는 소리 중 하나만 지울 수 있어야 함). 소리마다 클립 하나, 겹치면 다른 트랙:
  - `효과음 (트랙 분리).xml`: Premiere에서 가져오면 소리가 하나씩 잘린 시퀀스가 된다. `클립/`의 WAV를 쓰므로 폴더째 옮긴다(XML에는 절대 경로가 적혀 있다).
  - `트랙/NN 갈래.wav`: 트랙마다 영상 길이 WAV.
  - `--preview`를 같이 주면 Studio 타임라인에도 클립 하나씩 들어간다. 사용자가 거기서 지우거나 옮긴 뒤에는 `--from-studio --tracks`로 그 상태 그대로 다시 뽑는다(`--preview`를 다시 돌리면 지운 것이 되살아난다).
- 프로젝트 폴더에서 실행한다. `--out`에 새 경로를 지정해 기존 결과를 보존한다. `효과음.wav`와 `data/sfx-cues.json`을 확인한 뒤 영상·내레이션과 묶을 때는 [narrated-video](../narrated-video/SKILL.md)의 XML 절차를 따른다.
- 규칙(공식 HyperFrames sound.md): 적게, 화면에 원인이 있는 것만. 정점은 그림보다 1프레임 뒤.
  - 장면 전환: 루트에 `const SEAMS = [["a","b","pop"|"push"|"swap"], ...]` 표가 있으면 pop=swoosh-in, push·swap=whoosh. 없으면 맞닿은 장면 경계마다 whoosh.
  - 등장 pop/zoom = pop, 큰 재배치 = 작은 whoosh(전환 0.35초 안이면 생략), 같은 종류 0.3초 안 중복은 하나만.
  - 소리 있는 영상(`<video data-has-audio="true">`, 방송 클립 등)이 나오는 동안은 넣지 않는다.
- 프로젝트별 조정은 `data/sfx-config.json`:
  ```json
  {"seams": "auto", "vol": {"seam": 0.55, "move": 0.3, "pop": 0.32, "click": 0.6, "rise": 0.5},
   "extra": [{"scene": "s2b", "t": 4.12, "kind": "click"}, {"at": 39.79, "kind": "rise"}]}
  ```
  `"auto": false`면 움직임 기록 없이 `extra`만 놓는다(모션 캔버스처럼 원인이 영상 안에 있을 때). `extra`의 `kind`가 위 표에 없으면 `assets/sfx/<kind>_*.wav`를 쓰고, 일부러 겹쳐 쌓은 것은 지우지 않는다.
  `"groups": {"충격": ["boom", "thud"], "깨짐": ["rock", "glass"]}`로 트랙을 갈래로 나눈다. 예시: `게임 파괴\tools\sfx.py`(모션 캔버스 큐와 흔들림 표에서 `extra`를 만듦).
  포인터 클릭, 인트로 섬광처럼 자동으로 못 찾는 것은 `extra`에 장면 기준(`scene`+`t`) 또는 영상 기준(`at`) 정점 시각으로 넣는다.
- `index.html`에 예전 `SFX:BEGIN~END` 블록이 남아 있으면 경고가 뜬다. 그대로 렌더하면 효과음이 섞이므로 사용자에게 알리고 `--remove`(사용자 확인 후).
- Studio에서 타이밍을 바꿨으면 3 → 4를 다시 돌린다.

## 5. 더빙·자막 분리 (Premiere로 넘길 때)
```powershell
python ~\.claude\skills\hyperframes-sfx\tools\export-stems.py <프로젝트 폴더> "<원본 녹음.wav>" "<원본.srt>" <출력 폴더>
```
- `index.html`의 `narration*` `<audio>` 배치(`data-start`, `data-media-start`, `data-duration`)대로 **원본 녹음 WAV**를 잘라 영상 길이 `더빙.wav`에 놓는다(음량·속도 손대지 않음).
- SRT의 각 줄을 그 줄이 속한 내레이션 토막의 영상 시각으로 옮겨 `자막.srt`. 토막 끝을 넘는 줄은 잘라 경고로 알린다.
- 사용자가 저장 위치를 정하면 그 폴더(예: `문서\소리 녹음\<녹음 이름> ...\`)에 새 폴더를 만들어 복사한다. 기존 폴더·파일은 덮지 않는다.

## 확인과 보고
- `ffprobe`로 길이(= 루트 `data-duration`), 48kHz, 스테레오 확인. 스크립트가 찍는 peak가 1을 넘으면 `vol`을 낮춘다.
- 보고: 개수(종류별), 출력 절대 경로, 빠진 소리 묶음, 남아 있는 SFX 블록 여부. 귀로 듣지 않았으면 그렇다고 말한다.
- 소리 있는 영상의 원래 소리는 효과음 WAV에 없다(영상 쪽에 남음).
