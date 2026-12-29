import {Circle, makeScene2D, Node, Rect} from '@motion-canvas/2d';
import {
  all,
  createSignal,
  finishScene,
  linear,
  waitUntil,
} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  const start = -380;
  const end = 380;
  const duration = 1.6;
  const upper = createSignal(start);
  const lower = createSignal(start);

  // Keep both tracks between the title and subtitle areas.
  view.add(
    <Node y={-97.5}>
      {[upper, lower].map((position, row) => (
        <Node y={row === 0 ? -146 : 146}>
          <Rect width={end - start} height={14} fill={'#2b394a'} />
          {[start, 0, end].map(x => (
            <Circle x={x} size={38} fill={'#56687d'} />
          ))}
          <Circle x={position} size={124} fill={row ? '#ffa65a' : '#63ceff'} />
        </Node>
      ))}
    </Node>,
  );

  yield* waitUntil('together');
  yield* all(upper(end, duration, linear), lower(end, duration, linear));

  yield* waitUntil('double-speed');
  yield* all(
    upper(start, duration, linear),
    lower(start, duration / 2, linear),
  );

  yield* waitUntil('end');
  finishScene();
});
