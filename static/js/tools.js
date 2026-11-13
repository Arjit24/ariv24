// Tools page: filter the list as you type, and rotate the featured tools in the rail.
// Runs in the browser only; nothing is sent anywhere.
(function () {
  document.documentElement.classList.add("js"); // the rail stacks its slides until this runs
  var input = document.getElementById("app-filter");
  if (!input) return;
  var rows = document.querySelectorAll("[data-app]"), empty = document.getElementById("app-empty");
  var count = document.querySelector(".board-title span"), total = rows.length;

  input.closest(".filter").hidden = false;
  input.addEventListener("input", function () {
    var q = input.value.trim().toLowerCase(), shown = 0;
    rows.forEach(function (r) {
      var hit = r.textContent.toLowerCase().indexOf(q) !== -1;
      r.hidden = !hit;
      if (hit) shown++;
    });
    empty.hidden = shown > 0;
    count.textContent = q ? shown + " of " + total + " tools" : total + " tools";
  });
})();

// Featured tools in the rail: rotates every few seconds, pauses on hover or focus and when the tab is hidden.
// Without motion it stays put; the dots still switch slides.
(function () {
  var box = document.querySelector("[data-carousel]");
  if (!box) return;
  var slides = box.querySelectorAll(".slide"), dots = box.querySelectorAll(".slide-dots button");
  var ms = 5000, cur = 0, timer = null, held = false;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function show(n) {
    cur = (n + slides.length) % slides.length;
    slides.forEach(function (s, i) { s.classList.toggle("on", i === cur); });
    dots.forEach(function (d) { d.removeAttribute("aria-current"); });
    void box.offsetWidth; // restarts the dot's fill animation
    dots[cur].setAttribute("aria-current", "true");
  }
  // The timer and the dot's fill run together: both stop while held, and restart from zero.
  function schedule() {
    clearTimeout(timer);
    var play = !reduce && !held && !document.hidden;
    box.toggleAttribute("data-playing", play);
    show(cur);
    if (play) timer = setTimeout(function () { cur++; schedule(); }, ms);
  }
  function hold(on) { held = on; schedule(); }

  box.style.setProperty("--slide-ms", ms + "ms");
  box.querySelector(".slide-dots").hidden = false;
  dots.forEach(function (d, i) { d.addEventListener("click", function () { cur = i; schedule(); }); });
  box.addEventListener("mouseenter", function () { hold(true); });
  box.addEventListener("mouseleave", function () { hold(false); });
  box.addEventListener("focusin", function () { hold(true); });
  box.addEventListener("focusout", function (e) { if (!box.contains(e.relatedTarget)) hold(false); });
  document.addEventListener("visibilitychange", schedule);
  schedule();
})();
