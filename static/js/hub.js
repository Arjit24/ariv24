// Hub pages: the small demos of each tool on the home and projects pages.
(function () {
  document.documentElement.classList.add("js"); // demo styles that hide rows mid-loop apply only with scripting on
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var observe = "IntersectionObserver" in window;

  // The tetherOps replay shows the finished night; without motion, keep its log scrolled to the end.
  document.querySelectorAll("[data-log]").forEach(function (log) { log.scrollTop = log.scrollHeight; });

  // Every demo below loops; the static markup already shows its final state.
  if (reduce) return;

  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  // One "Pause demos" button per demo panel; any of them pauses or resumes every demo on the page.
  var held = false, toggles = [];
  function setHeld(on) {
    held = on;
    document.documentElement.classList.toggle("demos-paused", on);
    toggles.forEach(function (b) { b.setAttribute("aria-pressed", String(on)); b.textContent = on ? "Play demos" : "Pause demos"; });
  }
  document.querySelectorAll(".tool-demo, .project-visual").forEach(function (box) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "demo-pause";
    b.addEventListener("click", function () { setHeld(!held); });
    box.appendChild(b); toggles.push(b);
  });
  setHeld(false);

  // Returns a pause() that waits while el is off-screen or the demos are paused.
  function watch(el) {
    var visible = true;
    if (observe) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }).observe(el);
    return async function () { while (!visible || held) await sleep(300); };
  }

  // XrefCodes tile: types a query, shows results, repeats.
  var q = document.getElementById("xq"), list = document.getElementById("xr");
  if (q && list) (async function () {
    var pause = watch(list.closest(".mock"));
    var demos = [
      { q: "E11.9", rows: [["E11.9", "Type 2 diabetes mellitus without complications"], ["E11.65", "Type 2 diabetes mellitus with hyperglycemia"], ["E11.21", "Type 2 diabetes mellitus with diabetic nephropathy"]] },
      { q: "I10", rows: [["I10", "Essential (primary) hypertension"], ["I11.9", "Hypertensive heart disease without heart failure"], ["I12.9", "Hypertensive chronic kidney disease, stage 1-4 or unspecified"]] },
      { q: "J45.909", rows: [["J45.909", "Unspecified asthma, uncomplicated"], ["J45.901", "Unspecified asthma with (acute) exacerbation"], ["J45.902", "Unspecified asthma with status asthmaticus"]] }
    ];
    var idx = 1; // the static markup already shows demo 0
    function fill(d) {
      list.textContent = "";
      d.rows.forEach(function (row) {
        var li = document.createElement("li"), c = document.createElement("code"), s = document.createElement("span");
        c.textContent = row[0]; s.textContent = row[1]; li.appendChild(c); li.appendChild(s); list.appendChild(li);
      });
    }
    await sleep(3200);
    for (;;) {
      for (var n = q.textContent.length; n >= 0; n--) { await pause(); q.textContent = q.textContent.slice(0, n); await sleep(45); }
      list.classList.remove("show"); await sleep(350);
      var d = demos[idx % demos.length]; idx++;
      for (var k = 1; k <= d.q.length; k++) { await pause(); q.textContent = d.q.slice(0, k); await sleep(120); }
      fill(d); void list.offsetWidth; list.classList.add("show");
      await sleep(3200);
    }
  })();

  // XrefCodes steps: each step runs, then turns green, then the SQL lights up.
  document.querySelectorAll(".flow").forEach(function (flow) {
    var out = flow.parentElement.querySelector(".sql");
    if (!out) return;
    (async function () {
      var pause = watch(flow), steps = flow.querySelectorAll("li");
      function step(n) { // steps before n are done, step n is running
        steps.forEach(function (s, i) { s.classList.toggle("done", i < n); s.classList.toggle("run", i === n); });
        out.classList.toggle("on", n >= steps.length);
      }
      await pause(); await sleep(1800);
      for (;;) {
        for (var n = 0; n <= steps.length; n++) {
          await pause(); step(n);
          await sleep(n < steps.length ? 1100 : 4000);
        }
      }
    })();
  });

  // tetherOps replay: plays the log line by line, setting each node's state as it goes, then loops.
  // The replay button restarts it; gen stops the run it replaces.
  document.querySelectorAll("[data-replay]").forEach(function (root) {
    var log = root.querySelector("[data-log]"), clock = root.querySelector("[data-clock]"), btn = root.querySelector("[data-replay-btn]");
    var lines = Array.prototype.slice.call(log.children), nodes = root.querySelectorAll("[data-node]");
    var pause = watch(root), gen = 0;
    function show(li) {
      li.classList.add("new"); log.appendChild(li); log.scrollTop = log.scrollHeight;
      if (clock) clock.textContent = li.querySelector(".t").textContent;
      (li.dataset.set || "").split(" ").filter(Boolean).forEach(function (pair) {
        var kv = pair.split(":");
        root.querySelector('[data-node="' + kv[0] + '"]').dataset.state = kv[1];
      });
    }
    async function play() {
      var my = ++gen;
      for (;;) {
        log.textContent = ""; if (clock) clock.textContent = "02:00:00";
        nodes.forEach(function (n) { n.dataset.state = ""; });
        await sleep(500);
        for (var i = 0; i < lines.length; i++) {
          await pause(); if (my !== gen) return;
          show(lines[i]);
          await sleep(lines[i].hasAttribute("data-hold") ? 1700 : 950);
        }
        await sleep(5000); if (my !== gen) return;
      }
    }
    if (btn) btn.addEventListener("click", play);
    (async function () { await pause(); await sleep(800); if (!gen) play(); })();
  });

  // Hybrid sync: the "synced Ns ago" counter climbs each second and resets when the packet lands.
  document.querySelectorAll("[data-sync]").forEach(function (root) {
    var ago = root.querySelector("[data-sync-ago]"), packet = root.querySelector("[data-sync-packet]"), n = 0;
    packet.addEventListener("animationiteration", function () { n = 0; ago.textContent = "0"; });
    setInterval(function () { if (held) return; n++; ago.textContent = String(n); }, 1000);
  });

  // Retail project: documents post to the ledger one by one and move the stock count.
  var ledger = document.getElementById("rledger"), qty = document.getElementById("rqty");
  if (ledger && qty) (async function () {
    var pause = watch(ledger), rows = ledger.querySelectorAll("li"), max = 40;
    var start = Number(qty.textContent);
    rows.forEach(function (r) { start -= Number(r.dataset.qty); });
    function post(n, units) {
      rows.forEach(function (r, i) { r.classList.toggle("show", i < n); });
      qty.textContent = units; ledger.style.setProperty("--v", units / max);
    }
    await pause(); await sleep(1800);
    for (;;) {
      var units = start; post(0, units); await sleep(1200);
      for (var i = 0; i < rows.length; i++) { await pause(); units += Number(rows[i].dataset.qty); post(i + 1, units); await sleep(1400); }
      await sleep(3000);
    }
  })();
})();
