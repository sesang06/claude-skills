---
name: motion-canvas-shorts
description: Motion Canvas로 세로 숏폼·숏츠·쇼츠 설명 영상을 만들거나 수정하고 검수한다. 모션 캔버스에서 새 프로젝트나 장면 추가, 글자 없는 시각화, 내레이션과 마커 맞추기, 특정 동작의 속도 조절, 미리보기와 영상 내보내기에 사용한다. 특히 anniversary의 src/projects, src/scenes, .meta를 함께 다룰 때 쓴다.
---

# Motion Canvas 숏폼 제작법

내레이션에서 **무엇이 달라지는지** 찾고 그 변화를 화면에서 직접 보여 준다.
예를 들어 “거리는 같은데 두 배 빨라졌다”면 두 물체의 출발점과 도착점을 맞춘다.
처음엔 함께 도착하고, 다음엔 한쪽이 도착할 때 다른 쪽이 절반만 온 모습을 보여 준다.

## 작업 범위

- 최신 요청과 대상 프로젝트의 지침을 우선한다. 먼저 현재 프로젝트 이름이나 미리보기 URL로 엔트리를 찾는다. 장면 번호는 `makeProject({scenes: [...]})` 배열 순서로 센다.
- 계획 요청이면 대사 구간, 화면에서 벌어질 일, 필요한 소재, 편집 마커를 정리한다. 제작 요청이면 그 내용을 바탕으로 장면까지 구현한다. 녹음이 없어도 마커를 두고 먼저 만들 수 있다.
- [motion-graphics](../motion-graphics/SKILL.md)에서 장면의 뜻에 맞는 움직임을 고른다. 대본·녹음에서 HyperFrames 합성, 효과음, Premiere XML까지 이어갈 때는 [narrated-video](../narrated-video/SKILL.md)를 함께 쓴다. 완성된 세로판의 가로 재배치는 [shorts-landscape](../shorts-landscape/SKILL.md)를 따른다.

## 새 프로젝트 만들기

`anniversary`처럼 Vite가 `./src/projects/*.ts`를 읽는 작업 폴더에서는 새 영상마다 엔트리를 한 개 추가한다. 다른 구조라면 해당 프로젝트의 Vite 설정과 이웃 엔트리를 따른다.

| 작업 | 참고 파일 | 바꿀 부분 |
|---|---|---|
| 영상 구성 | [speed-short.ts](kit/src/projects/speed-short.ts) | 이름을 바꾸고 `?scene`으로 가져온 장면을 재생 순서대로 넣는다. |
| 영상 규격 | [speed-short.meta](kit/src/projects/speed-short.meta) | 새 숏폼은 세로 1080×1920, 렌더 60fps. 미리보기 fps와 별개다. |
| 한 장면 | [speed-compare-short.tsx](kit/src/scenes/speed-compare-short.tsx) | `makeScene2D`에서 피사체를 배치하고 마커마다 동작을 실행한다. |
| 장면 시간표 | [speed-compare-short.meta](kit/src/scenes/speed-compare-short.meta) | 같은 이름의 씬에 대응한다. `targetTime`은 그 장면이 시작된 뒤 흐른 초다. |

네 파일이 한 세트다. 새 영상에서만 `kit/src`의 구조를 따라 대상 `src` 아래에 필요한 파일을 복사하고 파일명과 import를 함께 바꾼다. 예제는 외부 소재 없이 재생된다. 기존 영상은 현재 크기, fps, 배경, 내보내기 설정을 유지한다. 수정 직전 엔트리, 대상 장면, 두 종류의 `.meta`를 다시 읽는다.

## 화면 구성

- 기본은 글자 없는 화면이다. 제목, 자막, 라벨, 숫자 카운터, 피해량, 느낌표는 요청이 있을 때만 넣는다. 남은 횟수는 채워진 칸, 소지품은 아이콘, 속도 차이는 이동량으로 보여 준다.
- 한 컷의 주인공을 크게 잡는다. 비교할 때는 기준을 고정하고 같은 축척과 구도로 가까이 둔다. 전후 차이를 가리는 표시, 흰 외곽선, 글로우, 파티클, 장식 전환을 임의로 더하지 않는다.
- **Premiere에서 위아래에 제목과 자막을 얹는 형식**은 1080×1920 기준으로 화면 위에서 y=450~1275px 사이에 그림을 넣는다. Motion Canvas 중심 좌표로는 y=−510~315, 높이 825, 중심 −97.5다. `anniversary`의 `src/scenes/common/deformation-stage.tsx`에 `createBand`가 있다. 다른 레이아웃은 그 영상의 실제 여백을 따른다.
- 불투명 검정 합성용은 `#000000`을 쓴다. 알파가 필요한 소재는 프로젝트와 장면 양쪽에서 배경이 투명한지 확인한다.
- 요청한 화살표는 실제 미리보기 크기에서 배경과 대비시키고 끝을 대상에 맞춘다. 라벨은 기존 스타일을 따르며 이 프로젝트에서는 `JetBrains Mono` 굵기 800~900을 쓴다. 표시할 수식·각도·숫자는 LaTeX로 배치한다.
- 스프라이트는 진행 방향을 보고 이동 동작을 재생한다. 3D는 기존 `src/scenes/common/Three.ts` 브리지와 해당 프로젝트의 헬퍼를 우선한다. Blender에서 준비한 모델은 스케일, 피벗, 재질, 클립과 손·발의 접촉을 동작 중에도 확인한다.

## 타이밍과 수정

1. 내레이션 한 구절에서 따로 조절할 등장·이동·결과마다 `yield* waitUntil('이름')`을 둔다. 새 마커는 씬 `.meta`의 `timeEvents`와 맞춘다. 대사와 동시에 결과가 보여야 한다면 동작이 끝나는 시점도 확인한다.
2. 동시에 움직일 때는 `yield* all(...)`, 차례로 보일 때는 `chain`이나 `sequence`를 쓴다. 예제의 `double-speed`는 같은 거리를 한쪽만 절반 시간에 간다. 속도 수정은 해당 동작과 거기에 붙은 카메라·효과의 시간만 바꾼다.
3. 기존 마커의 이름과 시각은 사용자의 편집값이다. 소재 교체나 녹음 변경 때 다시 만들지 않는다. 장면을 나눌 때는 원래 영상 시각을 새 장면 시작점 기준으로 환산한다. 순서를 바꾼 뒤에는 전체 음성에 맞춰 경계를 다시 확인한다.
4. 위치와 모양은 신호에 연결한다. `useThread()`는 장면 제너레이터 안에서 호출한다. 벽시계나 이전 재생 상태에 의존하지 않는다. 반복 동작은 종료 시 정리한다.

## 영상과 음성

- `ffprobe`로 원본의 크기, 길이, 프레임률과 음성 유무를 확인한다. 원본은 보존하고 작업용 사본을 영상별 폴더에 둔다. 교체할 때는 해당 칸과 전환을 유지한다. 클립은 기본 정속으로 한 번 재생한다.
- “음성 덮어줘”는 녹음을 `src/audio`에 복사하고 엔트리에서 정적으로 import해 `makeProject({scenes, audio})`에 연결한다. 처음에는 `shared.audioOffset`을 0으로 두고 교체 시에는 기존 오프셋을 유지한다. 음성을 포함할 때 `rendering.exporter.options.includeAudio`를 켠다.
- 한 장면의 녹음만 바꿀 때는 재계산된 첫 프레임과 끝 경계로 구간을 구한다. 마지막 마커 뒤에도 동작이나 여백이 있을 수 있다. 전체 트랙의 사본에서 그 구간만 교체하고 양쪽 연결 지점을 확인한다.
- 녹음과 영상 길이가 다르면 차이를 보고한다. 임의로 음성을 자르거나 늘리지 않는다. 장면별 파일을 만들 때는 각 장면의 영상 전체 기준 시작 시각과 프로젝트 오프셋을 한 번씩만 반영한다.

## 확인과 전달

- 기존 서버를 먼저 확인한다. `anniversary`에서 새로 띄울 때는 `npm.cmd run serve -- --host 127.0.0.1`을 쓴다. Vite가 표시한 실제 주소에서 `/src/projects/프로젝트명`을 연다. 새 엔트리가 목록에 빠졌다면 다른 작업의 서버는 그대로 두고 빈 포트에서 새로 시작한다.
- `anniversary`에서는 `..\..\node_modules\.bin\tsc.cmd --noEmit -p .\tsconfig.json --pretty false`로 타입을 확인한다. 변경 파일 오류와 기존 저장소 오류를 구분한다. 실제 렌더에서 첫 화면, 마커 직후, 이동 중간, 끝, 뒤로 탐색한 화면을 본다. 직접 Player를 쓰면 재계산을 마친 뒤 한 번에 한 시각씩 탐색한다.
- 내보내기를 요청받으면 새 파일명으로 인코딩을 끝낸다. 음성 포함 MP4는 `@motion-canvas/ffmpeg`, 투명 MOV는 해당 플러그인이 있는 프로젝트에서 `anniversary/mov-alpha`를 쓴다. `narrated-video/kit/mc/export.cjs`의 결과는 배경이 들어간 무음 합성 소재다.
- 결과 파일의 경로를 `$video`에 넣고 아래 명령으로 크기, fps, 프레임 수, 길이와 오디오 트랙을 확인한다. 실제 영상의 대표 프레임도 확인한다. 한국어로 확인한 내용과 한계를 짧게 쓰고 미리보기나 실제 파일을 연결한다.

```powershell
ffprobe -v error -count_frames -show_entries 'stream=codec_type,width,height,avg_frame_rate,nb_read_frames,duration:format=duration' -of json "$video"
```
