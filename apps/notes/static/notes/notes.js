// Flow highlight for <figure class="diagram animate">: a glow runs down each arrow in step
// order and lights the boxes it reaches. It only runs while the diagram is on screen.
(function () {
  var figures = document.querySelectorAll(".diagram.animate");
  if (!figures.length || !("IntersectionObserver" in window)) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      entry.target.classList.toggle("playing", entry.isIntersecting);
    });
  }, { threshold: 0.25 });

  figures.forEach(function (figure) {
    figure.querySelectorAll(".step .edge").forEach(function (edge) {
      var flow = edge.cloneNode(false);
      flow.setAttribute("class", "flow");
      flow.setAttribute("pathLength", "1");
      flow.removeAttribute("marker-end");
      flow.setAttribute("aria-hidden", "true");
      edge.after(flow);
    });
    observer.observe(figure);
  });
})();
