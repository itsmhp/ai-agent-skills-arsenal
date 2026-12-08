# AI Agent Skills Arsenal

Gudang pusat **22 Agent Skills (`SKILL.md`)** lintas-AI untuk membangun **presentasi HTML interaktif satu file (*zero-dependency*)**, simulator aplikasi hidup (*live mini-simulators*), sistem desain UI/UX modern, dan diagram arsitektur HTML+SVG beranimasi.

Dirancang agar langsung kompatibel dan bisa dipasang dalam **1 perintah** ke semua AI Coding & Desktop Agents:
- **Google Antigravity / Gemini CLI**
- **Claude Code & Claude Desktop**
- **ChatGPT / OpenAI Codex**
- **Kiro IDE & KiroCrew**
- **Cursor, Windsurf, GitHub Copilot, OpenCode, Cline, Roo**

---

## Quick Start (Pasang di PC Baru — Windows / macOS / Linux)

### 1. Clone Repository
```bash
git clone https://github.com/itsmhp/ai-agent-skills-arsenal.git
cd ai-agent-skills-arsenal
```

### 2. Jalankan Installer Global (1 Perintah)

* **Semua OS dengan Python 3 (Windows / macOS / Linux):**
  ```bash
  python install-skills.py
  ```
* **Windows PowerShell (Tanpa Python sekalipun):**
  ```powershell
  .\install-skills.ps1
  ```
* **macOS / Linux (Bash):**
  ```bash
  chmod +x install-skills.sh
  ./install-skills.sh
  ```
* **Via `skills` CLI (`npx`) — Opsional:**
  ```bash
  npx skills add itsmhp/ai-agent-skills-arsenal
  ```

Setelah dijalankan, ke-22 skill langsung aktif secara **Global** di semua project dan folder pada PC tersebut!

---

## Opsi Perintah Lanjutan (`install-skills.py`)

```bash
# Lihat daftar lengkap semua skill beserta deskripsinya
python install-skills.py --list

# Simulasi (preview) tanpa menulis file apa pun
python install-skills.py --dry-run

# Pasang hanya skill tertentu
python install-skills.py --only interactive-workshop-deck,frontend-slides,frontend-design

# Pasang langsung ke dalam satu folder project spesifik (misal untuk repo tim)
python install-skills.py --project /path/to/my-team-project

# Update semua skill di PC setelah git pull
git pull
python install-skills.py
```

---

## Peta Lokasi Instalasi Lintas-AI

Installer secara otomatis menyinkronkan skill ke direktori resmi masing-masing AI:

| Platform AI | Lokasi Global | Lokasi Project (`--project`) |
| :--- | :--- | :--- |
| **Google Antigravity** | `~/.gemini/config/plugins/html-presentation-studio/` | `.agents/skills/` + `AGENTS.md` |
| **Claude (Code & Desktop)** | `~/.claude/skills/` | `.claude/skills/` + `CLAUDE.md` |
| **ChatGPT / OpenAI Codex** | `~/.codex/skills/` | `.agents/skills/` + `AGENTS.md` |
| **Kiro IDE & KiroCrew** | `~/.kiro/skills/` & `~/.kiro/crew/skills/`* | `.kiro/skills/` + `.kiro/steering/` |
| **Universal (`skills.sh`)** *(Cursor, Windsurf, Copilot, Cline, OpenCode)* | `~/.agents/skills/` | `.agents/skills/` + `AGENTS.md` |

*\*Catatan: Pada `~/.kiro/crew/skills/`, installer secara cerdas menjaga skill bawaan KiroCrew tetap utuh tanpa menimpanya.*

> **Tips untuk ChatGPT Web (`chatgpt.com`) / Claude Web (`claude.ai`):**
> Jika menggunakan versi browser cloud murni, unggah file `.agents/skills/interactive-workshop-deck/SKILL.md` beserta folder `references/`-nya ke dalam **Project Files / Project Knowledge**.

---

## Katalog 22 Skill di Dalam Arsenal

### 1. Flagship Interactive Presentation Engine
| Skill | Fungsi Utama |
| :--- | :--- |
| **`interactive-workshop-deck`** | **Skill Utama:** Kanvas `1440×810` (16:9) *auto-scaled* tanpa scroll internal, 14 zona warna CSS `color-mix()` (*Light/Dark/Auto*), *annotated screenshot hotspot tour* + popup `<dialog>` *region zoom*, *section rail* proporsional, *collapsible TOC*, *searchable copy-snippets drawer*, diagram kabel SVG animasi, dan *engine* simulator `Deck.W.*`. |

### 2. HTML Slide Layouts & Deck Generators
| Skill | Fungsi Utama |
| :--- | :--- |
| **`frontend-slides`** | Presentasi HTML *single-file zero-dependency*, aturan ketat *16:9 viewport-fitting*, navigasi keyboard/touch, dan estetika *anti-AI-slop*. |
| **`html-ppt-skill`** | Studio template layout slide beragam (*cover*, *hero opener*, *split code*, *grid cards*) dan transisi halus. |
| **`html-presentations`** | Pembuatan slide HTML satu file berbasis Vanilla CSS/JS dan diagram SVG *inline*. |
| **`slides`** | Strategi narasi slide, *copywriting* presentasi, komponen KPI/Chart, dan *design tokens* slide. |

### 3. UI/UX Design Systems, Typography & Visual Polish
| Skill | Fungsi Utama |
| :--- | :--- |
| **`frontend-design`** | Standar desain antarmuka kelas produksi, komposisi tipografi tajam, warna kontekstual, dan *micro-interactions*. |
| **`ui-ux-pro-max`** | *Design intelligence* lengkap: palet warna produk, pasangan font, aturan kontras *light/dark*, dan pedoman UX. |
| **`design-system`** | Arsitektur *3-layer tokens* (`primitive → semantic → component`), skala jarak, dan spesifikasi komponen. |
| **`theme-factory`** | *Toolkit* tema warna & tipografi siap pakai maupun pembuatan tema kustom untuk *deck* dan *artifacts*. |
| **`frontend-design-workflow`** | Alur kerja *mockup-before-code*, pembuktian visual, dan evaluasi *zero-context usability*. |
| **`canvas-design`** | Komposisi seni visual, poster, dan tata letak estetis berpresisi tinggi. |
| **`web-artifacts-builder`** | Pembuatan aplikasi/artefak web interaktif multi-komponen yang kompleks. |

### 4. Interactive Explainers, Architecture Diagrams, Connectors & Charts
| Skill | Fungsi Utama |
| :--- | :--- |
| **`visual-explainer`** | Mengubah konsep sistem, matriks perbandingan, dan arsitektur teknis menjadi halaman/slide HTML interaktif mandiri. |
| **`diagram-design`** | Puluhan tipe diagram teknis (*architecture, swimlane, sequence, state machine, Sankey, Wardley, data flow*) dalam HTML/SVG. |
| **`draw-better-svg`** | Perencanaan geometri, pembuatan, inspeksi visual, dan animasi vektor SVG *editable* yang rapi. |
| **`dom-anchored-svg-connectors`** | Menghubungkan kartu/elemen HTML menggunakan garis/panah SVG berbasis ukuran `getBoundingClientRect()` asli agar tidak pernah meleset. |
| **`data-visualization-master`** | Prinsip persepsi grafis (Cleveland & McGill, Tufte, Nature Methods) untuk grafik dan dashboard berkualitas publikasi. |
| **`evident-charts`** | Pembuatan grafik penjelas (*explanatory charts*) dengan pengecekan deterministik atas *overlap*, *baseline*, dan palet warna. |

### 5. Motion Physics, Animation & Audience Calibration
| Skill | Fungsi Utama |
| :--- | :--- |
| **`living-ui`** | Aturan rasa gerak (*spring & exponential follow*), satu titik fokus visual, *idle tour*, aksesibilitas keyboard, dan `prefers-reduced-motion`. |
| **`living-ui-blocks`** | Blok kode helper JS siap tempel (`loop`, `follow`, `spring`, dll.) pendamping `living-ui`. |
| **`gsap`** | Referensi *tween*, *timeline*, *stagger*, *easing*, dan performa animasi berbasis transform. |
| **`explain-for`** | Menyesuaikan kedalaman materi, kosakata, dan analogi untuk satu profil audiens spesifik (pemula, engineer, manajer, peserta workshop). |

---

## Contoh Prompt Siap Pakai

Setelah terpasang, cukup panggil AI favorit Anda di folder mana pun dengan prompt seperti:

> *"Buatkan presentasi workshop HTML satu file tentang **[Topik Anda]** menggunakan skill `interactive-workshop-deck`, `frontend-design`, dan `dom-anchored-svg-connectors`. Gunakan kanvas 1440×810 dengan zona warna berbeda tiap bab, dark/light mode, diagram alur SVG beranimasi, popup detail (`data-pop`), drawer teks siap salin, serta minimal 2 simulator interaktif (`Deck.W.*`) agar peserta bisa mencoba skenario secara langsung."*

---

## Cara Menambah Skill Baru ke Arsenal

1. Buat atau salin folder skill baru ke `.agents/skills/<nama-skill>/SKILL.md` (pastikan *frontmatter* YAML memiliki `name: <nama-skill>` yang sama persis dengan nama foldernya, serta `description`).
2. Jalankan `python install-skills.py` untuk menyebarkan skill baru tersebut ke semua AI di PC Anda.
3. Commit & push ke GitHub agar siap di-`git pull` di PC lainnya!
