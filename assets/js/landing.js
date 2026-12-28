/* pynenc.org: tabs, the side menu and the three small demos of the project pages.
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

  /* ── the menu at the side marks where you are ── */
  $(".rail").forEach(function (rail) {
    var links = $("a", rail), targets = links.map(function (a) { return document.getElementById(a.hash.slice(1)); }), queued = false;
    function draw() {
      queued = false;
      var mid = window.innerHeight * 0.4, now = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top <= mid) now = i; });
      links.forEach(function (a, i) { if (i === now) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    }
    window.addEventListener("scroll", function () { if (!queued) { queued = true; requestAnimationFrame(draw); } }, { passive: true });
    window.addEventListener("resize", draw); draw();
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
