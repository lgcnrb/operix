(function () {
  var root = document.documentElement, KEY = "operix-guide-theme";
  try { var saved = localStorage.getItem(KEY); if (saved) root.setAttribute("data-theme", saved); } catch (e) { /* file:// may refuse */ }
  document.getElementById("theme").addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem(KEY, next); } catch (e) { /* not kept */ }
  });
  document.getElementById("print").addEventListener("click", function () { window.print(); });
  // section search: the sidebar and the chapters show only what matches (title or text)
  var q = document.getElementById("q"), links = [].slice.call(document.querySelectorAll(".sl")),
      chapters = [].slice.call(document.querySelectorAll(".ch")), none = document.getElementById("none");
  var low = function (s) { return (s || "").toLocaleLowerCase(); };
  q.addEventListener("input", function () {
    var v = low(q.value.trim()), shown = 0;
    chapters.forEach(function (ch, i) {
      var hit = !v || low(ch.textContent).indexOf(v) >= 0;
      ch.classList.toggle("hide", !hit);
      if (links[i]) links[i].classList.toggle("hide", !hit);
      if (hit) shown++;
    });
    [].slice.call(document.querySelectorAll(".sg")).forEach(function (g) {
      g.classList.toggle("hide", !g.querySelector(".sl:not(.hide)"));
    });
    none.hidden = shown > 0;
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== q) { e.preventDefault(); q.focus(); }
    if (e.key === "Escape" && document.activeElement === q) { q.value = ""; q.dispatchEvent(new Event("input")); }
  });
  // the chapter on screen is marked in the sidebar
  if ("IntersectionObserver" in window) {
    var byId = {};
    links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.classList.remove("on"); });
        var a = byId[en.target.id];
        if (a) { a.classList.add("on"); if (a.scrollIntoView && !q.value) a.scrollIntoView({ block: "nearest" }); }
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    chapters.forEach(function (ch) { io.observe(ch); });
  }
})();
