/* Theme toggle. The button is gated on [data-js], set by the head script. */
(function () {
  "use strict";

  var root = document.documentElement;
  var toggle = document.querySelector(".theme-toggle");
  if (!toggle) return;

  var metas = document.querySelectorAll('meta[name="theme-color"]');
  var BG = { light: "#ffffff", dark: "#111111" };

  var current = function () {
    return (
      root.dataset.theme ||
      (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
    );
  };

  var describe = function (theme) {
    toggle.setAttribute(
      "aria-label",
      theme === "dark" ? "switch to light theme" : "switch to dark theme"
    );
  };

  var apply = function (theme) {
    root.dataset.theme = theme;
    metas.forEach(function (m) {
      m.setAttribute("content", BG[theme]);
    });
    describe(theme);
    try {
      localStorage.setItem("theme", theme);
    } catch (e) {}
  };

  describe(current());

  toggle.addEventListener("click", function () {
    apply(current() === "dark" ? "light" : "dark");
  });
})();

/* Marks the section being read in the contents rail: the last heading past
   the top quarter, or the last on screen once scrolled to the bottom. */
(function () {
  "use strict";

  var rail = document.querySelector(".toc-rail .toc");
  if (!rail) return;

  var links = {};
  rail.querySelectorAll('a[href^="#"]').forEach(function (a) {
    links[decodeURIComponent(a.hash.slice(1))] = a;
  });
  var headings = Array.prototype.filter.call(
    document.querySelectorAll(".post-body :is(h2, h3)[id]"),
    function (h) { return links[h.id]; }
  );
  if (!headings.length) return;

  var active = null;
  var queued = false;

  var update = function () {
    queued = false;
    var line = window.innerHeight / 4;
    var atBottom =
      window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
    var found = null;
    for (var i = 0; i < headings.length; i++) {
      var top = headings[i].getBoundingClientRect().top;
      if (top <= (atBottom ? window.innerHeight : line)) found = headings[i];
      else break;
    }
    var next = found ? links[found.id] : null;
    if (next === active) return;
    if (active) active.removeAttribute("aria-current");
    active = next;
    if (!active) return;
    active.setAttribute("aria-current", "location");
    /* keep it visible when the rail itself scrolls; never moves the page */
    var a = active.getBoundingClientRect();
    var r = rail.getBoundingClientRect();
    if (a.top < r.top) rail.scrollTop -= r.top - a.top;
    else if (a.bottom > r.bottom) rail.scrollTop += a.bottom - r.bottom;
  };

  var schedule = function () {
    if (!queued) {
      queued = true;
      requestAnimationFrame(update);
    }
  };

  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
  update();
})();
