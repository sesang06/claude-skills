# 손그림 화살표와 도형: 뜻에 맞게 골고루

원본은 사용자가 고른 MOV 26종(`F:/youtube_source/11_모션_오버레이`). 번호와 파일은
[hyperframes-motion의 선택표](../../hyperframes-motion/references/handdrawn.md)에 있다. 벡터로 새로 그린 화살표나 도구 기본 화살촉을 섞지 않는다.

| 뜻 | HF 번호 | MC `kind` | 놓는 법 |
|---|---|---|---|
| 흐름, 힘의 방향 | 36 | `line`, `lineCalm` | 짧으면 `body`를 2 이상으로 |
| 떨어진 둘의 관계, 밀려남 | 41 | `arch`, `archCalm` | 왼쪽에서 오른쪽이면 `flip`(아니면 아래로 휨) |
| 아래로 미끄러짐 | 42 | `hook` | 위에서 아래로 |
| 이것이 저것으로 바뀜, 옮겨 담김 | 45 | `loop`, `loopCalm` | 사이가 200px 넘을 때 |
| 위의 한 점을 바라봄 | 43 | `curl` | 아래에서 위로 |
| 여백에서 안쪽을 짚음 | 44 | `twirl` | 오른쪽 위에서 왼쪽 아래로 |
| 돌아서 올라감 / 멀리 내려감 | 46 / 47 | `climb` / `wander` | 넓은 빈 화면 |
| 바로 여기 | 48, 49 | `here`, `hereThin` | 촉 끝이 대상에 닿게 |
| 폭, 늘어남 | 38 | `span` | `from`, `to`를 값에 묶어 같이 늘림 |
| 높이, 깊이 | 37 | `rise` | 물체 옆 바깥에 |
| 한 덩어리 강조 | 4, 2, 5 | `ring`, `ringThin`, `circle` | 가로로 넓으면 63 |
| 바닥에 깔린 무리 | 63 | `targetWide` | 왼쪽 아래 작은 촉이 딸려 있음 |
| 정답 지점 | 57, 5 | `target`, `circleGood` | `circleGood`은 5번 원의 변형 |
| 네모난 칸 | 22 | `box` | 칸보다 조금 크게 |
| 틀림 | 10 | `cross` | 대상 위에 덮지 말고 옆이나 위 여백에 작게 |
| 맞음 | 17, 19, 21, 23 | `check`, `checkBrush` | MC의 두 표시는 17, 19번 |

## 규칙
- 색은 프로젝트 설정을 따른다. 여러 색으로 구분할 때는 문제에 빨강, 해결에 초록, 중립 설명에 남색을 쓴다. `anniversary`의 현재 생성 스크립트는 모두 `#417CC3`으로 굽는다.
- 한 순간에 표시는 하나, 짝을 이룰 때만 둘. 다음 비트가 시작되면 지운다.
- 표시와 배경의 대비를 확인한다. 흰 테두리를 쓰는 장면에서만 MC `outline`을 켠다.
- 한 장면에서 같은 종류를 두 번 넘게 쓰지 않는다. 같은 뜻을 되풀이하는 묶음(법선 네 개, 힘 네 개)은 하나로 센다.
- 획이 그려지는 원본은 0.45~0.7초에 그리고, 48, 49, 57번처럼 처음부터 보이는 원본은 밀려 들어오거나 커지며 나타나게 한다.

## Motion Canvas에서
`anniversary/src/scenes/common/destruction-marks.tsx`에서 `createInk`, `InkArrow`, `InkMark`를 가져온다. 이 컴포넌트와 `destruction-ink.ts`, `src/images/destruction-marks`의 그림은 해당 영상 프로젝트에 있다.
```tsx
const ink = createInk();
view.add(
  <>
    <InkArrow kind={'loop'} from={[-300, 0]} to={[120, 40]} progress={ink.progress} opacity={ink.opacity} />
    <InkMark kind={'targetWide'} width={900} height={300} position={[0, 200]} progress={ink.progress} opacity={ink.opacity} />
  </>,
);
yield* ink.draw(0.5);
yield* ink.fade();
```
- 3D 위의 점은 `project(shot, new Vector3(..))`를 `from`, `to` 함수 안에서 불러 카메라를 따라가게 한다.
- 새 종류는 `scripts/bake-destruction-marks.py`의 `MARKS`에 더하고 실행한다. 가는 원본은 `GROW`로 굵게.

## HyperFrames에서
원본 MOV는 별도 소재다. 위치가 다르면 `--root`에 원본 폴더를 지정한다. 다음은 `index.html`이 있는 프로젝트에서 41번을 쓰는 예다. `--id`는 프로젝트 안에서 중복되지 않게 정한다.

```powershell
python "$HOME/.claude/skills/hyperframes-motion/scripts/ink_mov.py" 41 --project . --id route-link --tint '#417CC3' --x 800 --y 275 --at 1.6
```
