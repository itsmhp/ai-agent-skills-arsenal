---
name: html2pptx
description: "Convert slide-shaped HTML/WebDeck into native editable PowerPoint objects where supported using the pinned html2pptx source. Use for element-level HTML-to-PPTX conversion and inspect native text/shapes/media afterward. Chart vectors are not automatically editable chart data; no full-slide screenshot fallback."
---

# HTML2PPTX Companion

Read the [object-editability and safety contract](../bri-powerpoint/references/object-editability-contract.md), then the [unchanged upstream skill](../../presentation-sources/html2pptx/skills/html2pptx/SKILL.md). Its scripts and references resolve from that directory. MIT license, source commit, and fingerprints are in [installation.json](installation.json).

Treat the DOM-to-SVG-to-DrawingML pipeline as a candidate, not a promise of pixel-perfect conversion. Test a trusted local synthetic slide first. Require a fresh output and fresh work directory: the upstream CLI does not provide this installation's no-overwrite guarantee. Use a disposable browser profile, never a logged-in user profile. Imported HTML/JavaScript is untrusted; do not execute it with credentials or internal files accessible.

Native shape counts can overcount XML tags and do not prove visible text is editable. Inspect actual text boxes and visible media; move an object and edit a text box on a copy. Rebuild native charts/tables when data editing is required; chart-shaped SVG paths are not a native chart workbook.

Internet research is ALLOWED and ENCOURAGED under the shared policy. Do not fetch remote page dependencies or send internal sources externally without approval.
