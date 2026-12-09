# AI Agent Skills Arsenal

A cross-AI collection of **347 specialized Agent Skills (`SKILL.md`)** and **2 custom Agent definitions** covering interactive HTML presentations, UI/UX design systems, animated SVG/3D/video pipelines, Google Cloud & GKE engineering, Genkit/Remotion/Three.js/GSAP, PowerPoint/Docs/Sheets workflows, and trading/automation agents.

Designed for **one-command installation** across every major AI coding and desktop agent:
- **Google Antigravity / Gemini CLI**
- **Claude Code & Claude Desktop**
- **ChatGPT / OpenAI Codex**
- **Kiro IDE & KiroCrew**
- **Cursor, Windsurf, GitHub Copilot, OpenCode, Cline, and Roo**

---

## How Cross-AI Sync Works

```mermaid
flowchart LR
    Repo["ai-agent-skills-arsenal\n(.agents/skills/ — 347 Skills\n.agents/agents/ & .kiro/agents/)"] --> Installer["install-skills.py / .ps1 / .sh"]
    Installer --> Universal["Universal Hub\n~/.agents/skills/\n(Cursor, Windsurf, Copilot, OpenCode)"]
    Installer --> Antigravity["Google Antigravity\n~/.gemini/config/plugins/\nhtml-presentation-studio/"]
    Installer --> Claude["Claude Code & Desktop\n~/.claude/skills/"]
    Installer --> Codex["ChatGPT / OpenAI Codex\n~/.codex/skills/"]
    Installer --> Kiro["Kiro IDE & KiroCrew\n~/.kiro/skills/ & ~/.kiro/crew/skills/"]
```

---

## Quick Start (Windows / macOS / Linux)

### 1. Clone the Repository
```bash
git clone https://github.com/itsmhp/ai-agent-skills-arsenal.git
cd ai-agent-skills-arsenal
```

### 2. Run the Global Installer (One Command)

- **Windows / macOS / Linux (Python 3 — Recommended):**
  ```bash
  python install-skills.py
  ```
- **Windows PowerShell (Zero dependencies, no Python required):**
  ```powershell
  .\install-skills.ps1
  ```
- **macOS / Linux (Bash):**
  ```bash
  chmod +x install-skills.sh
  ./install-skills.sh
  ```
- **Via `skills` CLI (`npx`) — Optional:**
  ```bash
  npx skills add itsmhp/ai-agent-skills-arsenal
  ```

Once installed, all 347 skills and custom agents are available **globally** across every project and workspace on your machine.

> **Panduan Lengkap, Pengelompokan & Combo Skill (dengan Diagram Mermaid):**
> - [**SKILLS_GUIDE.md**](./SKILLS_GUIDE.md) — Peta ekosistem 4 pilar / 14 domain, *Decision Tree* "Mau bikin apa -> pakai skill apa", 12 resep combo terbaik (*Power Combos*), Matriks Sinergi, dan template prompt siap pakai.
> - [**SKILLS_CATALOG.md**](./SKILLS_CATALOG.md) — Direktori lengkap seluruh **347 skill + 2 agent** beserta fungsi dan rekomendasi pasangan combo masing-masing.

---

## Advanced Installer Options (`install-skills.py`)

```bash
# List all skills in the arsenal with descriptions
python install-skills.py --list

# Preview changes without writing any files
python install-skills.py --dry-run

# Install only specific skills
python install-skills.py --only interactive-workshop-deck,frontend-slides,frontend-design

# Install directly into a specific team project repository
python install-skills.py --project /path/to/my-team-project

# Pull the latest updates and re-sync all local AI agents
git pull
python install-skills.py
```

---

## Supported AI Platforms & Target Paths

| AI Platform | Global Install Path | Project Install Path (`--project`) |
| :--- | :--- | :--- |
| **Google Antigravity** | `~/.gemini/config/plugins/html-presentation-studio/` | `.agents/skills/` + `AGENTS.md` |
| **Claude (Code & Desktop)** | `~/.claude/skills/` | `.claude/skills/` + `CLAUDE.md` |
| **ChatGPT / OpenAI Codex** | `~/.codex/skills/` | `.agents/skills/` + `AGENTS.md` |
| **Kiro IDE & KiroCrew** | `~/.kiro/skills/` & `~/.kiro/crew/skills/`* | `.kiro/skills/` + `.kiro/steering/` |
| **Universal (`skills.sh`)** *(Cursor, Windsurf, Copilot, Cline, OpenCode)* | `~/.agents/skills/` | `.agents/skills/` + `AGENTS.md` |

*\*Note: For `~/.kiro/crew/skills/`, the installer preserves existing built-in KiroCrew skills by default unless `--force-crew` is explicitly passed.*

> **Using ChatGPT Web (`chatgpt.com`) or Claude Web (`claude.ai`)?**
> Upload `.agents/skills/interactive-workshop-deck/SKILL.md` along with the two files in its `references/` folder directly into **Project Files / Project Knowledge**.

---

## Presentation Authoring Pipeline

```mermaid
flowchart TD
    Brief["Topic & Audience Brief"] --> Stage["1. Stage & Deck Engine\ninteractive-workshop-deck\nfrontend-slides / html-ppt-skill"]
    Stage --> Design["2. Visual System & Tokens\nfrontend-design / ui-ux-pro-max\ndesign-system / theme-factory"]
    Design --> Diagrams["3. Diagrams, SVG & Charts\nvisual-explainer / diagram-design\ndom-anchored-svg-connectors / evident-charts"]
    Diagrams --> Motion["4. Motion Physics & Simulators\nliving-ui / living-ui-blocks\ngsap / explain-for"]
    Motion --> Output["Single-File Interactive HTML Deck\n(1440x810 Auto-Scale, Light/Dark, Live Widgets)"]
```

---

## Custom Agents Included (2 Agents)

| Agent | Path | Target Platform | Purpose |
| :--- | :--- | :--- | :--- |
| **`trade-planner`** | `.agents/agents/trade-planner.yaml` | Universal (`~/.agents/agents/`) | MetaTrader 5 pending order planner paired with `pending-order-planner` skill. |
| **`9remote`** | `.kiro/agents/9remote.json` | Kiro CLI (`~/.kiro/agents/`) | 9Remote lifecycle notification hooks for Kiro CLI. |

---

## Core Interactive Presentation Catalog (22 Flagship Skills + 325 Extended Skills)

Run `python install-skills.py --list` to browse all **347 skills** in the repository (including Google Cloud / GKE / BigQuery / Spanner, Genkit, Remotion, Three.js, GSAP, Antislop, BRI PowerPoint, Tavily, Figma, and more). Below are the 22 flagship presentation & visual craft skills:

### 1. Flagship Interactive Presentation Engine
| Skill | Primary Purpose |
| :--- | :--- |
| **`interactive-workshop-deck`** | **Core Engine:** Fixed `1440×810` (16:9) auto-scaled stage with zero internal scroll, 14 semantic CSS `color-mix()` zones (Light/Dark/Auto), annotated screenshot hotspot tours + `<dialog>` region zoom, proportional section rail, collapsible TOC, searchable copy-snippets drawer, animated HTML+SVG wire diagrams, and `Deck.W.*` live simulator lifecycle. |

### 2. HTML Slide Layouts & Deck Generators
| Skill | Primary Purpose |
| :--- | :--- |
| **`frontend-slides`** | Single-file zero-dependency HTML presentations, strict 16:9 viewport-fitting rules, keyboard/touch navigation, and anti-AI-slop aesthetics. |
| **`html-ppt-skill`** | Template-driven HTML slide studio with diverse layout archetypes (cover, hero opener, split code, card grids) and smooth transitions. |
| **`html-presentations`** | Minimalist single-file HTML slide decks using vanilla CSS/JS and inline SVG diagrams. |
| **`slides`** | Strategic presentation storytelling, copywriting formulas, KPI/Chart.js exhibits, and contextual slide design tokens. |

### 3. UI/UX Design Systems, Typography & Visual Craft
| Skill | Primary Purpose |
| :--- | :--- |
| **`frontend-design`** | Production-grade aesthetic direction, expressive typography, intentional color hierarchy, and refined micro-interactions. |
| **`ui-ux-pro-max`** | Comprehensive design intelligence: product palettes, font pairings, light/dark contrast rules, and UX guidelines. |
| **`design-system`** | Three-layer token architecture (`primitive -> semantic -> component`), spacing scales, and component specifications. |
| **`theme-factory`** | Ready-to-use visual themes and on-the-fly custom theme generation for decks, docs, and web artifacts. |
| **`frontend-design-workflow`** | Mockup-before-code workflow, visual evidence verification, and fresh-user usability review. |
| **`canvas-design`** | High-craft visual composition, poster-grade layouts, and typographic art direction. |
| **`web-artifacts-builder`** | Building rich, multi-component interactive web artifacts when state complexity grows. |

### 4. Interactive Explainers, Architecture Diagrams, Connectors & Charts
| Skill | Primary Purpose |
| :--- | :--- |
| **`visual-explainer`** | Turns technical systems, architecture reviews, and comparison matrices into standalone interactive HTML explainers and decks. |
| **`diagram-design`** | Branded architecture, swimlane, sequence, state machine, Sankey, Wardley, and data-flow diagrams in HTML/SVG. |
| **`draw-better-svg`** | Geometry planning, clean editable vector authoring, visual inspection, and SVG animation techniques. |
| **`dom-anchored-svg-connectors`** | Draws crisp SVG connectors anchored to measured DOM rects (`getBoundingClientRect()`) so lines never drift from boxes. |
| **`data-visualization-master`** | Graphical perception principles (Cleveland & McGill, Tufte, Nature Methods) for publication-grade figures and dashboards. |
| **`evident-charts`** | Explanatory chart design with deterministic checks for overlaps, baselines, dual axes, and accessible palettes. |

### 5. Motion Physics, Animation & Audience Calibration
| Skill | Primary Purpose |
| :--- | :--- |
| **`living-ui`** | Time-based `requestAnimationFrame` motion feel (springs, exponential follow), single-focus highlighting, idle tours, and `prefers-reduced-motion`. |
| **`living-ui-blocks`** | Copy-ready JS helper blocks (`loop`, `follow`, `spring`, etc.) paired with `living-ui`. |
| **`gsap`** | Tween, timeline, stagger, easing, and transform-performance reference for choreographed animations. |
| **`explain-for`** | Calibrates vocabulary, analogies, tone, and depth for a specific target audience (executives, engineers, beginners, workshop attendees). |

---

## Example Prompt

Once installed, open any workspace with your preferred AI agent and prompt:

> *"Build a self-contained single-file interactive HTML workshop presentation about **[Your Topic]** using `interactive-workshop-deck`, `frontend-design`, and `dom-anchored-svg-connectors`. Use a 1440×810 auto-scaled stage with distinct color zones per section, Light/Dark mode, animated SVG architecture diagrams, clickable detail popups (`data-pop`), a searchable copy-snippets drawer, and at least 2 stateful interactive mini-simulators (`Deck.W.*`)."*

---

## Adding New Skills to the Arsenal

1. Create or copy a new skill folder into `.agents/skills/<skill-name>/SKILL.md` (ensure the YAML frontmatter has `name: <skill-name>` matching the folder name, plus a clear `description`).
2. Run `python install-skills.py` to sync the new skill to all AI agents on your machine.
3. Commit and push to GitHub so every other machine can sync with `git pull && python install-skills.py`.
