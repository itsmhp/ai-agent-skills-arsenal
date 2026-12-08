# Deck Runtime Engine & Interactive Widget Pattern

## 1. HTML Shell Structure

```html
<!DOCTYPE html>
<html lang="en" class="motion">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Interactive Workshop Presentation</title>
  <style>/* Paste base CSS + widget CSS here */</style>
</head>
<body>
  <div id="viewport">
    <main id="stage" aria-live="polite">
      <!-- Slide 0: Cover -->
      <section class="slide coverslide z-indigo" data-sec="Overview" data-title="Cover">
        <!-- Cover content -->
      </section>

      <!-- Content / Diagram / Hotspot / Widget Slides -->
      <section class="slide z-violet" data-sec="Architecture" data-title="Orchestration Simulator">
        <div class="runhead" aria-hidden="true"><b>Architecture</b><span>1/4</span></div>
        <header class="sh">
          <div class="stile" aria-hidden="true"><!-- SVG icon --><span class="sn">1</span></div>
          <div class="tx">
            <h2>How the <b>orchestrator</b> selects actions</h2>
            <p class="sub">Click a sample user message on the left to watch live routing and tool scoring.</p>
          </div>
        </header>
        <div class="body wbody">
          <div class="wg wg-orch" data-wg="orch1" data-kind="orch"></div>
        </div>
      </section>
    </main>
  </div>

  <!-- Bottom Navigation Bar -->
  <nav id="bar" aria-label="Presentation navigation">
    <button type="button" id="btnPrev" aria-label="Previous slide">←</button>
    <span id="cnt" class="cnt">1 / 1</span>
    <button type="button" id="btnNext" aria-label="Next slide">→</button>
    <span id="sec" class="secn"></span>
    <div id="rail" role="group" aria-label="Section map"></div>
    <button type="button" id="btnToc"><span>Contents</span></button>
    <button type="button" id="btnSnip"><span>Snippets</span></button>
    <button type="button" id="btnTheme"><span>Theme: Light</span></button>
    <button type="button" id="btnMotion" aria-pressed="true"><span>Motion: On</span></button>
    <button type="button" id="btnFull" aria-label="Fullscreen">⛶</button>
  </nav>

  <!-- Drawers & Detail Popup Dialog -->
  <aside id="toc" class="drawer" aria-hidden="true"><header><b>Table of Contents</b><button type="button" class="close">✕</button></header><div class="list"></div></aside>
  <aside id="snips" class="drawer" aria-hidden="true"><header><b>Copyable Snippets (<span id="snipcnt">0</span>)</b><button type="button" class="close">✕</button></header><div class="search"><input type="search" placeholder="Search prompts, formulas, code..."></div><div class="list"></div></aside>
  <dialog id="pop"><div id="popBody"></div></dialog>
  <div id="toast" role="status" aria-live="polite"></div>

  <script>/* Data registries (SECS, POP, IMG, SNIP, WGDB) + Deck Engine + Widgets */</script>
</body>
</html>
```

## 2. Data Registries Schema

Keep slide markup clean by storing structured metadata in five plain JS objects:

- **`SECS`**: `[{ no: 0, n: "Overview", z: "indigo", s: 0, c: 2 }, { no: 1, n: "Architecture", z: "violet", s: 2, c: 4 }]`
  - `s` = 0-based start slide index; `c` = slide count in that section. Sum of `c` MUST equal total `.slide` elements.
- **`POP`**: `{ p101: { k: "Core Concept", t: "Popup Title", z: "z-violet", img: "shot_key", box: [x1, y1, x2, y2], s: [["What it is", "<p>...</p>", "k-apa"], ["When to use", "<p>...</p>", "k-kapan"], ["Tips", "<p>...</p>", "k-tips"]] } }`
  - `box` (optional) gives pixel coordinates `[left, top, right, bottom]` on `IMG[img]` (`[width, height, src]`) so `layoutZoom()` zooms straight into that UI control.
- **`IMG`**: `{ shot_key: [1600, 1200, "data:image/webp;base64,..._or_relative_path.png"] }`
- **`SNIP`**: `{ s1: { s: 2, k: "Prompt", t: "System Instructions", x: "Full copy-ready text..." } }`
- **`WGDB`**: `{ orch1: { /* configuration object passed into Deck.W.orch(root, cfg) */ } }`

## 3. Core Runtime & Widget Lifecycle Contract

```javascript
window.Deck = { W: {}, scale: 1 };

(function(Deck){
  var root = document.documentElement;
  var vp = document.getElementById("viewport"), stage = document.getElementById("stage");
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  var cur = 0, inst = {};

  /* Auto-scale 1440x810 stage to any screen without layout shift */
  function fit(){
    var w = vp.clientWidth, h = vp.clientHeight;
    var s = Math.min(w / 1440, h / 810);
    var tx = Math.round((w - 1440 * s) / 2), ty = Math.round((h - 810 * s) / 2);
    stage.style.transform = "translate(" + tx + "px," + ty + "px) scale(" + s + ")";
    Deck.scale = s;
  }
  window.addEventListener("resize", fit);

  /* Motion-aware cancellable timer for widgets */
  Deck.timer = function(){
    var ts = [];
    return {
      at: function(ms, fn){
        var m = root.classList.contains("motion");
        ts.push(setTimeout(fn, m ? ms : Math.min(ms, 1)));
      },
      clear: function(){ ts.forEach(clearTimeout); ts = []; }
    };
  };

  /* Helper to compute stage-local coordinates for DOM-anchored SVG wires */
  Deck.rel = function(container, node){
    var r = container.getBoundingClientRect(), b = node.getBoundingClientRect(), s = Deck.scale || 1;
    return { x: (b.left - r.left) / s, y: (b.top - r.top) / s, w: b.width / s, h: b.height / s };
  };

  /* Widget lifecycle: initialize once, run enter() on slide show, leave() on slide exit */
  function enterWidgets(sl){
    sl.querySelectorAll(".wg[data-wg]").forEach(function(el){
      var id = el.getAttribute("data-wg"), kind = el.getAttribute("data-kind");
      if (!inst[id] && Deck.W[kind]) inst[id] = Deck.W[kind](el, (window.WGDB && WGDB[id]) || {}) || {};
      if (inst[id] && inst[id].enter) inst[id].enter();
    });
  }
  function leaveWidgets(sl){
    sl.querySelectorAll(".wg[data-wg]").forEach(function(el){
      var o = inst[el.getAttribute("data-wg")];
      if (o && o.leave) o.leave();
    });
  }

  Deck.go = function(i){
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (slides[cur] && i !== cur) { slides[cur].classList.remove("active"); leaveWidgets(slides[cur]); }
    cur = i;
    var sl = slides[cur];
    sl.classList.add("active");
    var cs = getComputedStyle(sl);
    root.style.setProperty("--zc", cs.getPropertyValue("--zd").trim() || "#2457E6");
    root.style.setProperty("--zc2", cs.getPropertyValue("--z2").trim() || "#38A3FF");
    document.getElementById("cnt").textContent = (cur + 1) + " / " + slides.length;
    enterWidgets(sl);
  };

  fit();
  Deck.go(0);
})(window.Deck);
```

## 4. Designing High-Impact Interactive Widgets (`Deck.W.*`)

Choose widget archetypes that turn passive reading into active experimentation:

1. **Side-by-Side Mode Simulator (`omsim`):** Two parallel lanes (e.g., *Classic* vs *Generative*, or *Before* vs *After*) stepping through an execution timeline with live latency, credit, or cost counters.
2. **Parameter & Cost Calculator (`omcost`):** Scenario buttons + `input[type="range"]` volume sliders driving animated comparative bars and instant ROI/cost readouts.
3. **Toggle Builder with Completeness Ring (`instr`):** Toggleable building blocks on the left, live assembled prompt/config preview in the center, SVG circular progress meter (`pathLength="100"`), and an impact warning box listing what breaks when a toggle is turned off.
4. **Interactive Decision / Settings Matrix (`settings` / `eval`):** Segmented controls for configuration flags + clickable test queries showing live simulated output and highlighting which setting helped (`pos`) or hurt (`neg`).
5. **Swimlane Route Player (`publish` / `mcp`):** Multi-lane process nodes connected by dynamic SVG cubic Bézier paths (`M x1 y1 C mx y1 mx y2 x2 y2`) with step-by-step *Play flow* playback and draft-vs-published state cards.
