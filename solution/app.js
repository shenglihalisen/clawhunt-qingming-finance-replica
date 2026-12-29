(function () {
  "use strict";

  var TABS = {
    overview: {
      label: "本月净现金流", value: "¥2,480,600", delta: "+12.4% 环比",
      points: "0,104 40,96 80,102 120,84 160,88 200,70 240,76 280,58 320,64 360,46 400,52 440,34 480,40",
      chips: [["收入", "¥6,840,200"], ["支出", "¥4,359,600"], ["结余", "¥2,480,600"]]
    },
    ledger: {
      label: "今日待对账流水", value: "¥318,200", delta: "共 1,284 笔 · 已完成 99.2%",
      points: "0,60 40,74 80,66 120,88 160,80 200,96 240,86 280,100 320,90 360,104 400,96 440,108 480,100",
      chips: [["已对账", "1,274 笔"], ["待处理", "10 笔"], ["差异", "¥0"]]
    },
    report: {
      label: "本季可抵扣进项", value: "¥1,044,800", delta: "+6.8% 环比",
      points: "0,110 40,104 80,96 120,98 160,86 200,80 240,84 280,70 320,72 360,60 400,56 440,44 480,38",
      chips: [["进项发票", "1,842 张"], ["销项发票", "2,310 张"], ["税负率", "3.1%"]]
    }
  };

  var SPEC_SELECTORS = [
    "#nav", "#brand", "#nav-links", "#btn-nav-cta", "#hero", "#eyebrow", "#hero-title", "#hero-lead",
    "#cta-row", "#btn-trial", "#btn-demo", "#trust-row", "#hero-visual", "#app-card", "#app-tabs",
    "#app-figure", "#app-chart", "#app-foot", "#float-chip", "#stats", "#stat-1", "#stat-2", "#stat-3", "#stat-4"
  ];

  function $(id) { return document.getElementById(id); }
  var q = new URLSearchParams(location.search);
  var S = { tab: "overview", specs: false };

  function applyTab(key) {
    if (!TABS[key]) key = "overview";
    var t = TABS[key];
    $("app-figure-label").textContent = t.label;
    $("app-figure-value").textContent = t.value;
    $("app-figure-delta").textContent = t.delta;
    $("chart-line").setAttribute("points", t.points);
    $("chart-area").setAttribute("d", "M0,140 L" + t.points.replace(/ /g, " L") + " L480,140 Z");
    var chips = document.querySelectorAll("#app-foot .chip");
    for (var i = 0; i < chips.length; i++) {
      chips[i].querySelector(".ck").textContent = t.chips[i][0];
      chips[i].querySelector(".cv").textContent = t.chips[i][1];
    }
    var tabs = document.querySelectorAll("#app-tabs .app-tab");
    for (i = 0; i < tabs.length; i++) tabs[i].classList.toggle("active", tabs[i].getAttribute("data-tab") === key);
    S.tab = key;
    syncDiag();
  }

  function renderSpecs(on) {
    S.specs = !!on;
    var layer = $("spec-layer");
    layer.innerHTML = "";
    $("btn-specs").textContent = on ? "隐藏标注" : "显示标注";
    document.body.classList.toggle("specs-on", !!on);
    layer.setAttribute("aria-hidden", on ? "false" : "true");
    if (!on) { syncDiag(); return 0; }
    var n = 0;
    for (var i = 0; i < SPEC_SELECTORS.length; i++) {
      var el = document.querySelector(SPEC_SELECTORS[i]);
      if (!el) continue;
      var r = el.getBoundingClientRect();
      var box = document.createElement("div");
      box.className = "spec-box";
      box.setAttribute("data-spec", SPEC_SELECTORS[i]);
      box.style.left = r.left + "px";
      box.style.top = r.top + "px";
      box.style.width = r.width + "px";
      box.style.height = r.height + "px";
      var tag = document.createElement("span");
      tag.className = "spec-tag";
      tag.textContent = SPEC_SELECTORS[i] + "  " + Math.round(r.width) + "×" + Math.round(r.height);
      box.appendChild(tag);
      layer.appendChild(box);
      n++;
    }
    syncDiag();
    return n;
  }

  var btns = document.querySelectorAll("#app-tabs .app-tab");
  for (var i = 0; i < btns.length; i++) {
    (function (b) {
      b.addEventListener("click", function () { applyTab(b.getAttribute("data-tab")); });
    })(btns[i]);
  }
  $("btn-specs").addEventListener("click", function () { renderSpecs(!S.specs); });

  function diag() {
    return {
      tab: S.tab, specs: S.specs, boxes: document.querySelectorAll("#spec-layer .spec-box").length,
      scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth,
      errors: window.__consoleErrors || 0
    };
  }
  function syncDiag() {
    if (q.get("diag") === "1" && $("diagFlag")) $("diagFlag").textContent = JSON.stringify(diag());
  }

  window.__app = {
    ready: true,
    tabs: Object.keys(TABS),
    selectors: SPEC_SELECTORS.slice(),
    state: function () { return { tab: S.tab, specs: S.specs }; },
    setTab: applyTab,
    toggleSpecs: function (on) { return renderSpecs(on === undefined ? !S.specs : on); },
    diag: diag
  };

  if (q.get("tab") && TABS[q.get("tab")]) S.tab = q.get("tab");
  applyTab(S.tab);
  if (q.get("specs") === "1") renderSpecs(true);
  syncDiag();
})();
