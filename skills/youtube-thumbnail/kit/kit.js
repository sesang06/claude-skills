// <div data-svg="../assets/info-lang.svg"> 안에 SVG를 인라인으로 넣고(그래야 SVG 글자에 웹폰트가 먹는다),
// 글꼴과 제목 그리기가 끝나면 window.__ready = true (render.mjs가 기다린다).
// 페이지 끝에서 thumb.js보다 먼저 불러온다: <script src="../kit.js"></script><script src="../thumb.js"></script>
(async () => {
  await Promise.all([...document.querySelectorAll('[data-svg]')].map(async (el) => {
    el.innerHTML = await (await fetch(el.dataset.svg)).text();
  }));
  await document.fonts.ready;
  await new Promise((ok) => setTimeout(ok, 400));
  window.__ready = true;
})();
