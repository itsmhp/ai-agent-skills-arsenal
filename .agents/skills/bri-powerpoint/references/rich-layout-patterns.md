# Rich Layout Patterns

## Semantic Selection

For `brand-safe-rich`, read [brand-guide.md](brand-guide.md) and [../assets/bri-design-tokens.json](../assets/bri-design-tokens.json). Select by primary intent, not input format; trend data in rows still selects `trend`. Stop at the first match. Optional `pattern` must agree. Invalid data, mismatches, or capacity excess fail; split/reframe without shrinking.

## Ordered Contract

Keys below belong to `body`. Limits include all intended information; do not discard excess data before validation.

| Order | Exact `intent` | Pattern | Primary purpose and body contract |
| --- | --- | --- | --- |
| 1 | `table` | `brand_table` | Exact multi-field lookup/comparison. `columns[]`, `rows[][]`; at most 6 columns and 8 body rows. |
| 2 | `trend` | `native_line` | Numeric trend on an ordered axis. `categories[]` at most 12; `series[]` at most 3, each `{name, values[]}`. |
| 3 | `ranking` | `native_bar` | Numeric comparison/ranking of categories. `categories[]` at most 8; `series[]` at most 3, each `{name, values[]}`. |
| 4 | `composition` | `native_stack` | Verified parts of one whole. `categories[]` at most 8; `series[]` at most 5, each `{name, values[]}`; required nonblank `total_meaning` explains the total. Nonnegative values and positive total for every category. |
| 5 | `metrics` | `stat_row` | Independent evidenced headline metrics. `items[]` at most 3, each `{value, label, detail}`. |
| 6 | `process` | `process_flow` | Ordered steps or stages. `steps[]` containing 3 through 6 `{title, detail}` objects. |
| 7 | `relationships` | `architecture` | Dependency, hierarchy, or ownership. At most 8 `nodes[]` containing `{id, label, x, y, w, h}`; `edges[]` containing `{from, to}`. |
| 8 | `sides` | `comparison_spread` | Balanced conceptual comparison. Exactly 2 `sides[]`, each `{title, points[]}` with at most 3 points. |
| 9 | `evidence` | `photo_evidence` | An actual object, place, or process best inspected in an image. `{path, alt, provenance, caption}`. |
| 10 | `takeaway` | `statement` | One decisive takeaway or question. `{text, detail}`. |
| 11 | `ideas` | `editorial_columns` | Parallel ideas not covered above. `items[]` containing 2 or 3 `{title, text}` objects. |

Require nonempty labels and arrays, finite chart values, and one value per category per series. Preserve units/order; no invented percentages or silent aggregation.

## Pattern Guidance

### Tables and Charts

`brand_table`: editable cells, first-row semantics, transparent fills, quiet rules. Headers are **Inter SemiBold 16 pt**, body **Inter 16 pt**. Rows match `columns`; the cap excludes headers. Title 40 and furniture 12 give `40/16/12` regardless of `reference`.

Charts use Inter 16-point axes/legends and bar/stack labels, native slide title 40, footer/source 12, and no internal title. ChartData requires Excel and a visible owned PowerPoint window. Verify edits in the saved series cache. `native_line` preserves ordered categories; `native_bar` uses a zero baseline. Do not change order/units without evidence.

`native_stack` requires `total_meaning` explaining compatible, non-overlapping parts in one unit. Every category sum must be positive; negative parts/all-zero totals fail. Raw values undergo **no normalization**. Unrelated counts are not parts; do not alter data to pass. Labels, color distinction, and reading order need manual review.

### Metrics and Relationships

`stat_row` requires units/evidence in `value/label/detail`; numbers/title use 40, labels/details 20, furniture 12. No 66-point body metrics.

`process_flow` names actions, conditions, and outputs; connectors express sequence, not invented timing.

`architecture` needs unique node IDs and valid edge endpoints. Coordinates are **body-relative points** within `864 x 280`, origin `48,170`, added once. Require positive `w/h`, nonnegative `x/y`, and in-bounds nodes. Node IDs are not PowerPoint IDs. Inspect crossings/labels; keep private topology local.

### Comparisons and Evidence

`comparison_spread` uses aligned criteria for two conceptual sides. Numeric ranking belongs to `native_bar`; exact lookup belongs to `brand_table`.

`photo_evidence` resolves `path` relative to the map. Require local media, accurate `alt`, rights/provenance, and informative caption. Preserve aspect ratio and an inspectable subject. Missing media/rights block use; keep URLs/access dates in notes. Inspect image contrast and alt text manually.

`statement` presents one takeaway/question and short detail at the fixed `40/20/12` hierarchy. `editorial_columns` presents two or three unframed parallel ideas with clear reading order, not a fallback for overflowing earlier patterns.

Slide-level `reference: true` selects configurable body text at 16 instead of 20. Tables/charts already use 16; statement/statistics stay fixed. Subheads use Inter SemiBold and `BRI_TEXT_STYLE=heading`; do not add a fourth size or mislabel body text.

## Example Bodies

Synthetic `composition` body, paired with a takeaway title, source note, and narration:

```json
{
  "categories": ["A", "B"],
  "series": [
    {"name": "Complete", "values": [6, 8]},
    {"name": "Queued", "values": [4, 2]}
  ],
  "total_meaning": "Complete and queued partition the same synthetic items; each category totals 10 items."
}
```

Synthetic `relationships` body with points relative to the body origin:

```json
{
  "nodes": [
    {"id": "request", "label": "Request", "x": 0, "y": 80, "w": 240, "h": 80},
    {"id": "review", "label": "Review", "x": 312, "y": 80, "w": 240, "h": 80},
    {"id": "result", "label": "Result", "x": 624, "y": 80, "w": 240, "h": 80}
  ],
  "edges": [{"from": "request", "to": "review"}, {"from": "review", "to": "result"}]
}
```

If these labels describe ordered actions instead of dependencies, select `process_flow` and provide `steps`.

## Rhythm and Density

Content declares `sparse`, `normal`, or `dense`. No third identical pattern or dense slide consecutively; non-content beats reset counters. Reorder with authorization or add meaningful synthesis, not empty sections, false density labels, or wrong intents.

## Capacity and Review

Capacity is not fit: one cell can overflow. Reframe with authorization, then repeat validation, `CheckFit`, and renders; never truncate or silently select reference sizing.

Explain evidence in `visual_intent`; retain narration/provenance and protected `source_note`. Preview representative slides before expansion and inspect every render. See [powerpoint-workflow.md](powerpoint-workflow.md).
