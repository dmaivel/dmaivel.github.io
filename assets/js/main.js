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
