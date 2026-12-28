/* pynenc.org, every page: copy buttons and pictures that open large.
   With scripts off, a picture is a link to its large version and the copy buttons stay hidden. */
(function () {
  "use strict";
  var $ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

  /* ── copy ── */
  function fallback(text) {
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text; area.setAttribute("readonly", ""); area.className = "hush";
      document.body.appendChild(area); area.select();
      var ok = document.execCommand("copy");
      area.remove();
      if (ok) resolve(); else reject(new Error("copy refused"));
    });
  }
  function copy(text) {
    return navigator.clipboard && window.isSecureContext ? navigator.clipboard.writeText(text) : fallback(text);
  }
  var live = document.createElement("p");
  live.className = "hush"; live.setAttribute("role", "status");
  document.body.appendChild(live);
  function wire(button, text) {
    var label = button.firstChild, was = label.textContent, timer;
    button.addEventListener("click", function () {
      copy(text()).then(function () { return "Copied"; }, function () { return "Failed"; }).then(function (word) {
        label.textContent = word; live.textContent = word;
        clearTimeout(timer);
        timer = setTimeout(function () { label.textContent = was; live.textContent = ""; }, 1500);
      });
    });
  }
  $("[data-copy]").forEach(function (b) { b.hidden = false; wire(b, function () { return b.dataset.copy; }); });
  $("div.highlighter-rouge, figure.highlight").forEach(function (box) {
    if (box.parentNode.closest(".copyable")) return;
    var code = box.querySelector("pre code") || box.querySelector("pre");
    if (!code) return;
    var button = document.createElement("button");
    button.type = "button"; button.className = "copy";
    button.innerHTML = 'Copy<span class="hush"> this code</span>';
    wire(button, function () { return code.textContent.replace(/\n$/, ""); });
    box.classList.add("copyable");
    box.appendChild(button);
  });

  /* Code and tables that scroll can be reached with the keyboard */
  function reach() {
    $("pre, .scroll, .prose table").forEach(function (p) { if (p.scrollWidth > p.clientWidth + 1 || p.scrollHeight > p.clientHeight + 1) p.tabIndex = 0; });
  }
  reach(); window.addEventListener("resize", reach);

  /* ── pictures ── */
  $(".blog-post .prose img").forEach(function (img) {
    if (img.closest("a")) return;
    var a = document.createElement("a");
    a.className = "zoom"; a.href = img.getAttribute("src");
    img.parentNode.insertBefore(a, img); a.appendChild(img);
  });
  var box = document.createElement("dialog"), large = document.createElement("img"), close = document.createElement("button");
  if (!box.showModal) return;
  box.className = "lightbox"; box.setAttribute("aria-label", "Large picture");
  large.alt = ""; close.type = "button"; close.textContent = "Close";
  box.appendChild(close); box.appendChild(large); document.body.appendChild(box);
  box.addEventListener("click", function () { box.close(); });
  box.addEventListener("close", function () { large.removeAttribute("src"); });
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a.zoom");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    large.src = a.href; large.alt = a.querySelector("img").alt;
    box.showModal(); box.scrollTo(0, 0);
  });
})();
