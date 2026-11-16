// Home: pointing at, focusing or tapping an app shows its details just under the dock; they fade away after (a second tap opens
// it). Once there are more apps than fit across, the dock becomes a slow marquee that stops on hover and focus.
// Without this script every app's details show under the dock, one under another.
(function () {
  var dock = document.querySelector("[data-dock]"), row = document.querySelector("[data-dock-row]");
  var dets = document.querySelector(".dj-dets");
  if (!dock || !row || !dets) return;
  document.documentElement.classList.add("js");
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches, narrow = matchMedia("(max-width: 40rem)").matches;


  var wrap = document.querySelector("[data-dock-wrap]"), hideTimer = null;
  function show(key) {
    clearTimeout(hideTimer);
    dets.querySelectorAll("[data-k]").forEach(function (d) { d.classList.toggle("on", d.dataset.k === key); });
    dets.classList.toggle("open", !!key);
  }
  // After the pointer or focus leaves, the details stay two seconds, then dissolve (the slow fade is in page.css).
  function hideSoon() { clearTimeout(hideTimer); hideTimer = setTimeout(function () { show(null); }, 2000); }
  function wire(li) {
    var a = li.querySelector("a");
    li.addEventListener("mouseenter", function () { show(li.dataset.k); });
    li.addEventListener("mouseleave", hideSoon);
    li.addEventListener("focusin", function () { show(li.dataset.k); });
    a.addEventListener("click", function (e) {
      // On touch, the first tap shows the details; the second opens the app.
      if (matchMedia("(hover: none)").matches && !li.classList.contains("tapped")) {
        e.preventDefault();
        row.querySelectorAll(".tapped").forEach(function (t) { t.classList.remove("tapped"); });
        li.classList.add("tapped"); show(li.dataset.k);
      }
    });
  }
  Array.prototype.forEach.call(row.children, wire);
  // The details go when the pointer or focus leaves the dock and its details, on Escape, or on a tap elsewhere.
  // Leaving an icon or the details card starts the two seconds; coming back onto the card keeps it.
  dets.addEventListener("mouseenter", function () { if (dets.classList.contains("open")) clearTimeout(hideTimer); });
  dets.addEventListener("mouseleave", function () { if (dets.classList.contains("open")) hideSoon(); });
  wrap.addEventListener("focusout", function (e) { if (!wrap.contains(e.relatedTarget)) hideSoon(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") show(null); });
  document.addEventListener("click", function (e) {
    if (!wrap.contains(e.target)) { show(null); row.querySelectorAll(".tapped").forEach(function (t) { t.classList.remove("tapped"); }); }
  });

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
