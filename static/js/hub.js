// Hub landing page: tile spotlight, scroll reveal and the small project demos.
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var observe = "IntersectionObserver" in window;

  document.querySelectorAll(".tile").forEach(function (t) {
    t.addEventListener("pointermove", function (e) {
      var r = t.getBoundingClientRect();
      t.style.setProperty("--mx", (e.clientX - r.left) + "px");
      t.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });

  // Every demo below loops; the static markup already shows its final state.
  if (reduce) return;

  // Projects fade up once as they scroll in.
  var reveals = document.querySelectorAll(".reveal");
  if (observe && reveals.length) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -10% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
    document.documentElement.classList.add("reveal-on");
  }

  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  // Returns a pause() that waits while el is off-screen.
  function watch(el) {
    var visible = true;
    if (observe) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }).observe(el);
    return async function () { while (!visible) await sleep(300); };
  }

  // XrefCodes tile: types a query, shows results, repeats.
  var q = document.getElementById("xq"), list = document.getElementById("xr");
  if (q && list) (async function () {
    var pause = watch(list.closest(".tile"));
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

  // Step demos (XrefCodes, tetherOps): each step runs, then turns green, then the output lights up.
  // A step marked data-retry fails first, shows its retry tag, then runs again.
  document.querySelectorAll(".flow").forEach(function (flow) {
    var out = flow.parentElement.querySelector(".sql");
    if (!out) return;
    (async function () {
      var pause = watch(flow), steps = flow.querySelectorAll("li");
      function step(n) { // steps before n are done, step n is running
        steps.forEach(function (s, i) { s.classList.toggle("done", i < n); s.classList.toggle("run", i === n); s.classList.remove("fail"); });
        out.classList.toggle("on", n >= steps.length);
      }
      await pause(); await sleep(1800);
      for (;;) {
        for (var n = 0; n <= steps.length; n++) {
          await pause(); step(n);
          if (n < steps.length && steps[n].hasAttribute("data-retry")) {
            await sleep(1100); steps[n].classList.remove("run"); steps[n].classList.add("fail");
            await sleep(1500); steps[n].classList.remove("fail"); steps[n].classList.add("run");
          }
          await sleep(n < steps.length ? 1100 : 4000);
        }
      }
    })();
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
