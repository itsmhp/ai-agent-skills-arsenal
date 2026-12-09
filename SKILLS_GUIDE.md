# AI Agent Skills Arsenal — Master Playbook & Combo Guide

> **Panduan lengkap memilih, mengelompokkan, dan mengombinasikan (combo) 347 Agent Skills + 2 Custom Agents** di repository ini.
>
> - Cari daftar lengkap semua 347 skill per kategori? Buka [**SKILLS_CATALOG.md**](./SKILLS_CATALOG.md).
> - Cara install ke Antigravity, Claude, Codex, Kiro, Cursor, dll? Buka [**README.md**](./README.md).

---

## 1. Peta Besar Ekosistem (4 Pilar Utama, 14 Domain)

Seluruh **347 skill + 2 agent** di repo ini terbagi ke dalam **4 pilar besar**:

```mermaid
flowchart TD
    Hub["AI Agent Skills Arsenal\n347 Skills + 2 Agents"]

    Hub --> P1["PILAR 1: Visual, Presentasi & UI/UX\n91 Skills"]
    Hub --> P2["PILAR 2: Engineering, AI Agents & Riset\n58 Skills"]
    Hub --> P3["PILAR 3: Google Cloud Platform & SRE\n179 Skills"]
    Hub --> P4["PILAR 4: Ads, Analytics & Custom Agents\n19 Skills + 2 Agents"]

    P1 --> D1["1. Presentasi HTML & PPTX (18)"]
    P1 --> D2["2. UI/UX, Design System & Anti-Slop (24)"]
    P1 --> D3["3. Diagram, SVG & Data Viz (7)"]
    P1 --> D4["4. Motion, GSAP, 3D & Video (42)"]

    P2 --> D5["5. Frontend React/Next.js & Vercel (11)"]
    P2 --> D6["6. AI Agents, Genkit, LLM & MCP (34)"]
    P2 --> D7["7. Web Research & Tavily (6)"]
    P2 --> D8["8. Office Docs & Copywriting (7)"]

    P3 --> D9["9. GKE, Kubernetes & AI/TPU (49)"]
    P3 --> D10["10. Data, BigQuery, Spanner & Airflow (35)"]
    P3 --> D11["11. Compute, Cloud Run, API & CI/CD (37)"]
    P3 --> D12["12. Observability, Logging & SRE (17)"]
    P3 --> D13["13. Security, IAM, SecOps & WAF (41)"]

    P4 --> D14["14. Google Ads, AdMob & Trading (19)"]
    P4 --> AG["Custom Agents: trade-planner & 9remote (2)"]
```

---

## 2. Decision Tree: "Mau Bikin Apa? Pakai Skill Apa?"

Gunakan alur keputusan ini setiap kali memulai proyek baru agar AI langsung memakai kombinasi skill yang paling tepat:

```mermaid
flowchart TD
    Start["Mau Bikin / Kerjakan Apa?"]

    Start --> Q1["Presentasi / Slide Deck"]
    Start --> Q2["Website / Web App / UI"]
    Start --> Q3["Diagram, Grafik, 3D atau Video"]
    Start --> Q4["AI Agent, Chatbot, atau MCP Server"]
    Start --> Q5["Cloud, Kubernetes, Data & Security"]
    Start --> Q6["Riset Web, Dokumen, atau Trading"]

    Q1 --> Q1A["HTML Interaktif + Simulator\n-> interactive-workshop-deck\n+ frontend-design + living-ui"]
    Q1 --> Q1B["PowerPoint Bank BRI (.pptx)\n-> bri-powerpoint + slide-maestro + pptx"]
    Q1 --> Q1C["PowerPoint Umum / Redesign\n-> knowledge-cat-ppt-skill + guizang-ppt-skill + pptx"]

    Q2 --> Q2A["Landing Page / UI Baru\n-> frontend-design + ui-ux-pro-max + antislop-ui"]
    Q2 --> Q2B["Clone / Extract Design 1:1\n-> antislop-pixel + design-system"]
    Q2 --> Q2C["App React/Next.js + Deploy\n-> vercel-react-best-practices + shadcn + deploy-to-vercel"]

    Q3 --> Q3A["Diagram Arsitektur / Explainer\n-> visual-explainer + diagram-design\n+ dom-anchored-svg-connectors"]
    Q3 --> Q3B["Website 3D Interaktif\n-> threejs-fundamentals + threejs-react-three-fiber\n+ gsap-scrolltrigger"]
    Q3 --> Q3C["Video Explainer / Demo\n-> remotion-best-practices atau manim-video"]

    Q4 --> Q4A["App AI (Gemini / Claude / Genkit)\n-> developing-genkit-js/python + gemini-api"]
    Q4 --> Q4B["Enterprise Agent Platform\n-> agent-platform-architecture + agent-platform-deploy"]
    Q4 --> Q4C["MCP Server / Skill Baru\n-> mcp-builder atau skill-creator"]

    Q5 --> Q5A["Deploy & Scale di GKE\n-> gke-golden-path + gke-app-onboarding + gke-reliability"]
    Q5 --> Q5B["Data Warehouse & Pipeline\n-> bigquery-basics + managed-airflow-dag-authoring"]
    Q5 --> Q5C["Security, IAM & Incident\n-> iam-helper-* + secops-investigate + google-cloud-waf-security"]

    Q6 --> Q6A["Deep Research & Tabel Data\n-> tavily-research + tavily-list + doc-coauthoring"]
    Q6 --> Q6B["Dokumen Word / PDF / Excel\n-> docx / pdf / xlsx + writing-guidelines"]
    Q6 --> Q6C["Rencana Order MT5\n-> Agent trade-planner + pending-order-planner"]
```

---

## 3. Rumus Emas Meracik Combo Skill (The 4-Layer Formula)

Agar hasil AI tidak terasa generik ("AI slop") dan langsung siap produksi, biasakan mengombinasikan **3–4 lapisan skill** dalam satu prompt:

```mermaid
flowchart LR
    L1["1. CORE ENGINE\n(Arsitektur & Output Utama)\nContoh: interactive-workshop-deck,\nvercel-react-best-practices,\ngke-golden-path"]
    L2["2. CRAFT & VISUAL\n(Estetika, Struktur & Interaksi)\nContoh: frontend-design,\ndom-anchored-svg-connectors,\ngsap-timeline"]
    L3["3. DOMAIN & AUDIENS\n(Konten, Data & Bahasa)\nContoh: explain-for,\ntavily-research,\nevident-charts"]
    L4["4. GUARDRAIL & QA\n(Anti-Slop, Aksesibilitas & Test)\nContoh: antislop, antislop-ui,\nantislop-human, webapp-testing"]

    L1 --> L2 --> L3 --> L4
```

> **Tips Penting:** Jangan panggil terlalu banyak skill yang fungsinya saling bertabrakan (misalnya memanggil `bri-powerpoint` bersamaan dengan tema non-BRI dari `theme-factory`). Pilih **1 Core Engine**, **1–2 Craft/Domain**, dan **1 Guardrail/QA**.

---

## 4. 12 Resep Combo Terbaik ("Power Combos")

### Combo 1: Presentasi Workshop HTML Interaktif (Flagship Repo Ini)
**Kapan dipakai:** Membuat materi workshop, kuliah, demo produk, atau presentasi teknis dalam 1 file `.html` yang berjalan offline, rasio 16:9 (`1440×810`), mode Light/Dark, punya diagram hidup, dan mini-simulator interaktif.

```mermaid
flowchart LR
    A["1. Engine & Stage\ninteractive-workshop-deck"] --> B["2. Visual & Token\nfrontend-design\ndesign-system"]
    B --> C["3. Diagram & Chart\ndom-anchored-svg-connectors\nevident-charts"]
    C --> D["4. Motion & Bahasa\nliving-ui + living-ui-blocks\nexplain-for"]
    D --> E["5. Quality Filter\nantislop + antislop-ui"]
```

- **Core:** `interactive-workshop-deck`
- **Combo Wajib:** `frontend-design`, `dom-anchored-svg-connectors`, `living-ui`, `living-ui-blocks`
- **Opsional:** `explain-for` (menyesuaikan bahasa untuk eksekutif/pemula/engineer), `evident-charts` (grafik data), `antislop-ui` (mencegah tampilan klise).

---

### Combo 2: Presentasi PowerPoint Editable & Standar Bank BRI (`.pptx`)
**Kapan dipakai:** Membuat, merapikan, atau mendesain ulang deck PowerPoint native yang setiap teks, shape, dan grafiknya **wajib bisa diedit** (bukan gambar tempelan).

```mermaid
flowchart LR
    A["1. Narasi & Storyboard\nslide-maestro\nknowledge-cat-ppt-skill"] --> B["2. Brand & Layout\nbri-powerpoint (untuk BRI)\natau guizang-ppt-skill (umum)"]
    B --> C["3. Build Native PPTX\npptx"]
    C --> D["4. Jika Konversi\nhtml2pptx (dari HTML)\nimage-to-editable-ppt-skill (dari gambar)"]
```

- **Untuk materi Bank BRI / INF / BFLP:** **Wajib** muat `bri-powerpoint` paling pertama agar token warna, font Inter, dan aturan aksesibilitas BRI selalu jadi prioritas utama, lalu padukan dengan `slide-maestro` (struktur SCQA) dan `pptx` (ekspor objek native).
- **Untuk presentasi umum:** `knowledge-cat-ppt-skill` + `guizang-ppt-skill` (gaya editorial/Swiss) + `pptx`.

---

### Combo 3: Website / Landing Page / SaaS App Premium Anti-AI-Slop
**Kapan dipakai:** Membangun aplikasi web React/Next.js atau landing page dari nol hingga live di Vercel dengan tampilan seperti buatan desainer senior.

```mermaid
flowchart LR
    A["1. Konsep & Mockup\nfrontend-design-workflow\nhallmark / frontend-design"] --> B["2. Design System & Komponen\nui-ux-pro-max + design-system\nshadcn / astryx"]
    B --> C["3. React & Motion\nvercel-react-best-practices\nvercel-composition-patterns\ngsap-react"]
    C --> D["4. Anti-Slop & A11y\nantislop + antislop-ui\nantislop-human + antislop-layoutmobile\nantislop-copywriting"]
    D --> E["5. Test & Deploy\nwebapp-testing\ndeploy-to-vercel"]
```

- **Bonus Replikasi 1:1:** Jika punya screenshot/video referensi website yang ingin ditiru presisi pikselnya, mulai dengan `antislop-pixel` -> ekstrak `design.md` -> bangun dengan `vercel-react-best-practices` + `shadcn`.

---

### Combo 4: Diagram Arsitektur, Visual Explainer & Laporan Data
**Kapan dipakai:** Menjelaskan sistem kompleks, review kode/diff, perbandingan arsitektur, atau dashboard analitik menjadi halaman HTML visual yang langsung mudah dipahami.

```mermaid
flowchart LR
    A["1. Struktur Visual\nvisual-explainer"] --> B["2. Diagram & Vektor\ndiagram-design\ndraw-better-svg\ndom-anchored-svg-connectors"]
    B --> C["3. Grafik & Persepsi Data\ndata-visualization-master\nevident-charts"]
    C --> D["4. Kalibrasi Audiens\nexplain-for\nwriting-guidelines"]
```

- **Kenapa combo ini kuat?** `dom-anchored-svg-connectors` menjamin garis panah tidak pernah meleset dari kotaknya di semua ukuran layar, sementara `evident-charts` dan `data-visualization-master` memastikan grafik bebas distorsi sumbu/overlap label.

---

### Combo 5: Pengalaman 3D Interaktif & Animasi Scroll Sinematik
**Kapan dipakai:** Membuat portfolio interaktif, product showcase 3D di browser, atau animasi scroll yang mulus 60fps.

```mermaid
flowchart LR
    A["1. Scene & Aset 3D\nthreejs-fundamentals\nthreejs-asset-pipeline\nthreejs-loaders"] --> B["2. Visual & Shader\nthreejs-materials\nthreejs-lighting\nthreejs-postprocessing"]
    B --> C["3. Integrasi React & Interaksi\nthreejs-react-three-fiber\nthreejs-interaction\nthreejs-animation"]
    C --> D["4. Koreografi Scroll & Performa\ngsap-scrolltrigger\ngsap-performance\nthreejs-performance"]
```

- **Bonus Blender:** Jika perlu memodelkan atau mengatur scene 3D langsung di Blender sebelum diekspor ke glTF/Three.js, tambahkan `finn-x-blender-mcp` di awal pipeline lalu kompres asetnya dengan `threejs-asset-pipeline`.

---

### Combo 6: Video Explainer & Motion Graphics Terprogram
**Kapan dipakai:** Membuat video demo produk, video presentasi bernarasi, animasi matematika/algoritma, atau GIF untuk Slack tanpa software editing manual.

```mermaid
flowchart TD
    Choice["Jenis Video?"]
    Choice --> V1["Video Produk / SaaS / React\nremotion-best-practices\n+ remotion-create + remotion-markup\n+ remotion-captions + remotion-render"]
    Choice --> V2["Explainer Teknis / Grafik / Math\nmanim-video + explain-for\n+ visual-explainer"]
    Choice --> V3["GIF Pendek untuk Slack\nslack-gif-creator"]
```

---

### Combo 7: Membangun AI Agent, Aplikasi LLM & MCP Server
**Kapan dipakai:** Membuat aplikasi AI dengan Gemini/Claude/Genkit, membangun MCP server custom, atau mendeploy agen enterprise di Google Cloud Agent Platform.

```mermaid
flowchart LR
    A["1. Arsitektur & SDK\ndeveloping-genkit-python / js / go\natau gemini-api / claude-api"] --> B["2. Tool & Integrasi\nmcp-builder\ntavily-sdk"]
    B --> C["3. Enterprise Platform (Opsional)\nagent-platform-architecture\nagent-platform-rag-engine-management\nagent-platform-deploy"]
    C --> D["4. Evaluasi & Security\nagent-platform-eval-flywheel\nagent-platform-autorater-customization\ngoogle-cloud-solution-multi-agent-security"]
```

- **Ingin membuat Skill baru untuk AI Agent kamu?** Pakai combo `skill-creator` + `find-skills` + `writing-guidelines`.

---

### Combo 8: Deep Research, Market Intelligence & Dokumentasi Otomatis
**Kapan dipakai:** Riset kompetitor, mengumpulkan daftar perusahaan/produk terdeduplikasi, memantau berita berkala, lalu menyajikannya sebagai laporan profesional atau slide.

```mermaid
flowchart LR
    A["1. Pengumpulan Data Web\ntavily-research (laporan mendalam)\ntavily-list (tabel terdeduplikasi)\ntavily-entity (enrichment CSV/CRM)\ntavily-monitor (pantau berkala)"] --> B["2. Sintesis & Penulisan\ndoc-coauthoring\nwriting-guidelines\nantislop-copywriting"]
    B --> C["3. Format Output\ndocx / pdf / xlsx\natau visual-explainer\natau interactive-workshop-deck"]
```

---

### Combo 9: Infrastruktur Google Cloud & Kubernetes (GKE) Siap Produksi
**Kapan dipakai:** Membuat cluster GKE baru, onboarding aplikasi container, mengatur autoscaling, CI/CD, reliability, optimasi biaya, hingga troubleshooting pod/GPU/TPU.

```mermaid
flowchart LR
    A["1. Desain & Guardrail\ngke-golden-path\ngoogle-cloud-waf-reliability\ngcloud"] --> B["2. Provisioning & Onboarding\ngke-cluster-creation\ngke-app-onboarding\ngke-manifest-generation"]
    B --> C["3. CI/CD & Scaling\ngoogle-cicd-pipeline-design\ngoogle-cicd-terraform\ngke-workload-scaling\ngke-reliability"]
    C --> D["4. Cost & Observability\ngke-cost-optimization\ngke-observability\ngoogle-cloud-slo-alert-configuration"]
    D --> E["5. Saat Insiden\ngke-workload-troubleshooting\ngke-ai-troubleshooting-*"]
```

---

### Combo 10: Data Engineering, BigQuery Analytics & Apache Airflow
**Kapan dipakai:** Migrasi database ke BigQuery, membuat DAG Airflow, optimasi query, lineage tracking, dan analisis AI/ML di atas data warehouse.

```mermaid
flowchart LR
    A["1. Ingest & Migrasi\nbigquery-migration-*\ndbt-sf-to-bq-translator\ngoogle-cloud-storage-basics"] --> B["2. Orkestrasi Pipeline\nmanaged-airflow-dag-authoring\nmanaged-airflow-recommendations"]
    B --> C["3. Warehouse, Lineage & AI\nbigquery-basics + bigquery-bigframes\nbigquery-optimization + bigquery-ai-ml\ndatalineage-bigquery-asset-impact-analysis"]
    C --> D["4. Operasional Database\nspanner-basics / alloydb-basics\ncloud-sql-basics"]
```

---

### Combo 11: Cloud Security, IAM Audit & SecOps Incident Response
**Kapan dipakai:** Audit hak akses IAM, pengerasan keamanan (hardening), kepatuhan regulasi, hingga investigasi & hunting ancaman keamanan.

```mermaid
flowchart LR
    A["1. Pencegahan & Policy\niam-helper-for-policy-management\niam-helper-for-policy-simulator\ngoogle-cloud-waf-security\nassured-workloads-basics"] --> B["2. Deteksi & Proteksi\ncloud-armor-crs-rule-upgrader\nsecops-detection-engineering\ndetection-engineering-coverage-evaluation"]
    B --> C["3. Triage & Investigasi\ngoogle-cloud-scc-query\nsecops-triage\nsecops-investigate\nsecops-hunt"]
    C --> D["4. Remediasi\ngoogle-cloud-scc-remediation\niam-helper-for-troubleshooting"]
```

---

### Combo 12: Trading Plan MetaTrader 5 (Custom Agent + Skill)
**Kapan dipakai:** Menyusun rencana order pending MT5 (`buy limit`, `sell limit`, `buy stop`, `sell stop`) secara disiplin berdasarkan struktur harga nyata dan validasi parameter simbol.

```mermaid
flowchart LR
    A["Custom Agent\ntrade-planner.yaml\n(Aturan ketat: wajib ambil data\nlive MT5 & larangan eksekusi\ntanpa instruksi eksplisit)"] --> B["Core Skill\npending-order-planner\n(Matriks pemilihan order,\natura SL/TP/RR, cap risiko,\nchecklist validasi)"]
    B --> C["Output Terstruktur\nRencana Order Pending Valid\n(Bukan sinyal/janji profit)"]
```

---

## 5. Matriks Sinergi Skill (Quick Combo Cheat Sheet)

| Jika Kamu Pakai Skill Ini... | Wajib / Sangat Bagus Di-combo Dengan... | Hindari / Catatan Penting |
| :--- | :--- | :--- |
| `interactive-workshop-deck` | `frontend-design`, `dom-anchored-svg-connectors`, `living-ui`, `explain-for` | Jangan campur dengan `pptx` kalau targetnya murni HTML interaktif. |
| `bri-powerpoint` | `slide-maestro`, `pptx`, `guizang-ppt-skill` (layout only) | **Aturan wajib:** Palette & font Inter BRI selalu menang atas tema lain. |
| `frontend-design` | `ui-ux-pro-max`, `antislop`, `antislop-ui`, `antislop-human` | Tambahkan `antislop-layoutmobile` jika harus responsif di HP. |
| `antislop` | `antislop-ui`, `antislop-copywriting`, `antislop-code`, `antislop-human` | `antislop` adalah core filter; muat sub-skill sesuai jenis kerja (UI/teks/kode). |
| `visual-explainer` | `diagram-design`, `dom-anchored-svg-connectors`, `evident-charts` | Ideal untuk mengubah dokumen panjang/PR diff jadi halaman visual. |
| `living-ui` | `living-ui-blocks`, `interactive-workshop-deck` | `living-ui` netral warna/gaya — pasangkan dengan `frontend-design`. |
| `gsap-react` | `gsap-timeline`, `gsap-scrolltrigger`, `gsap-performance` | Untuk Vue/Svelte ganti `gsap-react` dengan `gsap-frameworks`. |
| `threejs-fundamentals` | `threejs-materials`, `threejs-lighting`, `threejs-performance` | Jika pakai React, selalu tambahkan `threejs-react-three-fiber`. |
| `remotion-best-practices` | `remotion-create`, `remotion-markup`, `remotion-render` | `remotion-best-practices` adalah router utama ekosistem Remotion. |
| `vercel-react-best-practices` | `vercel-composition-patterns`, `shadcn`, `webapp-testing`, `deploy-to-vercel` | Jalankan `webapp-testing` sebelum `deploy-to-vercel`. |
| `developing-genkit-python` / `js` | `gemini-api`, `mcp-builder`, `cloud-run-basics` | Pilih hanya 1 bahasa SDK (`js`, `python`, `go`, atau `dart`). |
| `tavily-research` | `tavily-search`, `doc-coauthoring`, `visual-explainer` | Untuk data tabel terdeduplikasi pakai `tavily-list`. |
| `gke-cluster-creation` | `gke-golden-path`, `gke-reliability`, `gke-cost-optimization`, `gcloud` | Selalu sertakan `gcloud` untuk validasi safety flag CLI. |
| `bigquery-basics` | `bigquery-optimization`, `datalineage-summary`, `managed-airflow-dag-authoring` | Untuk Python DataFrame pakai `bigquery-bigframes`. |
| `pending-order-planner` | Agent `.agents/agents/trade-planner.yaml` | Wajib menggunakan data live chart & symbol spec MT5. |

---

## 6. Panduan Custom Agents di Repo Ini

| Agent | File | Cara Kerja |
| :--- | :--- | :--- |
| **Trade Planner** | [`.agents/agents/trade-planner.yaml`](./.agents/agents/trade-planner.yaml) | Mengikat agent ke skill `pending-order-planner` dengan guardrail ketat: wajib memanggil `get_workspace_info`, `get_chart_history`, dan `get_marketwatch_symbols` di sesi yang sama, serta melarang pengiriman/perubahan order tanpa instruksi eksplisit user. |
| **9Remote Kiro Hooks** | [`.kiro/agents/9remote.json`](./.kiro/agents/9remote.json) | Menambahkan lifecycle hooks (`UserPromptSubmit`, `PostToolUse`, `preToolUse`, `stop`) di Kiro CLI untuk mengirim notifikasi status (`working`, `blocked`, `done`) ke server lokal 9Remote (`localhost:2208`). |

---

## 7. Template Prompt Siap Pakai

Salin dan sesuaikan template berikut di Antigravity, Claude Code, Codex, atau Kiro:

### A. Presentasi Workshop HTML Interaktif
> *"Buatkan presentasi workshop HTML single-file interaktif tentang **[Topik]** menggunakan combo `interactive-workshop-deck`, `frontend-design`, `dom-anchored-svg-connectors`, `living-ui`, dan `antislop-ui`. Sertakan stage 1440×810, Light/Dark mode, diagram arsitektur SVG yang terhubung otomatis ke DOM, dan minimal 2 mini-simulator interaktif."*

### B. Slide PowerPoint Bank BRI Editable
> *"Buatkan deck PowerPoint editable (`.pptx`) tentang **[Topik]** menggunakan combo `bri-powerpoint`, `slide-maestro`, dan `pptx`. Pastikan 100% mengikuti BRI DS v5 (font Inter, warna resmi BRI), struktur cerita SCQA, dan seluruh teks/shape/chart berupa objek native yang bisa diedit."*

### C. Web App / Landing Page Anti-AI-Slop
> *"Bangun landing page / web app **[Nama Produk]** dengan Next.js + Tailwind menggunakan combo `frontend-design`, `ui-ux-pro-max`, `vercel-react-best-practices`, `antislop`, `antislop-ui`, `antislop-human`, dan `antislop-copywriting`. Verifikasi tampilan dan interaksinya dengan `webapp-testing` sebelum siap deploy via `deploy-to-vercel`."*

### D. Riset Mendalam -> Visual Explainer
> *"Lakukan riset mendalam tentang **[Topik/Kompetitor]** menggunakan `tavily-research` dan `tavily-list`, lalu ubah hasil temuan dan tabel perbandingannya menjadi halaman visual interaktif menggunakan `visual-explainer` dan `evident-charts`."*

### E. Arsitektur & Deployment Google Cloud (GKE)
> *"Rancang dan siapkan konfigurasi produksi untuk layanan **[Nama Layanan]** di GKE menggunakan combo `gke-golden-path`, `gke-app-onboarding`, `gke-reliability`, `gke-cost-optimization`, `google-cloud-slo-alert-configuration`, dan `gcloud`."*
