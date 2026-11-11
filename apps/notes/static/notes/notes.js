// Plays each <figure class="diagram animate"> once, when it scrolls into view.
(function () {
  var figures = document.querySelectorAll(".diagram.animate");
  if (!figures.length || !("IntersectionObserver" in window)) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("in-view");
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.35 });

  figures.forEach(function (figure) {
    figure.classList.add("armed");
    observer.observe(figure);
  });
})();
