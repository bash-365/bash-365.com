/* =============================================================================
   BASH site script — assets/js/user-overrides.js
   =============================================================================
   Loaded last by the theme when `user_overrides: true` (_config.yml). The theme
   requests this file whenever that flag is on, so it has to exist.

   One job: on marketing pages (_layouts/marketing.html), mark the "On this page"
   link for the section being read. Everything works without it.
   ============================================================================= */
(function () {
  "use strict";

  var toc = document.querySelector(".bash-toc");
  if (!toc || !("IntersectionObserver" in window)) return;

  var links = {};
  toc.querySelectorAll('a[href^="#"]').forEach(function (a) {
    links[decodeURIComponent(a.getAttribute("href").slice(1))] = a;
  });

  var headings = Array.prototype.filter.call(
    document.querySelectorAll(".bash-prose h2[id]"),
    function (h) { return links[h.id]; }
  );
  if (!headings.length) return;

  function mark(id) {
    Object.keys(links).forEach(function (key) {
      var on = key === id;
      links[key].classList.toggle("active", on);
      if (on) links[key].setAttribute("aria-current", "location");
      else links[key].removeAttribute("aria-current");
    });
  }

  // A heading becomes current once it passes under the fixed navbar; the last
  // one to do so wins, so the mark follows the reader down and back up.
  var observer = new IntersectionObserver(function () {
    var current = headings[0];
    headings.forEach(function (h) {
      if (h.getBoundingClientRect().top < 120) current = h;
    });
    mark(current.id);
  }, { rootMargin: "-100px 0px -60% 0px", threshold: [0, 1] });

  headings.forEach(function (h) { observer.observe(h); });
})();
