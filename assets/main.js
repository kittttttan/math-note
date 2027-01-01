/* 数学ノート 共通スクリプト: 数式の描画、章内目次の現在地、配色の切り替え。 */
(function () {
  "use strict";

  var root = document.documentElement;

  /* ---- 数式 ---- */
  function renderMath(target) {
    if (typeof renderMathInElement !== "function") return;
    renderMathInElement(target || document.body, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false }
      ],
      ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "option", "svg"],
      throwOnError: false
    });
  }
  window.mathNote = { renderMath: renderMath };

  /* ---- 配色 ---- */
  function currentTheme() {
    var set = root.getAttribute("data-theme");
    if (set) return set;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function initTheme() {
    var button = document.getElementById("theme-toggle");
    if (!button) return;
    function label() {
      button.textContent = currentTheme() === "dark" ? "明るくする" : "暗くする";
    }
    label();
    button.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try {
        localStorage.setItem("math-note-theme", next);
      } catch (e) {
        /* 保存できなくても表示は切り替わる */
      }
      label();
    });
  }

  /* ---- 章内目次: 中身は tools/site.py が HTML に書く。ここでは、今読んでいる節に印をつける ---- */
  function initToc() {
    var heads = document.querySelectorAll("main h2[id]");
    var links = {};
    document.querySelectorAll("#toc a").forEach(function (a) {
      links[a.getAttribute("href").slice(1)] = a;
    });

    if (!("IntersectionObserver" in window)) return;
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          Object.keys(links).forEach(function (id) {
            links[id].classList.toggle("current", id === entry.target.id);
          });
        });
      },
      { rootMargin: "-10% 0px -75% 0px" }
    );
    heads.forEach(function (h) {
      observer.observe(h);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initToc();
    initTheme();
    renderMath();
  });
})();
