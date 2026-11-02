// Brand mark: loops the [ // ] -> </> -> chart morph slowly.
// The animation lives in templates/_brand_mark.html (SMIL, begin="indefinite"). It plays even with
// reduced motion on: it is small and slow, and the owner wants it always visible.
(function () {
  document.querySelectorAll("svg.mark animate").forEach(function (a) {
    if (a.beginElement) a.beginElement();
  });
})();
