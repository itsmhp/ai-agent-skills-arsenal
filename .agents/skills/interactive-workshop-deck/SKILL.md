---
name: interactive-workshop-deck
description: >-
  Build self-contained, zero-dependency interactive HTML presentations and workshop slide decks
  with a fixed 1440x810 auto-scaled 16:9 stage, multi-zone color themes (light/dark/auto),
  annotated screenshot hotspot tours with region-zoom dialogs, animated HTML+SVG wire and swimlane
  diagrams, copyable snippet drawers, collapsible TOC, and live stateful mini-simulators. Use when
  the user asks for a high-craft interactive HTML presentation, technical workshop deck, product
  walkthrough deck, or browser-native slide deck with embedded widgets and simulations.
---

# Interactive Workshop Deck (`interactive-workshop-deck`)

Use this skill to author single-file, zero-dependency `.html` presentations that feel like interactive web apps rather than static bullet-point slides. Every output file runs offline directly from `file://` in any modern browser with inline `<style>`, inline `<script>`, inline SVG icons, and optional Base64/local screenshots.

## 1. Non-Negotiable Architecture Rules

1. **Fixed `1440×810` Stage, Zero Internal Slide Scroll:**
   - Render all slides inside `#viewport` (`position: fixed; inset: 0 0 62px 0; overflow: hidden`) containing `#stage` (`width: 1440px; height: 810px; transform-origin: 0 0`).
   - Scale and center `#stage` dynamically via JS `fit()`:
     `s = Math.min(vw / 1440, vh / 810)` and `translate(tx, ty) scale(s)`.
   - Expose `Deck.scale = s` so DOM-anchored SVG connectors (`getBoundingClientRect()`) divide deltas by `Deck.scale`.
   - Every slide body fits cleanly inside `624px` vertical budget below the `70px` slide header (`.sh`). Never allow unplanned page scroll inside a slide; split dense content across slides or move deep details into a `[data-pop]` modal (`<dialog id="pop">`).

2. **Multi-Zone Color Canvas (`color-mix` Design Tokens) + Light/Dark/Auto Theme:**
   - Assign each section of the presentation a distinct color zone class on `<section class="slide z-...">` (`.z-blue`, `.z-violet`, `.z-emerald`, `.z-amber`, `.z-rose`, `.z-cyan`, `.z-indigo`, `.z-gold`, `.z-teal`, `.z-fuchsia`, `.z-orange`, `.z-green`, `.z-red`, `.z-slate`).
   - Each zone sets `--zd` (deep accent), `--z2` (bright gradient partner), `--z` (foreground accent), and `--zt` (soft surface tint), with dedicated `html[data-theme="dark"]` overrides so contrast stays crisp in both light and dark modes.
   - Sync `--zc` and `--zc2` on `<html>` during slide transitions (`go()`) so the ambient viewport radial background and bottom navigation bar smoothly shift hue to match the active section.

3. **Interactivity Over Wall-of-Text:**
   - **Click-to-inspect (`data-pop="<id>"`):** Keep slide cards, diagram nodes, and table rows concise (1–2 lines). Attach `data-pop` so clicking opens `<dialog id="pop">` with structured breakdown blocks (*Apa itu*, *Kapan dipakai*, *Cara kerja*, *Contoh*, *Tips*, *Peringatan*) and sibling navigation (`Sebelumnya` / `Berikutnya`).
   - **Screenshot Hotspot Tours (`.shotlay`) & Step Carousels (`.steps`):** When demonstrating UI screens, place numbered pulsing `.hs` badges (`hu0`–`hu7`) and `.hl` spotlight rectangles over the screenshot, synchronized on hover/focus with a right-hand `.hlist` and an auto-play `Jelajahi` (`[data-shot-tour]`) button. Inside `<dialog id="pop">`, support region zoom (`box: [x1, y1, x2, y2]`) toggling between `Perbesar area` and `Lihat utuh`.
   - **Animated HTML+SVG Diagrams (`.dg`):** Combine crisp HTML `.node` cards (and `.lane` swimlanes) with an overlaid `<svg class="wires">`. Animate connection paths on slide entrance using `pathLength="1"` + CSS `stroke-dashoffset` draw animation, and optional glowing data packets (`.bead`).
   - **Live Stateful Simulators (`Deck.W.<kind>`):** For core concepts (routing, architecture trade-offs, pricing/cost comparison, configuration effects, branching flows), build interactive mini-simulators mounted via `<div class="wg" data-wg="id" data-kind="kind"></div>` with `{ enter, leave }` lifecycle hooks and `Deck.timer()` so timers cleanly stop when leaving a slide.

4. **Workshop Ergonomics & Accessibility:**
   - **Bottom Control Bar (`#bar`, `62px`):** Prev/Next buttons, slide counter (`1 / N`), current section badge, proportional section progress rail (`#rail` where each section button uses `flex-grow: var(--n)` and a sliding `.me` indicator dot), plus buttons for **Daftar isi (`#toc` drawer)**, **Teks siap salin (`#snips` searchable snippet drawer)**, **Tema (terang/gelap/otomatis)**, **Gerak (on/off)**, and **Layar penuh**.
   - **Reduced Motion & Keyboard Support:** Honor `prefers-reduced-motion: reduce` by default, toggleable via `.motion` class on `<html>`. Support `ArrowLeft`/`ArrowRight`/`Space`/`PageUp`/`PageDown`/`Home`/`End`/`Escape`, swipe gestures, and focus restoration when `<dialog>` closes.

## 2. Authoring Workflow

1. **Plan the Section Map (`SECS`) & Visual Variety:**
   - Group slides into 4–12 logical sections, each with its own color zone (`z`) and SVG icon.
   - Alternate layouts so consecutive slides never feel repetitive:
     - **Cover (`slide coverslide`)**: Bold gradient title, metadata pills, primary CTA (`Mulai`), and animated right-hand orbit/visual centerpiece.
     - **Journey / Agenda Map**: Interactive clickable roadmap showing sections and live completion rings (`% sudah dibuka`).
     - **Section Opener (`slide hero`)**: Full-bleed zone gradient, big section number orb with rotating rings & floating icon tiles, 4 learning outcomes, and mini section progress map (`.mmap`).
     - **Concept Cards / Comparison Split / Clickable Table / KPI Bars**: Concise visual summaries wired to `data-pop` details.
     - **Architecture / Flow Diagram (`.dg`)** or **Live Widget Simulator (`.wbody > .wg`)**: Hands-on mental model builder.
     - **Annotated Screenshot Tour (`.shotlay`)** or **Guided Steps Carousel (`.steps`)**: Step-by-step practical walkthrough with copyable prompts/code (`.copybox` / `.codebox`).

2. **Write Crisp, High-Signal Copy:**
   - Keep slide headlines (`.sh h2`) on a single visual line (`34px`), highlighting the key term with `<b>` (which inherits `color: var(--z)`).
   - Put context or scope in the subtitle (`.sh p.sub`, `17px`).
   - Store all copyable prompts, formulas, CLI commands, or code snippets in the central `SNIP` registry so they work both inline (`data-copy="s1"`) and inside the searchable `#snips` drawer.

3. **Assemble From the Reference Templates:**
   - Read [references/stage-and-theme-css.md](./references/stage-and-theme-css.md) for the complete CSS token system, `1440×810` stage, color zones, cards, hotspots, SVG wires, bottom rail, drawers, and zoom dialog styles.
   - Read [references/deck-engine-and-widgets.md](./references/deck-engine-and-widgets.md) for the HTML shell, `SECS`/`POP`/`IMG`/`SNIP`/`WGDB` data schemas, Vanilla JS navigation/zoom/hotspot runtime, and `Deck.W.*` interactive simulator pattern.

4. **Visual Verification Before Delivery:**
   - Verify that `SECS` slide start indices (`s`) and counts (`c`) sum strictly to `document.querySelectorAll('.slide').length`.
   - Open the generated `.html` in a real browser (at `1440×900` or `1280×800`) in both Light and Dark themes, click through slides and widgets, test `[data-pop]` modals, and confirm zero text clipping or vertical overflow inside `#stage`.
