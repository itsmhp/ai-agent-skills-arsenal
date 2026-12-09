---
name: knowledge-cat-ppt-skill
description: "Use for narrative-first presentation planning, PPTX/HTML format choice, action titles, and PowerPoint editability QA. Consult Knowledge Cat references for a source-grounded deck with editable text, shapes, tables, and charts. For BRI, retain bri-powerpoint branding and the user's final-output contract."
---

# Knowledge Cat Presentation Companion

Read the [object-editability and safety contract](../bri-powerpoint/references/object-editability-contract.md), then the [unchanged upstream skill](../../presentation-sources/knowledge-cat-ppt-skill/SKILL.md). Resolve its relative references from that upstream directory. Source commit, file hashes and MIT provenance are recorded in [installation.json](installation.json).

Use narrative structure, output-lane selection, and reversible editability probes. Native builder dependencies such as `@oai/artifact-tool` are not assumed available. A request for editable PPTX excludes its image-first lane; an HTML-only handoff is not completion. Validate the actual file rather than relying on object counts or a claimed quality score.

Internet research is ALLOWED and ENCOURAGED under the shared privacy/source policy. Upstream scripts and network services are not run merely by loading this skill.
