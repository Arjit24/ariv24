// Brand mark: loops the [ // ] -> </> -> chart morph slowly.
// The animation lives in templates/_brand_mark.html (SMIL, begin="indefinite"); reduced-motion users see the still mark.
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  document.querySelectorAll("svg.mark animate").forEach(function (a) {
    if (a.beginElement) a.beginElement();
  });
})();
