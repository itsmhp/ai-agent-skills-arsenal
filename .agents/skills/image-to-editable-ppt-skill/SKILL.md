---
name: image-to-editable-ppt-skill
description: "Use image-to-editable-ppt references for reconstructing slide images as separate native text, shapes, and movable visual assets. Preserve factual content and object boundaries; a source screenshot with hidden editable text on top is not acceptable. Remote OCR/image-edit backends require explicit approval."
---

# Image to Editable PPT Companion

Read the [object-editability and safety contract](../bri-powerpoint/references/object-editability-contract.md), then the [unchanged upstream skill](../../presentation-sources/image-to-editable-ppt-skill/skills/image-to-editable-ppt/SKILL.md). Original skill name: `image-to-editable-ppt`. CLI and relative references remain in that source tree; commit/MIT provenance are in [installation.json](installation.json).

Use the background/foreground/native-object decomposition and completeness checks. This installation does NOT authorize upstream claims of implicit consent for OCR or image-generation backends. Do not read Codex OAuth material, tokens, browser profiles, or call PaddleOCR/OpenAI-compatible services for internal BRI content without explicit approval. The `editppt` CLI and backend setup are not auto-installed.

Prefer native construction from available source text/data over OCR reconstruction of a deck we already own in editable form. Each separate photo/icon is a movable media object; visible text and meaningful simple geometry stay native. No full-page image with duplicate or invisible text overlay.

Internet research is ALLOWED and ENCOURAGED for public official sources and licensed assets under the shared policy.
