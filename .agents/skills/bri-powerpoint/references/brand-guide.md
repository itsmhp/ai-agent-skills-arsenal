# BRI Presentation Brand Guide

## Source and Scope

[../assets/bri-design-tokens.json](../assets/bri-design-tokens.json) derives from BRI DS v5 exports (`SC`, `SLATE`, `buildCSS`). The HTML is not bundled; geometry and point sizes are presentation adaptations, not pixel conversions.

Use [../SKILL.md](../SKILL.md) for modes/research, [powerpoint-workflow.md](powerpoint-workflow.md) for preservation, and generated [slide-catalog.md](slide-catalog.md) for starter identities. Brand defaults do not authorize faithful-deck rebranding.

## Fonts and Readiness

| Function | Font | Native identification |
| --- | --- | --- |
| Titles, subheads, numeric emphasis | Inter SemiBold | Native title or `BRI_TEXT_STYLE=heading`; body-role names alone do not qualify. |
| Body, labels, references, furniture | Inter | Regular; retain authorized emphasis. |
| Native table header | Inter SemiBold, 16 pt | First-row header semantics; body cells remain Inter, 16 pt. |

`Preflight` checks installed families and PowerPoint registration, not rendering or Excel. No font-install, fallback, or private-registration switch exists; do not install fonts or substitute families. Faithful edits retain source formatting and report conflicts. Verify rendering before fit claims.

## Palette and Local Surfaces

Use six-digit RGB without `#` in JSON and PowerShell color arguments.

| Token | Value | Application |
| --- | --- | --- |
| `brand.blue` | `00529C` | Light-surface accent. |
| `brand.orange` | `F37021` | Accent, not automatic small-text ink or white-text backing. |
| `brand.orange_text`, `brand.orange_dark` | `8E380E`, `BF5118` | Darker orange text/accent candidates. |
| `light.background`, `light.card` | `FFFFFF` | All rich content canvases and repeated-item surfaces. |
| `light.surface` | `F0F4F8` | Secondary semantic surfaces only. |
| `light.text`, `light.secondary` | `0D1F35`, `4D6880` | Primary and secondary text. |
| `light.muted`, `light.border` | `8FA5BE`, `D0D9E5` | Quiet details; not assumed readable text or sufficient boundaries. |
| `dark.background`, `dark.deepest` | `091525`, `060D1A` | Cover/section/closing and deepest supporting surface. |
| `dark.surface` | `0D1E38` | Dark semantic blocks. |
| `dark.alternate`, `dark.elevated` | `152B4E`, `1B3860` | Supporting surfaces, not alternate content canvases. |
| `dark.text`, `dark.secondary` | `EAF2FC`, `7AAED8` | Primary and secondary text on dark surfaces. |
| `dark.muted`, `dark.border` | `4A6880`, `274E80` | Quiet details, subject to local contrast checks. |
| `dark.accent`, `dark.orange` | `78ADE8`, `FFB16E` | Dark-surface accent foregrounds. |

Select ink against its local block: dark panels need dark-surface foregrounds, white panels need light-surface foregrounds. Content backgrounds never alternate by pattern.

| Semantic meaning | Text | Light fill |
| --- | --- | --- |
| Success | `065D46` | `ECFDF6` |
| Warning | `8C4204` | `FFFBEB` |
| Error | `8D0D0D` | `FFF1F1` |
| Information | `002C57` | `EBF4FF` |

Pair status colors with words/symbols. Five-color chart palettes: light `00529C / BF5118 / 097970 / 4338CA / B01010`; dark `78ADE8 / FFB16E / 5DE4DF / A5B4FC / FFA3A3`. Native content uses the light palette; color membership does not prove series distinguishability.

## Contrast Checks

Targets: text `4.5:1`, informative non-text `3:1`. Use linearized sRGB `(lighter + 0.05) / (darker + 0.05)` after fills, transparency, and Office brightness transforms. Unknown backing stays `manual_review`.

Footer ink `4D6880` on `FFFFFF` and `7AAED8` on `091525`, including checked native brightness variants, meets `4.5:1`; remeasure changed surfaces. Muted tokens and white-on-orange are not automatic readable combinations.

Read-only [../scripts/validate-brand.py](../scripts/validate-brand.py) checks resolvable text, not WCAG conformance, non-text contrast, or reading order. Inspect native accessibility and renders; keep logo artwork unchanged.

## Geometry and Type Sizes

Starter: `960 x 540 pt`, `48 pt` margins, body `x=48, y=170, w=864, h=280 pt`. Architecture coordinates are body-relative; repair coordinates absolute. Faithful geometry remains unchanged.

| Slide use | Three-size set | Behavior |
| --- | --- | --- |
| Cover, section, closing | `66 / 24 / 12 pt` | Native title, subtitle, furniture. |
| Normal content | `40 / 20 / 12 pt` | Title, body, furniture. |
| Tables and native charts | `40 / 16 / 12 pt` | Table headers/body and chart axes/legend/data labels are 16. |
| Configurable reference body | `40 / 16 / 12 pt` | Explicit `reference: true`, not an overflow fallback. |
| Statistics and statements | `40 / 20 / 12 pt` | Fixed hierarchy, including when `reference` is set; no 66-point body metrics. |

Ladder: `66, 40, 32, 24, 20, 16, 14, 12, 10, 8 pt`; maximum three visible sizes including furniture/tables/charts. No shrinking to fit. [rich-layout-patterns.md](rich-layout-patterns.md) defines capacity; valid counts still need native measurement.

## Native Semantics and Artwork

Keep unique populated native titles; `action_title`/`closing_message` describe their purpose, not extra map fields. Preserve date/footer/number/subtitle fields; faithful/repair allow existing blank dates/subtitles. Content never creates a subtitle; `Finalize` deletes nothing.

Protect existing `source_note` furniture and layout-owned artwork/footers. Keep provenance in notes. The [../assets/asset-manifest.json](../assets/asset-manifest.json) records monogram usage and dark/blue backing. Blank or allowlisted protected objects cannot be deleted.

## Visual Judgment

Use whitespace, direct labels, editable evidence, and informative alt text. Avoid decorative stripes, glows, icon badges, and card grids. Native reading order needs inspection, not HTML ARIA. Schema/fit success is not visual acceptance.
