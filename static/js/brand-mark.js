// Brand mark: plays the [ // ] -> </> -> chart morph once on load and again on hover.
// The animation lives in templates/_brand_mark.html (SMIL, begin="indefinite"); reduced-motion users see the still mark.
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  document.querySelectorAll("svg.mark").forEach(function (svg) {
    var anims = svg.querySelectorAll("animate");
    if (!anims.length || !anims[0].beginElement) return;
    var busyUntil = 0;

    function play() {
      var now = Date.now();
      if (now < busyUntil) return;
      busyUntil = now + 4200;
      anims.forEach(function (a) { a.beginElement(); });
    }

    setTimeout(play, 400);
    (svg.closest("a, .app-row") || svg).addEventListener("mouseenter", play);
  });
})();
