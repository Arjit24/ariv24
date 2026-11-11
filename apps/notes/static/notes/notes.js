// Flow highlight for <figure class="diagram animate">: a glow runs down the arrows, one step at a
// time, and each box glows as it arrives. The loop is exactly as long as the diagram's steps, so it
// runs continuously. It only plays while the diagram is on screen.
(function () {
  var STEP_MS = 800; // time per step: an arrow's glow takes this long to travel
  var figures = document.querySelectorAll(".diagram.animate");
  if (!figures.length || !("IntersectionObserver" in window) || !Element.prototype.animate) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  function stepOf(group) {
    return parseInt(group.style.getPropertyValue("--step"), 10) || 0;
  }

  function build(figure) {
    var groups = figure.querySelectorAll(".step");
    var steps = 0;
    groups.forEach(function (g) { steps = Math.max(steps, stepOf(g) + 1); });
    var accent = getComputedStyle(figure).getPropertyValue("--accent").trim() || "#0072f5";
    var glow = "drop-shadow(0 0 7px " + accent + ")";
    var cycle = steps * STEP_MS;
    var share = STEP_MS / cycle;
    var animations = [];

    groups.forEach(function (group) {
      var timing = { duration: cycle, delay: stepOf(group) * STEP_MS, iterations: Infinity };

      group.querySelectorAll(".edge").forEach(function (edge) {
        var flow = edge.cloneNode(false);
        flow.setAttribute("class", "flow");
        flow.setAttribute("pathLength", "1");
        flow.setAttribute("aria-hidden", "true");
        flow.removeAttribute("marker-end");
        edge.after(flow);
        animations.push(flow.animate([
          { strokeDashoffset: 0.22, opacity: 0, offset: 0 },
          { opacity: 1, offset: share * 0.15 },
          { opacity: 1, offset: share * 0.85 },
          { strokeDashoffset: -1, opacity: 0, offset: share },
          { strokeDashoffset: -1, opacity: 0, offset: 1 },
        ], timing));
      });

      group.querySelectorAll(".box").forEach(function (box) {
        animations.push(box.animate([
          { strokeWidth: 1.2, filter: "none", offset: 0 },
          { strokeWidth: 2, filter: glow, offset: Math.min(share * 0.35, 0.5) },
          { strokeWidth: 1.2, filter: "none", offset: Math.min(share * 1.4, 0.9) },
          { strokeWidth: 1.2, filter: "none", offset: 1 },
        ], timing));
      });
    });
    return animations;
  }

  var running = new Map();
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      var animations = running.get(entry.target);
      if (entry.isIntersecting && !animations) {
        running.set(entry.target, build(entry.target));
      } else if (animations) {
        animations.forEach(function (a) { entry.isIntersecting ? a.play() : a.pause(); });
      }
    });
  }, { threshold: 0.2 });

  figures.forEach(function (figure) { observer.observe(figure); });
})();
