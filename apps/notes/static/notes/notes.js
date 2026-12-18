// Flow for <figure class="diagram animate">: its dashed arrows move only while it is on screen.
(function () {
  var figures = document.querySelectorAll(".diagram.animate");
  if (!figures.length || !("IntersectionObserver" in window)) return;
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      entry.target.classList.toggle("playing", entry.isIntersecting);
    });
  });
  figures.forEach(function (figure) { observer.observe(figure); });
})();
