---
name: narrated-video
description: 대본과 녹음(wav, srt)으로 숏폼이나 롱폼을 처음부터 끝까지 만드는 순서와 공용 도구. 모션 캔버스로 설명 장면을 만들어 하이퍼프레임에 얹고, 게임 영상을 붙이고, 효과음을 트랙으로 나누고, 렌더해서 Premiere XML 하나로 묶는다. 사용자가 노션 대본이나 녹음을 주며 "숏폼 만들어줘", "롱폼 만들어줘", "이런 식으로 영상 만들어줘", "모션캔버스로 뽑고 하이퍼프레임으로", "이 녹음으로 해줘", "효과음 입혀서 xml로 내보내줘", "하이퍼프레임도 렌더", "srt에 맞춰줘"를 말할 때 사용. hyperframes-house-rules, hyperframes-sfx와 함께 쓴다.
---

# 대본과 녹음에서 Premiere XML까지

2026-12-27 "게임 파괴" 롱폼(12분 53초, 1920x1080 30fps)과 숏폼(1분 26초, 1080x1920 60fps)을 이 순서로 만들었다.
PowerShell에서 `$N = "$HOME/.claude/skills/narrated-video"`로 둔다. `$N/tools`는 전체 경로로 실행하고, `$N/kit`은 영상마다 복사해서 채운다.
모션 캔버스 세로 장면의 구성, 마커와 음성 편집은 [motion-canvas-shorts](../motion-canvas-shorts/SKILL.md), 움직임과 표시는 [motion-graphics](../motion-graphics/SKILL.md)를 참고한다.
화면 규칙은 `hyperframes-house-rules`, 롱폼 배경은 `hyperframes-backgrounds`, 자캐와 움직임은 `hyperframes-motion`을 같이 읽는다.

## 도구 준비

- 영상 작업 폴더에 Motion Canvas와 Vite가 설치돼 있어야 한다. FFmpeg, ffprobe, Node.js, Python 3, NumPy와 Pillow를 확인한다. HyperFrames 합성에는 해당 CLI가 필요하다.
- `kit/mc/open.cjs`는 Codex 캐시 또는 프로젝트에 설치된 Playwright와 Sharp를 쓴다. 자동 탐색이 실패하면 `$env:NODE_TOOLS`를 두 패키지가 있는 `node_modules` 경로로, `$env:CHROME`을 Chromium 실행 파일로 설정한다.
- 효과음 분리는 [hyperframes-sfx](../hyperframes-sfx/SKILL.md)의 `build-sfx.py --tracks`를 쓴다. 예시의 원본 영상, 녹음, 효과음, 손그림 MOV는 각 작업 폴더에서 준비한다.

## 받는 것과 내는 것
- 받는 것: 노션 대본, 녹음 WAV, 그 녹음의 SRT. 녹음이 아직 없으면 대본으로 장면을 먼저 만들고 시각은 나중에 SRT로 맞춘다. 녹음을 다듬는 일은 `dubbing-fix`.
- 내는 것: 렌더 MP4(내레이션만), 효과음 폴더, Premiere XML 하나. 제목, 자막, 게임 이름은 Premiere에서 사용자가 얹는다.
- 렌더와 내보내기는 사용자가 말했을 때 한다. "일단 작업 먼저"라고 하면 화면까지만 만들고 멈춘다.

## 숏폼과 롱폼의 차이
| | 숏폼 | 롱폼 |
|---|---|---|
| 규격 | 1080x1920 60fps | 1920x1080 30fps |
| 배경 | 순검정 `#000000` | 고른 배경 13종, 모션 캔버스 장면 안에 깐다 |
| 그림 자리 | y 450~1275만 (`band`) | 전체 화면. 자캐가 나오는 구간만 구석을 비운다 |
| 글자 | 없음 | 원리에 꼭 필요한 숫자만 |
| 게임 영상 | 그림 자리 안 1080x826 | 처음부터 전체 화면 |
| 자캐 | 넣지 않는다 | 장면 위 구석에 겹친다 |
| `index.html` | `build-index.py`로 충분 | 자캐, 카드, 흔들림이 있으면 `게임 파괴\tools\build.py`를 본떠 영상 전용으로 짠다 |

공통: 전환은 크로스 디졸브 0.133초만. 이름표와 스티커 대신 **대사가 말하는 원리가 실제로 움직이게** 만든다. 한 컷에 볼 것 하나(견주는 것은 한 화면에). UI 색은 `#417CC3` 하나.

## 순서

### 1. 줄마다 무엇이 움직이는지 정한다
SRT를 줄 번호와 함께 뽑아 표로 만든다: 줄, 대사, 화면에서 일어나는 일, 모션 캔버스인지 게임 영상인지. 게임을 소개하는 줄은 그 게임 영상, 원리를 말하는 줄은 모션 캔버스.
공식 영상에 그 장면이 정말 있는지 먼저 본다. GTA4 트레일러에는 차가 찌그러지는 장면이 없어 3D로 대신했다. 이런 대체는 사용자에게 말한다.

### 2. 모션 캔버스 장면 (`anniversary`)
1. `output/<영상>/`을 만들고 `$N/kit/mc/`의 파일을 복사한다. `plan.example.json`은 `plan.json`으로 이름을 바꿔 채운다. 녹음과 자막은 `narration.wav`, `narration.srt`로 복사한다(원본 그대로).
2. 큐 자리는 `plan.json`에만 적는다. `[자막 줄 번호, 더할 초]`나 `["대사 첫머리", 더할 초]`. 자막 줄이 다시 나뉠 수 있으면 대사로 적는다. `tail`은 녹음이 끝난 뒤 남기는 초(숏폼 0, 롱폼 2).
3. 장면은 `src/scenes/<영상>-<장면>-short.tsx`(롱폼은 `-long`), 시작마다 `waitUntil("큐")`, 마지막은 `waitUntil("end")`. 프로젝트는 `src/projects/<영상>-short.ts`. 세로는 `common/deformation-stage.tsx`(그림 자리, 디졸브), 롱폼은 `common/destruction-*`를 다시 쓴다. 이미 만든 장면은 고치지 말고 가져다 쓴다.
4. `output/<영상>/`에서 `python timing.py`로 전체 차이를 먼저 본다. 편집기에서 옮긴 큐는 `plan.json`을 그 시각에 맞춘다. 새 장면은 `python timing.py --write`로 `.meta`를 쓴다. 기존 큐를 강제로 덮어쓰지 않는다.
5. `anniversary` 폴더에서 `npm.cmd run serve -- --port 9051 --strictPort --host localhost`로 서버를 띄운다. 포트가 사용 중이면 빈 포트를 골라 `plan.json`의 `port`도 맞춘다. 직접 띄운 서버만 작업 후 종료한다.
6. `output/<영상>/`에서 `node sheet.cjs <장면키> <시트.jpg> 25,30,34`로 큐마다 화면을 직접 본다. 시각은 영상 전체 기준 초다. 숏폼은 `outside band`가 0이어야 한다.
7. 같은 폴더에서 `node export.cjs <새폴더> [장면키]`로 **하나씩** 뽑고 `VERIFIED`가 나온 것만 쓴다. 이 도구의 MP4는 배경을 포함한 무음 합성 소재다. 내레이션은 다음 단계에서 한 번만 넣는다. 투명 MOV가 필요하면 Motion Canvas의 알파 내보내기를 쓴다.

### 3. 하이퍼프레임
1. `~\.hyperframes-studio\<이름>\`에 새 프로젝트. 녹음은 `assets/audio/narration.wav`, 모션 캔버스는 `assets/mc/mc-<장면>.mp4`.
2. `$N/kit/hf/film.example.json`을 `film.json`으로 채운다. `clips` = 게임 영상에서 자를 곳, `show` = 화면에 다 보이는 시각과 다음 화면으로 다 넘어간 시각.
3. HyperFrames 프로젝트 폴더에서 `python "$N/tools/clips.py" .` 다음 `python "$N/tools/build-index.py" .`을 실행한다. 클립 도구는 같은 이름의 파일을 덮어쓰므로 기존 작업에서는 필요한 클립 이름만 인자로 지정하고 원본을 보존한다. 새 프로젝트의 빈 `index.html`을 교체할 때만 `--force`를 쓴다. 사용자가 고친 부분은 직접 반영한다.
4. `lint`, 그리고 `check --json --range a,b --samples 2`를 구간으로 나눠서. 통째로 돌리면 오래 걸린다.
5. `hyperframes open .`으로 앱에 띄운다. 앱에 안 띄우면 사용자는 새 프로젝트를 못 본다.
6. 프로젝트 `CLAUDE.md` 끝에 녹음 이름, 시간표 위치, 다시 만드는 순서를 적는다.

### 4. 효과음 (`hyperframes-sfx`)
1. 소리는 `게임 파괴\assets\sfx\`의 38종(3개씩)에서 쓰는 것만 `assets/sfx/`로 복사한다. 없는 소리만 `earshot`으로 새로 만든다.
2. `$N/kit/hf/sfx.py`를 `tools/sfx.py`로 복사해 자리표를 채운다. **`at`은 닿는 순간이다.** 큐는 움직임의 시작이라 닿을 때까지의 시간을 더한다. 모션 캔버스는 `cue()`로 적어야 게임 영상에 가려진 소리가 빠진다. 게임 영상은 `clip()`으로 적고 프레임 차이로 부딪히는 순간을 찾는다.
3. `python tools/sfx.py`로 자리표를 쓴다. `$take = Get-Date -Format 'yyyyMMdd-HHmmss'`와 `$sfx = "output/sfx-$take"`를 설정하고 `python "$HOME/.claude/skills/hyperframes-sfx/tools/build-sfx.py" . --tracks --out "$sfx"`를 실행한다. 출력에서 빠진 소리가 없는지 확인한다.
4. 원인이 화면에 없는 소리는 넣지 않는다. 1분 26초에 73개, 12분 53초에 229개였다.

### 5. 렌더, 검사, XML
렌더 전에 `index.html`에 `SFX:BEGIN` 블록이 없는지 확인한다. 렌더와 효과음 분리는 함께 진행할 수 있다. XML은 두 작업이 끝나고 `$sfx`에 실제 클립이 담긴 `효과음 (트랙 분리).xml`이 있을 때 만든다. `premiere.py`는 48kHz 스테레오 내레이션 WAV를 읽는다. 변환이 필요하면 원본을 보존하고 작업용 사본을 쓴다. 소스 영상이 30fps인 경우에도 XML 시퀀스는 효과음에 맞춰 60fps다.

```powershell
$video = "renders/film-$take.mp4"
if (Test-Path -LiteralPath $video) { throw "이미 있는 파일 $video" }
node "$HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs" render --fps 60 --workers 2 --output "$video"  # 롱폼은 --fps 30
if ($LASTEXITCODE) { throw '렌더 실패' }
python "$N/tools/check-film.py" video . "$video"
if ($LASTEXITCODE) { throw '영상 확인 필요' }
python "$N/tools/premiere.py" . "$video" "$sfx" --name "시퀀스 이름"
if ($LASTEXITCODE) { throw 'XML 생성 실패' }
python "$N/tools/check-film.py" sound . "$video" "$sfx" "$sfx/모아보기.jpg"
python "$N/tools/check-film.py" xml "$sfx"
```
- `sound`의 모아보기를 직접 보고, 소리가 그림보다 이르거나 늦으면 `tools/sfx.py`를 고쳐 다시 뽑는다. 효과음 폴더를 다시 뽑으면 `premiere.py`도 다시 돌린다.
- 자막은 효과음 폴더에 `자막.srt`로 넣어 준다.
- 휴대폰에서 듣도록 내레이션과 효과음을 섞은 720p 확인용을 보낸다(30MB 아래). 편집용이 아니라고 적는다.

### 6. 보고
XML 경로, 렌더 경로, 효과음 개수와 트랙 수, 잰 것, 못 한 것(귀로 듣지 않음, Premiere에서 열지 않음). XML은 파일 위치를 기억하므로 프로젝트 폴더를 옮기지 말라고 알린다.

## 겪은 문제
- **내보내기가 첫 프레임 전에 멈춤, `Target crashed`:** 메모리가 모자라거나 Vite가 예전 페이지를 준 것이다. 남은 메모리를 보고 하나씩 다시 돌린다.
- **3D가 비어 나옴:** 오류 없이 WebGL이 끊긴 것이다. 한 번에 한 장면만 열고, `export.cjs`가 끊긴 횟수를 센다.
- **"애니메이션이 느린 것 같다":** 큐는 맞아도 움직임이 큐에서 시작해 말보다 늦게 끝난다. 그 말이 나올 때 이미 보이도록 0.1~0.5초 앞당긴다.
- **롱폼에서 배경이 장면과 어긋남:** 배경을 하이퍼프레임에 따로 깔지 말고 모션 캔버스 안에 둔다. 게임 영상이 덮는 동안 모션 캔버스는 배경만 남긴다.
- **lint는 통과했는데 클립이 빔:** 하위 장면의 `#<id>-root`는 합칠 때 없어진다. `check`까지 돌린다.
- **"안 보이는데?":** 사용자가 보는 곳이 모션 캔버스(9000)인지 하이퍼프레임 앱인지 먼저 가린다. 9000번 서버는 새 프로젝트 파일이 생기면 다시 켜야 목록에 나온다.
- **안 보이는 것에 소리가 남:** 게임 영상이 덮는 동안에도 모션 캔버스는 계속 움직인다. 숏폼에서 발자국 둘과 점 둘이 그랬다. 모아보기는 종류를 골라 보지 말고 전부 본다.
- **장면이 바뀔 때 몇 프레임 검게 빔:** 앞 그림을 다 지운 뒤 다음 그림을 켜면 생긴다. 둘을 겹쳐 디졸브한다. `check-film.py video`가 모든 프레임을 본다.
- **효과음이 목소리만큼 큼:** `thud`, `glass-small`, `snow`가 그랬다. `kit/hf/sfx.py`의 음량은 낮춘 값이다.

## 보기
- 숏폼: `~\.hyperframes-studio\게임 파괴 숏폼\`, 장면 `anniversary\src\scenes\deformation-*-short.tsx`
- 롱폼: `~\.hyperframes-studio\게임 파괴\`(그 폴더의 `CLAUDE.md`에 사용자가 고친 규칙), 장면 `destruction-*-long.tsx`. 롱폼의 대본 시간표, 피사체 당기기, 움직임 재기는 `anniversary\output\destruction\`과 `output\destruction-long-*.cjs`.
