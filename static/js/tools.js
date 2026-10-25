// Tools page: filter the list as you type. Runs in the browser only; nothing is sent anywhere.
(function () {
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
