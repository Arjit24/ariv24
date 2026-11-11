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

// Contents: mark the section being read in the sidebar, and close the mobile box after a jump.
(function () {
  var links = document.querySelectorAll(".toc-side .toc a");
  if (!links.length) return;
  var headings = Array.prototype.map.call(links, function (a) {
    return document.getElementById(decodeURIComponent(a.hash.slice(1)));
  });
  var ticking = false;

  function update() {
    ticking = false;
    var current = -1;
    headings.forEach(function (h, i) {
      if (h && h.getBoundingClientRect().top < window.innerHeight * 0.3) current = i;
    });
    links.forEach(function (a, i) {
      if (i === current) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  }

  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
  }, { passive: true });
  update();

  var box = document.querySelector(".toc-top");
  if (box) box.addEventListener("click", function (e) {
    if (e.target.closest("a")) box.open = false;
  });
})();
