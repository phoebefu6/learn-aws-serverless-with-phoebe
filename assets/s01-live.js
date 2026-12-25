/* Memory and time limit. run() is pure, so node can test it. Prices: AWS Lambda, x86, US East. The booking function's work is constructed. */
(function (root) {
  var MEMORY = [128, 256, 512, 1024, 1769, 3008], LIMITS = [3, 10];
  var CPU = 300, WAIT = 120;      // ms of computing on one full processor, ms of waiting for other services
  var FULL = 1769;                // MB at which Lambda gives one full processor
  var GB_SECOND = 0.0000166667, PER_MILLION = 0.2;
  function run(mb, limit) {
    // This function does one thing at a time, so it cannot use more than one processor.
    var need = WAIT + CPU * FULL / Math.min(mb, FULL);
    var ms = Math.min(need, limit * 1000);
    return { need: need, ms: ms, stopped: need > limit * 1000, cost: mb / 1024 * ms / 1000 * GB_SECOND * 1e6 + PER_MILLION };
  }
  if (typeof module !== "undefined") module.exports = { run: run, MEMORY: MEMORY, LIMITS: LIMITS };
  if (typeof document === "undefined") return;
  var box = document.getElementById("memory-lab");
  if (!box) return;
  var mb = 128, limit = 3;
  var secs = function (ms) { return (ms / 1000).toFixed(2) + " s"; };
  var row = function (name, key, list, unit) {
    return '<div class="lp-row" role="group" aria-label="' + name + '"><b class="lp-name">' + name + "</b>" + list.map(function (v) {
      return '<button type="button" class="lp-btn" data-k="' + key + '" data-v="' + v + '">' + v.toLocaleString("en-US") + unit + "</button>";
    }).join("") + "</div>";
  };
  box.innerHTML = row("Memory", "mb", MEMORY, " MB") + row("Time limit", "limit", LIMITS, " s") +
    '<div class="lp-plot"></div><div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';
  function draw() {
    var r = run(mb, limit);
    box.querySelectorAll("button").forEach(function (b) {
      var on = Number(b.getAttribute("data-v")) === (b.getAttribute("data-k") === "mb" ? mb : limit);
      b.classList.toggle("on", on); b.setAttribute("aria-pressed", on);
    });
    var s = '<svg class="lp-chart" viewBox="0 0 860 266" role="img" aria-label="Seconds one booking takes at each memory setting"><g font-family="Inter, sans-serif" font-size="13">';
    MEMORY.forEach(function (m, i) {
      var x = run(m, limit), y = 8 + i * 36, w = x.ms / 4500 * 560, me = m === mb;
      s += '<text x="0" y="' + (y + 18) + '" style="fill:var(--ink);font-weight:' + (me ? 800 : 400) + '">' + m.toLocaleString("en-US") + ' MB</text><rect x="90" y="' + y + '" width="' + w + '" height="26" style="fill:var(' + (me ? "--indigo" : "--indigo-200, #C3CCEA") + ')"/><text x="' + (100 + w) + '" y="' + (y + 18) + '" style="fill:var(--ink)">' + (x.stopped ? "stopped at " + limit + " s, no answer" : secs(x.ms)) + "</text>";
    });
    box.querySelector(".lp-plot").innerHTML = s + '<text x="0" y="250" style="fill:var(--muted)">Time for one booking. Your choice is the dark bar.</text></g></svg>';
    box.querySelector(".lp-stats").innerHTML =
      '<div class="lp-stat"><b>' + (r.stopped ? "No answer" : secs(r.ms)) + '</b><span>what the patient gets</span></div>' +
      '<div class="lp-stat"><b>$' + r.cost.toFixed(2) + '</b><span>for one million bookings</span></div>' +
      '<div class="lp-stat"><b>' + Math.round(Math.min(mb / FULL, 9) * 100) + '%</b><span>of one full processor</span></div>';
    box.querySelector(".lp-say").textContent = r.stopped
      ? "These are Lambda's default settings. The function needs " + secs(r.need) + ", so it is stopped before it can answer. You still pay for the 3 seconds."
      : mb === 128 ? "Now it finishes, but the patient waits more than 4 seconds. A longer limit does not make the function faster."
      : mb > FULL ? "No faster than 1,769 MB, and it costs much more. This function cannot use a second processor."
      : mb === FULL ? "One full processor. This is as fast as this function can go, because the rest of the time is waiting."
      : "Faster than 128 MB, for almost the same cost. More memory costs more each second, but the function runs for fewer seconds.";
  }
  box.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b) return;
    if (b.getAttribute("data-k") === "mb") mb = Number(b.getAttribute("data-v")); else limit = Number(b.getAttribute("data-v"));
    draw();
  });
  draw();
})(typeof window !== "undefined" ? window : globalThis);
