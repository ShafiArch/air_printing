/* Air Printing: theme switch (shared with the works site), the GIF drawn for each theme,
   a lightbox for renders and drawings, and the current section in the top bar. */
(function () {
  "use strict";
  var root = document.documentElement;

  /* the animation has a copy for each canvas colour, so it sits on the page without a box */
  var gifs = [].slice.call(document.querySelectorAll("img[data-gif]"));
  function gif() {
    var t = root.dataset.theme || "trace";
    gifs.forEach(function (img) {
      var src = img.getAttribute("data-" + t) || img.getAttribute("data-trace");
      if (img.getAttribute("src") !== src) img.setAttribute("src", src);
    });
  }

  /* themes: Trace, Night, Clay; remembered with the works site's key */
  var btns = [].slice.call(document.querySelectorAll(".themes button"));
  function mark() { btns.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.theme === root.dataset.theme ? "true" : "false"); }); }
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      root.dataset.theme = b.dataset.theme; mark(); gif();
      try { localStorage.setItem("site-theme", b.dataset.theme); } catch (e) {}
    });
  });
  mark(); gif();

  /* lightbox: renders, the animation and the drawings */
  var lb = document.querySelector(".lb"), inner = lb.querySelector(".lb-in");
  function close() { lb.hidden = true; inner.innerHTML = ""; document.body.style.overflow = ""; }
  function open(node) {
    inner.innerHTML = "";
    if (node.tagName.toLowerCase() === "img") {
      var big = document.createElement("img");
      big.src = node.currentSrc || node.src; big.alt = node.alt;
      inner.appendChild(big);
    } else {
      inner.appendChild(node.cloneNode(true));
    }
    lb.hidden = false; document.body.style.overflow = "hidden";
    lb.querySelector("button").focus();
  }
  document.querySelectorAll("figure img, figure > svg.dg, .wide-dg > svg.dg").forEach(function (n) {
    n.addEventListener("click", function () { open(n); });
  });
  lb.addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !lb.hidden) close(); });

  /* the section in view, marked in the top bar */
  var links = [].slice.call(document.querySelectorAll(".toc a"));
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) links.forEach(function (a) { a.classList.toggle("on", a.getAttribute("href") === "#" + e.target.id); });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    document.querySelectorAll(".project").forEach(function (s) { io.observe(s); });
  }
})();
