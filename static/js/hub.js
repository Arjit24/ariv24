// Hub landing page: tile spotlight and the XrefCodes mini-search demo.
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.querySelectorAll(".tile").forEach(function (t) {
    t.addEventListener("pointermove", function (e) {
      var r = t.getBoundingClientRect();
      t.style.setProperty("--mx", (e.clientX - r.left) + "px");
      t.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });

  // XrefCodes tile: types a query, shows results, repeats. Pauses while off-screen.
  if (reduce) return;
  var q = document.getElementById("xq"), list = document.getElementById("xr");
  var tile = list && list.closest(".tile");
  if (!q || !list || !tile) return;

  var demos = [
    { q: "E11.9", rows: [["E11.9", "Type 2 diabetes mellitus without complications"], ["E11.65", "Type 2 diabetes mellitus with hyperglycemia"], ["E11.21", "Type 2 diabetes mellitus with diabetic nephropathy"]] },
    { q: "I10", rows: [["I10", "Essential (primary) hypertension"], ["I11.9", "Hypertensive heart disease without heart failure"], ["I12.9", "Hypertensive chronic kidney disease, stage 1-4 or unspecified"]] },
    { q: "J45.909", rows: [["J45.909", "Unspecified asthma, uncomplicated"], ["J45.901", "Unspecified asthma with (acute) exacerbation"], ["J45.902", "Unspecified asthma with status asthmaticus"]] }
  ];
  var visible = true, idx = 1; // the static markup already shows demo 0
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  async function pause() { while (!visible) await sleep(300); }
  function fill(d) {
    list.textContent = "";
    d.rows.forEach(function (row) {
      var li = document.createElement("li"), c = document.createElement("code"), s = document.createElement("span");
      c.textContent = row[0]; s.textContent = row[1]; li.appendChild(c); li.appendChild(s); list.appendChild(li);
    });
  }
  async function loop() {
    await sleep(3200);
    for (;;) {
      for (var n = q.textContent.length; n >= 0; n--) { await pause(); q.textContent = q.textContent.slice(0, n); await sleep(45); }
      list.classList.remove("show"); await sleep(350);
      var d = demos[idx % demos.length]; idx++;
      for (var k = 1; k <= d.q.length; k++) { await pause(); q.textContent = d.q.slice(0, k); await sleep(120); }
      fill(d); void list.offsetWidth; list.classList.add("show");
      await sleep(3200);
    }
  }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }).observe(tile);
  }
  loop();
})();
