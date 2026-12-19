/* Small and optional: the page reads fully without this file.
   Adding #review to the address shows the "to confirm" markers used while
   the content is being checked. */
(function () {
  var root = document.documentElement;
  if (location.hash === "#review" || /(^|[?&])review(=|&|$)/.test(location.search)) {
    root.classList.add("review");
  }
  // Open a project directly from a link such as #prj-iocl
  var id = location.hash.replace("#", "");
  if (id) {
    var el = document.querySelector('details.project[data-id="' + id + '"]');
    if (el) { el.open = true; el.scrollIntoView(); }
  }
})();
