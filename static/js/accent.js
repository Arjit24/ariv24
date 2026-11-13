// Highlight colour picker in the hub header, hidden until asked for: one of Geist's eight colours, kept per visitor in localStorage.
// The saved choice is applied by an inline script in <head> (templates/base.html) so the page never flashes.
(function () {
  var root = document.documentElement;
  var picker = document.querySelector("[data-accent-picker]");
  if (!picker) return;
  var toggle = picker.querySelector("[data-accent-toggle]");
  var menu = picker.querySelector(".accent-menu");
  var choices = menu.querySelectorAll("[data-accent-value]");

  function current() { return root.getAttribute("data-accent") || "blue"; }
  function sync() {
    choices.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.accentValue === current())); });
  }
  function open(on) {
    menu.hidden = !on;
    toggle.setAttribute("aria-expanded", String(on));
    if (on) (menu.querySelector('[aria-pressed="true"]') || choices[0]).focus();
  }

  toggle.addEventListener("click", function () { open(menu.hidden); });
  choices.forEach(function (b) {
    b.addEventListener("click", function () {
      root.setAttribute("data-accent", b.dataset.accentValue);
      try { localStorage.setItem("accent", b.dataset.accentValue); } catch (e) {}
      sync();
    });
  });
  document.addEventListener("click", function (e) { if (!picker.contains(e.target)) open(false); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !menu.hidden) { open(false); toggle.focus(); }
  });

  // The picker stays hidden. Option+Shift+C (Alt+Shift+C) shows or hides it, or open any page with ?colours.
  function reveal(on) { picker.hidden = !on; if (!on) open(false); }
  document.addEventListener("keydown", function (e) {
    if (e.altKey && e.shiftKey && e.code === "KeyC" && !(e.target.closest && e.target.closest("input, textarea, select, [contenteditable]"))) {
      e.preventDefault(); reveal(picker.hidden); if (!picker.hidden) open(true);
    }
  });
  if (/[?&]colou?rs\b/.test(location.search)) reveal(true);
  sync();
})();
