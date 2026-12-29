# claude-skills

영상 작업(Motion Canvas 숏츠, HyperFrames, Premiere 후처리, 발표 자료, 썸네일)에 쓰는 전역 스킬 모음.
`install.ps1`이 이 저장소의 각 스킬을 `~/.claude/skills`, `~/.agents/skills`, `~/.codex/skills`에 연결한다.
스킬을 한 곳에서 고치면 세 곳에 같이 반영된다.

## 숏폼을 만들 때

| 하려는 작업 | 먼저 열 문서 |
|---|---|
| 모션 캔버스로 세로 영상 만들기, 장면 수정, 마커와 녹음 맞추기 | [motion-canvas-shorts](skills/motion-canvas-shorts/SKILL.md)와 [속도 비교 예제](skills/motion-canvas-shorts/kit/src) |
| 대사에 맞는 움직임과 손그림 화살표·도형 고르기 | [motion-graphics](skills/motion-graphics/SKILL.md) |
| 대본·WAV·SRT에서 출발해 HyperFrames 합성, 렌더 검사와 Premiere XML까지 진행하기 | [narrated-video](skills/narrated-video/SKILL.md) |
| 겹치는 효과음을 따로 편집할 수 있도록 트랙과 클립으로 나누기 | [hyperframes-sfx](skills/hyperframes-sfx/SKILL.md) |

## 다른 스킬

| 스킬 | 용도 |
|---|---|
| `hyperframes-house-rules` | HyperFrames 작업 공통 규칙. `~/.hyperframes-studio/CLAUDE.md`가 불러온다 |
| `hyperframes-light-longform` | 밝은 HyperFrames 롱폼 스타일과 `kit/` |
| `hyperframes-motion` | 등장, 퇴장, 재배치, 장면 전환 키트(motion.js)와 저세상개발자 자캐 포즈 전환(cameo) |
| `shorts-landscape` | 세로 숏츠를 가로(1920x1080)판으로 옮기는 절차 |
| `shorts-compilation` | 숏츠 (가로) 시퀀스를 이어 붙인 Premiere 합본과 챕터 |
| `premiere-post-edit` | Premiere 편집 뒤 소재 복사·이름 정리·경로 재연결 |
| `shorts-linebreak` | 쇼츠 자막용 구절 줄나눔 |
| `reference-links` | 대본 속 URL 정리 |
| `dubbing-fix` | 더빙 녹음에서 꼬인 재시도를 잘라 마지막 테이크만 남기기 |
| `live-subtitle` | 라이브 녹화 → 롱폼 SRT 자막 → Premiere 프로젝트 |
| `presentation` | reveal.js + Vite 발표 슬라이드(옴니고딕), 유튜브 타임라인 목차 |
| `youtube-thumbnail` | 주제마다 15가지 형식을 구상하고 형식마다 HTML로 짜는 썸네일 시안(theSVG 로고, 스톡 사진 MCP) |

`premiere-post-edit`, `shorts-compilation`, `shorts-landscape`에는 `F:\숏츠 편집\` 같은
작성자 PC의 드라이브 경로가 들어 있다. 다른 PC에서는 그 경로를 자기 환경에 맞게 읽어야 한다.
세 스킬이 쓰는 Premiere 프로젝트 도구(파이썬 스크립트, 작업 기록 `HANDOVER.md`)는
`skills/shorts-landscape/tools/`에 있다. 실행하려면 Python 3가 필요하다.

`dubbing-fix`, `live-subtitle`은 스킬 파일만 여기 있고, 실행하는 파이썬 스크립트(`dubfix/`, `livesub/`)와
`.venv`, API 키 `.env`는 `~/필사` 작업 폴더에 있다. 그 폴더가 없는 PC에서는 동작하지 않는다.

## 제작 샘플

화면 그대로 찍은 최종본만 올렸다(슬라이드에 쓴 이미지 원본, 글꼴 파일은 없음). 각 폴더의 README에서 장마다 넘겨 보거나 PDF로 연다.

**발표 슬라이드** (`presentation` 스킬, reveal.js + Vite, 옴니고딕)

| 덱 | 장수 | 보기 |
|---|---|---|
| 코딩 테스트 | 23 | [슬라이드](samples/presentation/coding-test/README.md), [PDF](samples/presentation/coding-test/coding-test.pdf) |
| 게임 훈수 | 33 | [슬라이드](samples/presentation/game-feedback/README.md), [PDF](samples/presentation/game-feedback/game-feedback.pdf) |
| 프로그래밍 언어 | 20 | [슬라이드](samples/presentation/programming-language/README.md), [PDF](samples/presentation/programming-language/programming-language.pdf) |

[![프로그래밍 언어 표지](samples/presentation/programming-language/01.jpg)](samples/presentation/programming-language/README.md)

**썸네일 시안** (`youtube-thumbnail` 스킬, 주제: 프로그래밍 언어). 형식마다 주제에 맞게 구상하고 HTML을 따로 짰다. 언어 로고는 theSVG, 05, 11, 14의 배경은 Unsplash 사진. 구상 계획은 [`PLAN.md`](skills/youtube-thumbnail/kit/example-lang/PLAN.md), 한 장씩 크게 보기는 [여기](samples/thumbnails/programming-language/README.md).

![썸네일 시안 15장](skills/youtube-thumbnail/references/example-contact-sheet.png)

## 설치

```powershell
git clone https://github.com/sesang06/claude-skills.git "$env:USERPROFILE\claude-skills"
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\claude-skills\install.ps1"
```

- 같은 이름의 기존 스킬 폴더는 지우지 않고 `~/claude-skills-backup/<시각>/`으로 옮긴다.
- 여러 번 실행해도 된다. 새 스킬을 `skills/`에 추가한 뒤 다시 실행하면 연결된다.
- 저장소 위치는 어디든 상관없다. 스크립트가 자기 위치를 기준으로 연결한다.

## 스킬 추가·수정

1. `skills/<이름>/SKILL.md`를 만들거나 고친다. `~/.claude/skills/<이름>`에서 고쳐도 같은 파일이다.
2. 새 스킬이면 `install.ps1`을 다시 실행한다.
3. 커밋하고 push한다. 다른 PC에서는 `git pull` 후 새 스킬이 추가됐다면 `install.ps1`을 다시 실행한다.

`~/.claude/skills/synced`(claude.ai가 동기화하는 스킬)는 이 저장소에 넣지 않는다.

`presentation`, `youtube-thumbnail`은 글꼴 파일을 담지 않는다. 옴니고딕은 사용자 라이선스 글꼴이고,
썸네일용 무료 글꼴은 `youtube-thumbnail/SKILL.md`의 받는 곳에서 각자 받는다.
`youtube-thumbnail/references/thumbnail-formats-15-*.jpg`는 썸네일 형식 레퍼런스로 함께 둔다(출처: The Retention Lab, theretentionlab.com/thumbnail).
