/* Page exercises for sessions 2 to 6. The functions in `calc` are pure, so node can test them.
   Arrivals, speeds, failure rates and delays are constructed. */
(function (root) {
  var calc = {
    // Session 2: patient B taps `gap` ms after patient A. Reading takes 60 ms, and saving happens 120 ms after the read.
    race: function (safe, gap) {
      var both = !safe && gap < 120;
      return {
        a: { tap: 0, look: safe ? null : 60, save: safe ? 60 : 180, told: true },
        b: { tap: gap, look: safe ? null : gap + 60, save: safe ? gap + 60 : both ? gap + 180 : null, told: both },
        both: both, owner: both ? "B" : "A"
      };
    },
    // Session 3: texts asked for each minute on Monday. A worker sends 10 a minute. The text company accepts 80 a minute.
    arrivals: [20, 60, 100, 100, 80, 40, 30, 20, 20, 20, 10, 10, 10, 10, 10, 10, 10, 10, 15, 15],
    spike: function (workers, tries, check) {
      var rate = workers * 10, over = rate > 80, fail = over ? 0.4 : 0.1, each = 0, waiting = 0, longest = 0, line = [], total = 0;
      for (var i = 0; i < tries; i++) each += Math.pow(fail, i);
      calc.arrivals.forEach(function (n) {
        total += n;
        waiting = Math.max(0, waiting + n * each - rate);
        longest = Math.max(longest, waiting / rate);
        line.push(waiting);
      });
      return { rate: rate, over: over, total: total, wait: Math.ceil(longest), lost: Math.round(total * Math.pow(fail, tries)), twice: check ? 0 : Math.round(total * 0.04), line: line };
    },
    // Session 4: which check stops which request
    checks: [["sig", "Signature"], ["exp", "Expiry time"], ["app", "Made for this app"], ["own", "Owner of the booking"]],
    visits: [
      ["Someone changes the patient ID inside their own token", "sig", "The claims changed, so the signature no longer fits"],
      ["Someone finds last week's token on a shared computer", "exp", "It was valid once, but not now"],
      ["A token from the staff rota app is sent to the booking app", "app", "It is real, but it was made for another app"],
      ["A patient who is signed in changes B-101 to B-102 in the address", "own", "We know who they are. The booking is not theirs"]
    ],
    // Session 5: what each habit in the logs lets you answer
    find: function (on) {
      return [
        ["What happened to this patient's booking?", on.id ? ["good", "Search for one request ID and read four lines"] : ["bad", "Guess from the time, among everybody else's lines"]],
        ["How many bookings failed this morning?", on.json && on.id ? ["good", "Count the request IDs that have an error"] : on.json ? ["part", "You can count error lines, but one booking may have several"] : ["bad", "Read the lines by eye"]],
        ["Did the new version cause it?", on.json && on.id && on.ver ? ["good", "Compare the failures of both versions, in every log"] : on.ver ? ["part", "Only for errors in the function that changed, not in the next one"] : ["bad", "You can see that errors rose, but not why"]]
      ];
    },
    // Session 6: what is left when step `fail` goes wrong (4 = nothing fails)
    steps: ["Room", "Scanner", "Deposit", "Text"],
    undo: function (fail, mode) {
      if (fail > 3) return { left: calc.steps.slice(0, 4), done: true, person: false };
      var made = calc.steps.slice(0, fail), left = mode === 0 ? made : mode === 1 ? [] : made.filter(function (s) { return s === "Deposit"; });
      return { left: left, done: false, person: mode === 2 && left.length > 0 };
    }
  };
  if (typeof module !== "undefined") module.exports = calc;
  if (typeof document === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var money = function (n) { return "$" + Math.round(n).toLocaleString("en-US"); };
  var stat = function (b, s) { return '<div class="lp-stat"><b>' + b + "</b><span>" + s + "</span></div>"; };
  var row = function (name, key, opts) {
    return '<div class="lp-row" role="group" aria-label="' + name + '"><b class="lp-name">' + name + "</b>" + opts.map(function (o) {
      return '<button type="button" class="lp-btn" data-k="' + key + '" data-v="' + o[0] + '">' + o[1] + "</button>";
    }).join("") + "</div>";
  };
  // One-of-many buttons: keeps `state` in step with the buttons and redraws
  var choose = function (box, state, draw) {
    var paint = function () {
      box.querySelectorAll("button[data-k]").forEach(function (b) {
        var on = String(state[b.getAttribute("data-k")]) === b.getAttribute("data-v");
        b.classList.toggle("on", on); b.setAttribute("aria-pressed", on);
      });
      draw();
    };
    box.addEventListener("click", function (e) {
      var k = e.target.getAttribute("data-k");
      if (!k) return;
      state[k] = Number(e.target.getAttribute("data-v")); paint();
    });
    paint();
  };
  // On/off buttons
  var toggles = function (box, state, draw) {
    var paint = function () {
      box.querySelectorAll("button[data-t]").forEach(function (b) {
        var on = !!state[b.getAttribute("data-t")];
        b.classList.toggle("on", on); b.setAttribute("aria-pressed", on);
      });
      draw();
    };
    box.addEventListener("click", function (e) {
      var k = e.target.getAttribute("data-t");
      if (!k) return;
      state[k] = !state[k]; paint();
    });
    paint();
  };
  var tog = function (list) { return '<div class="lp-row">' + list.map(function (o) { return '<button type="button" class="lp-btn" data-t="' + o[0] + '">' + o[1] + "</button>"; }).join("") + "</div>"; };
  var verdict = { good: "Covered", part: "Partly", bad: "Not covered" };
  var line = function (kind, head, title, note, tag) {
    return '<div class="lab-line ' + kind + '"><span class="lab-tag">' + (tag || verdict[kind]) + "</span><div><b>" + head + "</b><p>" + title + (note ? ". " + note : "") + "</p></div></div>";
  };
  var lab = function (id, setup) { var el = $(id); if (el) setup(el); };

  var frame = '<div class="lp-plot"></div><div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';

  lab("race-lab", function (box) {
    box.innerHTML = row("How it saves", "safe", [[0, "Look, then save"], [1, "Save only if free"]]) + row("B taps after", "gap", [[0, "0 ms"], [50, "50 ms"], [100, "100 ms"], [200, "200 ms"]]) + frame;
    var st = { safe: 0, gap: 50 };
    choose(box, st, function () {
      var r = calc.race(!!st.safe, st.gap), x = function (ms) { return 110 + ms * 1.5; };
      var s = '<svg class="lp-chart" viewBox="0 0 860 170" role="img" aria-label="Time line of two patients asking for the same slot"><g font-family="Inter, sans-serif" font-size="13">';
      [["Patient A", r.a], ["Patient B", r.b]].forEach(function (p, i) {
        var y = 40 + i * 62, q = p[1], end = q.save === null ? q.look : q.save;
        s += '<text x="0" y="' + (y + 5) + '" style="fill:var(--ink);font-weight:700">' + p[0] + '</text><path d="M' + x(q.tap) + " " + y + " L" + x(end) + " " + y + '" style="stroke:var(--indigo);stroke-width:3"/>';
        [["tap", q.tap], [q.look === null ? null : "looks", q.look], [q.save === null ? null : st.safe ? "saves if free" : "saves", q.save]].forEach(function (m) {
          if (!m[0]) return;
          s += '<circle cx="' + x(m[1]) + '" cy="' + y + '" r="6" style="fill:var(--indigo)"/><text x="' + x(m[1]) + '" y="' + (y - 14) + '" text-anchor="middle" style="fill:var(--ink)">' + m[0] + "</text>";
        });
        s += '<text x="' + (x(end) + 16) + '" y="' + (y + 5) + '" style="fill:var(--ink);font-weight:700">told: ' + (q.told ? "booked" : "not free") + "</text>";
      });
      box.querySelector(".lp-plot").innerHTML = s + '<text x="0" y="160" style="fill:var(--muted)">Time runs left to right. The whole picture is less than half a second.</text></g></svg>';
      box.querySelector(".lp-stats").innerHTML = stat(r.both ? 2 : 1, r.both ? "patients told they have the slot" : "patient told they have the slot") + stat("Patient " + r.owner, "is in the table");
      box.querySelector(".lp-say").textContent = r.both ? "Both looked before either saved, so both saw a free slot. B's row replaced A's, and nobody saw an error."
        : st.safe ? "The table checks and saves in one step, so only one can win. The gap no longer matters."
        : "This time it works, because A had saved before B looked. That is luck, and on a busy Monday it runs out.";
    });
  });

  lab("spike-lab", function (box) {
    box.innerHTML = row("Workers", "w", [[4, "4"], [6, "6"], [8, "8"], [12, "12"]]) + row("Tries", "t", [[1, "1"], [3, "3"], [5, "5"]]) + row("Sent before?", "c", [[0, "Do not check"], [1, "Check first"]]) + frame;
    var st = { w: 4, t: 1, c: 0 };
    choose(box, st, function () {
      var r = calc.spike(st.w, st.t, !!st.c), s = '<svg class="lp-chart" viewBox="0 0 860 190" role="img" aria-label="Texts waiting in the queue in each minute"><g font-family="Inter, sans-serif" font-size="13">';
      r.line.forEach(function (n, i) {
        var h = n / 260 * 130;
        s += '<rect x="' + (6 + i * 42) + '" y="' + (146 - h) + '" width="34" height="' + Math.max(h, 1) + '" style="fill:var(--indigo)"/>' + (n >= 1 ? '<text x="' + (23 + i * 42) + '" y="' + (140 - h) + '" text-anchor="middle" style="fill:var(--ink)">' + Math.round(n) + "</text>" : "");
      });
      box.querySelector(".lp-plot").innerHTML = s + '<text x="6" y="178" style="fill:var(--muted)">Texts waiting in the queue, minute by minute from 8:00 to 8:20.</text></g></svg>';
      box.querySelector(".lp-stats").innerHTML = stat(r.wait + " min", "longest wait for a text") + stat(r.lost, "texts never sent, of " + r.total) + stat(r.twice, "patients who get two texts");
      box.querySelector(".lp-say").textContent = r.over ? "Too many workers. Together they send faster than the text company accepts, so 4 in 10 calls fail instead of 1 in 10."
        : st.t === 1 ? "One try is not enough. About 1 call in 10 fails, and those patients hear nothing."
        : !st.c ? "Nearly every text goes out now, but some go out twice. The queue can deliver a message more than once."
        : r.wait > 2 ? "Nobody gets two texts, and almost nobody is missed. The wait is only a few minutes, and for a text that is fine."
        : "Fast, complete and never twice. Compare it with fewer workers: is a shorter wait worth more to a patient here?";
    });
  });

  lab("door-lab", function (box) {
    box.innerHTML = tog(calc.checks) + frame;
    var st = { sig: true, exp: true, app: false, own: false };
    toggles(box, st, function () {
      var through = 0;
      box.querySelector(".lp-plot").innerHTML = calc.visits.map(function (v) {
        var ok = st[v[1]];
        if (!ok) through++;
        return line(ok ? "good" : "bad", v[0], ok ? v[2] : "Nothing you switched on looks at this", "", ok ? "Stopped" : "Gets in");
      }).join("");
      box.querySelector(".lp-stats").innerHTML = "";
      box.querySelector(".lp-say").textContent = through === 0 ? "All four are stopped. API Gateway can do the first three for you. Only your code knows who owns a booking."
        : !st.own && st.sig && st.exp && st.app ? "The token is perfect, and a patient can still read someone else's booking. This is the check that teams forget."
        : through === 1 ? "One request still gets in." : through + " requests still get in.";
    });
  });

  lab("find-lab", function (box) {
    box.innerHTML = tog([["json", "JSON lines"], ["id", "Request ID passed on"], ["ver", "Version in every line"]]) + frame;
    var st = { json: true, id: false, ver: false };
    toggles(box, st, function () {
      var n = 0;
      box.querySelector(".lp-plot").innerHTML = calc.find(st).map(function (q) { if (q[1][0] === "good") n++; return line(q[1][0], q[0], q[1][1], "", { good: "Easy", part: "Partly", bad: "Hard" }[q[1][0]]); }).join("");
      box.querySelector(".lp-stats").innerHTML = "";
      box.querySelector(".lp-say").textContent = n === 3 ? "Three small habits, and each question takes a minute. Add them before the first release, not after the first bad morning."
        : st.id ? "The request ID helps most. Every function must also pass it on in the messages it sends." : "Without a shared request ID, the three logs are three separate stories.";
    });
  });

  lab("undo-lab", function (box) {
    box.innerHTML = row("What fails", "f", [[4, "Nothing"], [1, "Scanner"], [2, "Deposit"], [3, "Text"]]) + row("Then we", "m", [[0, "Just stop"], [1, "Undo"], [2, "Undo, refund fails"]]) + '<div class="lp-plot"></div><div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';
    var st = { f: 3, m: 0 };
    choose(box, st, function () {
      var r = calc.undo(st.f, st.m), s = '<svg class="lp-chart" viewBox="0 0 860 92" role="img" aria-label="Four steps, showing which ones are still active"><g font-family="Inter, sans-serif" font-size="13">';
      calc.steps.forEach(function (n, i) {
        var x = 4 + i * 214, on = r.left.indexOf(n) >= 0, what = i === st.f ? "failed" : i > st.f ? "never started" : on ? (r.done ? "done" : "still active") : "undone";
        s += '<rect x="' + x + '" y="6" width="190" height="74" rx="12" style="fill:' + (on ? "var(--indigo-50)" : "#fff") + ";stroke:var(--indigo);stroke-width:2" + (on ? "" : ";stroke-dasharray:7 6") + '"/><text x="' + (x + 14) + '" y="36" style="fill:var(--ink);font-weight:700">' + n + '</text><text x="' + (x + 14) + '" y="60" style="fill:var(--ink)">' + what + "</text>";
      });
      box.querySelector(".lp-plot").innerHTML = s + "</g></svg>";
      box.querySelector(".lp-stats").innerHTML = "";
      box.querySelector(".lp-say").textContent = r.done ? "Everything worked. Nothing needs to be undone."
        : r.person ? "The undo can fail too. The $40 is still taken, so a person must be told now, not in two weeks."
        : r.left.length ? "No booking, but we still hold: " + r.left.join(", ").toLowerCase() + ". Nobody will notice until somebody complains."
        : "No booking, and nothing left behind. The patient can try again.";
    });
  });
})(typeof window !== "undefined" ? window : globalThis);
