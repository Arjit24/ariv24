// Home: one app's details are always open under the dock: the first app's to begin with, then whichever app was
// last pointed at, focused or tapped. A dot under the icon says whose they are. On a touch screen a tap shows an
// app's details and a tap on the app already shown opens it. Once there are more apps than fit across, the dock
// becomes a slow marquee that stops on hover and focus.
// Without this script every app's details show under the dock, one under another.
(function () {
  var dock = document.querySelector("[data-dock]"), row = document.querySelector("[data-dock-row]");
  var dets = document.querySelector("[data-dets]");
  if (!dock || !row || !dets || !row.children.length) return;
  document.documentElement.classList.add("js");
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches, narrow = matchMedia("(max-width: 40rem)").matches;

  var current = null;
  function show(key) {
    if (!key || key === current) return;
    current = key;
    dets.querySelectorAll("[data-k]").forEach(function (d) { d.classList.toggle("on", d.dataset.k === key); });
    row.querySelectorAll(".dj-item").forEach(function (li) { li.classList.toggle("is-on", li.dataset.k === key); });
  }
  function wire(li) {
    var a = li.querySelector("a");
    li.addEventListener("mouseenter", function () { show(li.dataset.k); });
    li.addEventListener("focusin", function () { show(li.dataset.k); });
    a.addEventListener("click", function (e) {
      // On touch, a tap on an app that is not the one shown only shows it; the next tap follows the link.
      if (matchMedia("(hover: none)").matches && li.dataset.k !== current) { e.preventDefault(); show(li.dataset.k); }
    });
  }
  Array.prototype.forEach.call(row.children, wire);
  show(row.children[0].dataset.k);

  // The marquee: only when the apps overflow the dock, never on narrow screens or under reduced motion.
  var viewport = row.parentElement;
  if (!reduce && !narrow && row.scrollWidth > viewport.clientWidth + 1) {
    Array.prototype.slice.call(row.children).forEach(function (li) {
      var c = li.cloneNode(true);
      c.setAttribute("aria-hidden", "true");
      c.querySelector("a").setAttribute("tabindex", "-1");
      row.appendChild(c); wire(c);
    });
    row.style.setProperty("--dj-ms", Math.round(row.scrollWidth / 60) + "s");
    row.classList.add("run");
  }
})();
