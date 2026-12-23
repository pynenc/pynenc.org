/* pynenc.org: tabs, the growing root, and the four small demos of the landing pages.
   Everything here is an extra: with scripts off, the pages still show all their content. */
(function () {
  "use strict";
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  function make(tag, props, parent) {
    var el = document.createElement(tag);
    Object.keys(props || {}).forEach(function (k) { el[k] = props[k]; });
    if (parent) parent.appendChild(el);
    return el;
  }
  function whenSeen(el, fn) {
    new IntersectionObserver(function (es) { fn(es[es.length - 1].isIntersecting); }, { threshold: 0.35 }).observe(el);
  }

  /* ── tabs ── */
  $(".tabs").forEach(function (box, b) {
    var panels = $(".tab", box), list = make("div", { className: "tablist" });
    list.setAttribute("role", "tablist");
    var buttons = panels.map(function (p, i) {
      var t = make("button", { type: "button", textContent: p.dataset.tab, id: "tab-" + b + "-" + i }, list);
      t.setAttribute("role", "tab"); p.setAttribute("role", "tabpanel"); p.setAttribute("aria-labelledby", t.id);
      t.onclick = function () { show(i); };
      t.onkeydown = function (e) {
        var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
        if (d) { var n = (i + d + panels.length) % panels.length; show(n); buttons[n].focus(); }
      };
      return t;
    });
    function show(n) {
      panels.forEach(function (p, i) { p.hidden = i !== n; buttons[i].setAttribute("aria-selected", i === n); buttons[i].tabIndex = i === n ? 0 : -1; });
    }
    box.insertBefore(list, box.firstChild); show(0);
  });

  /* ── the root that grows as you read ── */
  $(".rail").forEach(function (rail) {
    var links = $("a", rail), targets = links.map(function (a) { return document.getElementById(a.hash.slice(1)); }), queued = false;
    function draw() {
      queued = false;
      var mid = window.innerHeight * 0.4, now = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top <= mid) now = i; });
      links.forEach(function (a, i) { if (i === now) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      var li = links[now].parentNode, y = li.offsetTop + li.offsetHeight / 2;
      rail.style.setProperty("--at", y + "px");
      rail.style.setProperty("--grown", (y / rail.offsetHeight * 100) + "%");
      var r = rail.getBoundingClientRect(), under = document.elementsFromPoint(r.left + 4, r.top + r.height / 2).some(function (e) { return e.classList && e.classList.contains("soil"); });
      rail.classList.toggle("on-soil", under);
    }
    window.addEventListener("scroll", function () { if (!queued) { queued = true; requestAnimationFrame(draw); } }, { passive: true });
    window.addEventListener("resize", draw); draw();
  });

  /* ── Rustvello: kill a worker ── an illustration, with the timings of the crash demo ── */
  $("[data-demo=kill]").forEach(function (box) {
    var W = 11, SILENT = 3, now = 0, last = 0, on = false, touched = false, seq = 0, queue = [], bars = [], n = { a: 0, d: 0 }, nextIn = 0.2;
    var NS = "http://www.w3.org/2000/svg";
    var lanes = $(".lane", box).map(function (el, i) {
      var l = { el: el, name: "worker-" + (i + 1), svg: el.querySelector("svg"), btn: el.querySelector("button"), alive: true, bar: null, diedAt: 0 };
      l.btn.onclick = function () { touched = true; if (l.alive) kill(l); else revive(l); };
      return l;
    });
    var say = box.querySelector(".say-now"), out = { a: box.querySelector("[data-n=a]"), d: box.querySelector("[data-n=d]"), l: box.querySelector("[data-n=l]") };
    function tell(t) { say.textContent = t; }
    function kill(l) {
      l.alive = false; l.diedAt = now; l.el.classList.add("dead"); l.btn.textContent = "Start again";
      if (l.bar) { l.bar.end = now; l.bar.state = "lost"; tell(l.name + " died in the middle of order-" + l.bar.id + ". Nobody has noticed yet."); }
      else tell(l.name + " died between two orders.");
    }
    function revive(l) {
      if (l.bar) giveBack(l);
      l.alive = true; l.el.classList.remove("dead"); l.btn.textContent = "Kill it"; tell(l.name + " is back and takes the next order.");
    }
    function giveBack(l) {
      queue.unshift({ id: l.bar.id, again: true });
      tell(l.name + " has been silent for " + SILENT + " seconds. order-" + l.bar.id + " goes back to the queue."); l.bar = null;
    }
    function step(dt) {
      now += dt; nextIn -= dt;
      if (nextIn <= 0 && queue.length < 9) { queue.push({ id: ++seq }); n.a++; nextIn = 0.55 + Math.random() * 0.35; }
      lanes.forEach(function (l) {
        if (!l.alive) { if (l.bar && now - l.diedAt > SILENT) giveBack(l); return; }
        if (l.bar && now >= l.bar.until) {
          l.bar.state = "ok"; l.bar.end = l.bar.until; n.d++;
          if (l.bar.again) tell("order-" + l.bar.id + " is done. " + l.name + " ran it again from the start.");
          l.bar = null;
        }
        if (!l.bar && queue.length) {
          var q = queue.shift(); l.bar = { id: q.id, again: q.again, start: now + 0.06, until: now + 1.1 + Math.random() * 1.3, lane: l, state: "run" }; bars.push(l.bar);
          if (q.again) tell(l.name + " picks up order-" + q.id + " and runs it again.");
        }
      });
      bars = bars.filter(function (b) { return !b.end || b.end > now - W; });
    }
    function paint() {
      lanes.forEach(function (l) {
        while (l.svg.lastChild) l.svg.removeChild(l.svg.lastChild);
        var w = l.svg.clientWidth || 300, x = function (t) { return (t - (now - W + 0.4)) / W * w; };
        bars.filter(function (b) { return b.lane === l; }).forEach(function (b) {
          var a = x(b.start), z = x(b.end || now), r = document.createElementNS(NS, "rect"), c = { run: "#2f7fd1", ok: b.again ? "#e0764f" : "#3a9150", lost: "#5a2318" }[b.state];
          r.setAttribute("x", a); r.setAttribute("y", 9); r.setAttribute("width", Math.max(2, z - a)); r.setAttribute("height", 28); r.setAttribute("rx", 4); r.setAttribute("fill", b.again && b.state === "run" ? "#e0764f" : c);
          if (b.state === "lost") { r.setAttribute("stroke", "#ff7b5a"); r.setAttribute("stroke-dasharray", "4 3"); }
          l.svg.appendChild(r);
          if (z - a > 26) { var t = document.createElementNS(NS, "text"); t.setAttribute("x", a + 6); t.setAttribute("y", 28); t.setAttribute("fill", "#fff"); t.setAttribute("font-size", 12); t.setAttribute("font-family", "ui-monospace,Menlo,monospace"); t.textContent = b.id; l.svg.appendChild(t); }
        });
      });
      out.a.textContent = n.a; out.d.textContent = n.d; out.l.textContent = 0;
    }
    function frame(ts) {
      if (!on) return;
      var dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; step(dt); paint();
      if (!touched && now > 13.5 && lanes[1].alive && lanes[1].bar) { touched = true; kill(lanes[1]); setTimeout(function () { if (!lanes[1].alive && on) revive(lanes[1]); }, 9000); }
      requestAnimationFrame(frame);
    }
    for (var i = 0; i < 240; i++) step(0.05); /* a past to show, also without motion */
    paint(); tell("Three workers share the orders of a shop. Kill one while it is busy.");
    if (calm) {
      lanes.forEach(function (l) { var f = l.btn.onclick; l.btn.onclick = function () { f(); if (!l.alive) { for (var k = 0; k < 130; k++) step(0.05); } paint(); }; });
    } else whenSeen(box, function (v) { if (v && !on) { on = true; last = performance.now(); requestAnimationFrame(frame); } else if (!v) on = false; });
  });

  /* ── Pynenc: waiting without blocking ── an illustration of five dishes and two slots ── */
  $("[data-demo=wait]").forEach(function (box) {
    var N = 5, slots = $(".slot", box), dishes = $(".dishes li", box), say = box.querySelector(".say-now"), picks = $(".pick button", box), timer, frames, at = 0, seen = false;
    function build(naive) {
      var f = [], i, held = [];
      var snap = function (text, run, s, slotNames) { f.push({ text: text, s: s.slice(), slots: slotNames }); };
      var s = Array(N).fill("queued");
      if (naive) {
        s[0] = "run"; snap("Dish 1 starts and asks for dish 2.", 0, s, [["Dish 1", "run"], null]);
        s[0] = "wait"; s[1] = "run"; snap("Dish 1 waits and keeps its slot. Dish 2 starts and asks for dish 3.", 1, s, [["Dish 1 is waiting", "stuck"], ["Dish 2", "run"]]);
        s[0] = s[1] = "stuck"; for (i = 0; i < 4; i++) snap("Both slots wait for dish 3, and dish 3 waits for a slot. Nothing moves again.", 1, s, [["Dish 1 is waiting", "stuck"], ["Dish 2 is waiting", "stuck"]]);
        return f;
      }
      for (i = 0; i < N; i++) {
        s[i] = "run"; if (i) s[i - 1] = "wait";
        snap(i < N - 1 ? "Dish " + (i + 1) + " starts, asks for dish " + (i + 2) + " and gives its slot back." : "Dish 5 needs nothing else, so it cooks.", i, s, [["Dish " + (i + 1), "run"], null]);
      }
      for (i = N - 1; i >= 0; i--) {
        s[i] = "ok"; if (i) s[i - 1] = "run";
        snap(i ? "Dish " + (i + 1) + " is ready. Dish " + i + " takes a slot and goes on." : "All five are ready, and one slot was enough.", i, s, [i ? ["Dish " + i, "run"] : null, null]);
      }
      f.push(f[f.length - 1]); f.push(f[f.length - 1]);
      return f;
    }
    var WORDS = { queued: "in the queue", run: "cooking", wait: "waiting, no slot", stuck: "waiting", ok: "ready" };
    function paint() {
      var f = frames[at];
      dishes.forEach(function (d, i) { d.className = f.s[i] === "queued" ? "" : f.s[i]; d.querySelector("span").textContent = WORDS[f.s[i]]; });
      slots.forEach(function (el, i) { var x = f.slots[i]; el.className = "slot" + (x ? " " + x[1] : ""); el.textContent = x ? x[0] : "free slot"; });
      say.textContent = f.text;
    }
    function start(naive) {
      clearInterval(timer); frames = build(naive); at = calm ? frames.length - 1 : 0; paint();
      picks.forEach(function (p, i) { p.setAttribute("aria-pressed", (i === 0) === naive); });
      if (!calm) timer = setInterval(function () { if (!seen) return; at = (at + 1) % frames.length; paint(); }, 1500);
    }
    picks[0].onclick = function () { start(true); }; picks[1].onclick = function () { start(false); };
    start(false); whenSeen(box, function (v) { seen = v; });
  });

  /* ── Piceli: a recorded session, one step at a time ── */
  $("[data-demo=approve]").forEach(function (box) {
    var steps = $("template", box), pick = box.querySelector(".pick"), term = box.querySelector(".term"), say = box.querySelector(".say-now"), buttons;
    function show(n) {
      term.innerHTML = steps[n].innerHTML.trim(); say.textContent = steps[n].dataset.say;
      buttons.forEach(function (b, i) { b.setAttribute("aria-pressed", i === n); });
    }
    buttons = steps.map(function (t, i) { var b = make("button", { type: "button", textContent: (i + 1) + ". " + t.dataset.name }, pick); b.onclick = function () { show(i); }; return b; });
    show(0);
  });

  /* ── Cistell: which source wins ── every answer was recorded from Cistell itself ── */
  $("[data-demo=sources]").forEach(function (box) {
    var answers = JSON.parse(box.querySelector("script").textContent), rows = $(".layers li", box), checks = $(".layers input", box), term = box.querySelector(".term");
    function draw() {
      var key = checks.slice(0, 4).map(function (c) { return c.checked ? 1 : 0; }).join(""), win = checks.findIndex(function (c) { return c.checked; });
      rows.forEach(function (r, i) { r.classList.toggle("on", i === win); });
      term.textContent = "";
      make("span", { className: "ps", textContent: ">>> " }, term); term.appendChild(document.createTextNode("print(settings.explain())\n"));
      answers[key].forEach(function (line) { make("span", { className: line.indexOf("port") === 0 ? "hot" : "", textContent: line + "\n" }, term); });
    }
    checks.forEach(function (c) { c.onchange = draw; }); draw();
  });
})();
