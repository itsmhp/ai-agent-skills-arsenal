# PowerPoint Workflow

## Preconditions

Load sibling [pptx skill](../../pptx/SKILL.md) and [brand-guide.md](brand-guide.md). Resolve paths explicitly; require desktop PowerPoint, installed Inter SemiBold/Inter, readable assets, and fresh outputs. No font installation/fallback.

`Preflight` checks registration/fonts, not rendering or Excel. ChartData needs Excel and a visible owned PowerPoint window, created without closing user documents. Native failures block success, not authorize rasterized charts.

## CLI Contract

The implemented [../scripts/deck-tools.ps1](../scripts/deck-tools.ps1) dispatches to [../scripts/Bri.PowerPoint.psm1](../scripts/Bri.PowerPoint.psm1). Use these exact actions and parameters:

| Action | Parameters | Behavior |
| --- | --- | --- |
| `Preflight` | Optional `-OutputPath` report | Check registered PowerPoint and fonts; no user-deck mutation. |
| `CreateTemplate` | `-OutputPath`, `-LogoPath` | Author a new internal `.potx` using an existing traceable logo. |
| `Seed` | `-MapPath`, `-OutputPath`; optional `-InputPath` | Build from the default starter or a supplied template. |
| `Inspect` | `-InputPath`; optional `-OutputPath` report | Return designs/layouts, native IDs, placeholder types, geometry, text, chart/table presence. |
| `Populate` | `-InputPath`, `-OutputPath`, `-ChangesPath` | Apply `strict-faithful` run-level replacements. |
| `Polish` | `-InputPath`, `-OutputPath`, `-ChangesPath` | Apply explicit `repair` operations. |
| `Finalize` | `-InputPath`, `-OutputPath` | Check required fields and save without deletion. |
| `CheckFit` | `-InputPath`; optional `-OutputPath` report | Measure native text and table-cell bounds. |
| `Render` | `-InputPath`, `-RenderDirectory`; optional `-OutputPath` report | Export 1920 x 1080 PNGs and `deck.pdf` to a new directory. |

Report output is JSON; deck output and input must differ. Existing destinations are refused. There are no `-Force`, layout-index, auto-shrink, font-registration, or PDF-path aliases.

Examples use the skill root as working directory, existing input fixtures, and fresh outputs. Select the authorized mode; these are not a batch to apply to one source.

```powershell
& .\scripts\deck-tools.ps1 -Action Preflight
& .\scripts\deck-tools.ps1 -Action Inspect -InputPath .\work\source.pptx -OutputPath .\work\source-inspection.json
& .\scripts\deck-tools.ps1 -Action Seed -MapPath .\work\map.json -OutputPath .\work\seeded-new.pptx
& .\scripts\deck-tools.ps1 -Action Populate -InputPath .\work\source.pptx -OutputPath .\work\faithful-new.pptx -ChangesPath .\work\faithful-changes.json
& .\scripts\deck-tools.ps1 -Action Polish -InputPath .\work\source.pptx -OutputPath .\work\repaired-new.pptx -ChangesPath .\work\repair-changes.json
& .\scripts\deck-tools.ps1 -Action Finalize -InputPath .\work\seeded-new.pptx -OutputPath .\work\final-new.pptx
& .\scripts\deck-tools.ps1 -Action CheckFit -InputPath .\work\final-new.pptx -OutputPath .\work\fit-new.json
& .\scripts\deck-tools.ps1 -Action Render -InputPath .\work\final-new.pptx -RenderDirectory .\work\render-new
```

## Inspection and Layout Selection

Default [../assets/BRI_Internal_DS_v5.potx](../assets/BRI_Internal_DS_v5.potx) layouts: `BRI_Cover_Dark`, `BRI_Section_Dark`, `BRI_Content_Light`, `BRI_Closing_Dark`. Generated [slide-catalog.md](slide-catalog.md) records inspection; flag it if absent. [../assets/asset-manifest.json](../assets/asset-manifest.json) records provenance.

Optional slide `layout` uses the exact inspected name, unique across **all designs**. Duplicate names fail; no design qualifier/index exists. Custom layouts need compatible native fields; Seed still uses the fixed BRI grid, not arbitrary faithful geometry.

Edit selectors are `Slides[].Id` (native `SlideID`) and `Shapes[].Id`, not positions, map/node IDs, names, or OOXML `idx`. Enumerate **all `Shapes` with `Type = 14`** and inspect `PlaceholderFormat.Type`; `Shapes.Placeholders` can omit date fields. Native types: title `1`/centered `3`, subtitle `4`, number `13`, footer `15`, date `16`.

Seed fills native title, `dt`, footer/classification, `sldNum`, and non-content subtitle. Missing slide fields are materialized from an unambiguous matching layout field. Content never creates a subtitle; logos stay layout-owned. Map `title` serves `action_title`/`closing_message`, without extra keys.

## Rich Map

Require `mode: brand-safe-rich`, nonblank sourced/labeled-draft `date`, appropriate `classification`, and 1 through 100 ordered `slides` with unique string IDs. Do not invent dates or formal classifications.

| Slide field | Contract |
| --- | --- |
| `id`, `title`, `notes` | Nonblank strings on every slide; notes contain narration/provenance. Titles must remain meaningful and unique. |
| `role` | Exactly `cover`, `section`, `content`, or `closing`. |
| `layout` | Optional exact, unambiguous layout name; otherwise use the role's token default. |
| `subtitle` | Required nonblank context for new non-content slides. |
| `source_note`, `visual_intent` | Required nonblank content strings: brief source and explanation of the visual's purpose. |
| `intent`, `body` | Content-only selection and schema in [rich-layout-patterns.md](rich-layout-patterns.md). Composition requires `body.total_meaning` and positive category totals, without normalization. |
| `pattern` | Optional; must equal the intent-selected pattern. |
| `density` | Required for content: `sparse`, `normal`, or `dense`. |
| `reference` | Optional boolean; `true` selects 16-point configurable body text. Tables/charts already use 16; statement/statistics retain their fixed hierarchy. |

This single-slide synthetic example is a complete map shape. Replace the date marker before use:

```json
{
  "mode": "brand-safe-rich",
  "date": "Tanggal draft: <actual creation date>",
  "classification": "Internal",
  "slides": [
    {
      "id": "process", "role": "content", "layout": "BRI_Content_Light",
      "title": "Periksa masukan sebelum memvalidasi hasil",
      "source_note": "Sumber: skenario sintetis",
      "notes": "Jelaskan setiap langkah dan keluaran contoh; tidak ada data internal.",
      "intent": "process", "pattern": "process_flow", "density": "normal", "reference": true,
      "visual_intent": "Connect three meaningful stages in order.",
      "body": {"steps": [
        {"title": "Terima", "detail": "Catat masukan contoh"},
        {"title": "Periksa", "detail": "Cocokkan kriteria contoh"},
        {"title": "Validasi", "detail": "Tinjau keluaran contoh"}
      ]}
    }
  ]
}
```

Image paths are relative to the map. Pattern capacity and sequence checks precede construction; native fit can still fail afterward. Keep all data and request splitting/reframing instead of shrinking or changing intent.

## Faithful Changes

`Populate` accepts this JSON. Replace illustrative IDs with real inspected IDs:

```json
{
  "mode": "strict-faithful",
  "edits": [
    {"slide_id": 301, "shape_id": 17, "find": "Draft contoh", "replace": "Ulasan contoh"}
  ]
}
```

`find` must match exactly once inside one existing run of the named shape. Zero/duplicate matches or text spanning runs are conflicts. Replace only those characters, preserving run/paragraph/frame formatting, other shapes, chart/table data, media, notes, animations, layouts, and slide order. Do not use whole-frame setters, reset margins/AutoSize, or restyle with `Set-BriText`. Overflow blocks success without shrinking or repositioning.

## Repair Changes

`Polish` accepts exactly four operations. Again, substitute real IDs and authorized absolute point geometry:

```json
{
  "mode": "repair",
  "edits": [
    {"slide_id": 301, "shape_id": 21, "operation": "set_text_color", "color": "0D1F35"},
    {"slide_id": 301, "shape_id": 22, "operation": "set_geometry", "x": 48, "y": 210, "w": 360, "h": 72},
    {"slide_id": 302, "shape_id": 24, "operation": "set_fill", "color": "F0F4F8"},
    {"slide_id": 302, "shape_id": 29, "operation": "delete_shape"}
  ],
  "allow_delete_shape_ids": ["302:29"]
}
```

Colors are six-digit `RRGGBB`; geometry requires all `x/y/w/h`, nonnegative position, positive dimensions, and bounds within the slide. There are no wildcard operations or implicit run/slide cleanup.

Deletion needs an explicit `delete_shape` edit, an exact `slideID:shapeID` allowlist entry, and an unprotected original target. Clearing text/tags cannot remove baseline protection. Native title/date/footer/number/subtitle, existing `source_note`, and logo/artwork remain protected, even blank or allowlisted. Protected deletions stay **0**. Inspect repaired property values and rerun diagnosis; do not infer new targets from blank shapes or stale IDs.

## Native Lifecycle

```mermaid
flowchart LR
  Inspect[Inspect immutable input] --> Backup[Backup and source hash]
  Backup --> Own[Open owned copy]
  Own --> Edit[Apply authorized changes]
  Edit --> Fields[Mode-specific field and fit checks]
  Fields --> Save[Save new output and reopen]
  Save --> Check[Independent preservation, fit, renders]
  Check --> Review[Manual accessibility and visual inspection]
```

Existing-deck operations create an automatic byte-preserving backup: output name plus `.source-backup` and source extension. They hash the source, edit owned copies, save/reopen fresh outputs, and return `.change-report.json`. Native snapshots need independent OOXML comparison.

`Populate`/`Polish` retain pre-existing blank date/subtitle fields; titles remain unique/populated. New maps require nonblank required content. `Finalize` checks stricter populated fields, deletes nothing, and never fills blanks. Do not append it automatically to intentional-blank faithful/repair outputs.

A mutex serializes native calls. Close only owned presentations/workbooks; never save/close user documents, kill Office, or quit with user presentations. Preserve original failures during cleanup. Supplied decks get no broad cleanup or mandatory conversion; compatibility recovery needs authorization and preservation review.

The bundled [OfficeMessageFilter.cs](../scripts/OfficeMessageFilter.cs) handles STA `SERVERCALL_RETRYLATER` through COM for at most eight seconds, then stops. It does not retry permanent rejection, click dialogs, force-close data grids, or change Office security settings. It restores the previous filter on the same thread. If another chart editor is open, request that its owner finish editing; do not close user work to force a test through. A toolkit-owned failed document can be cleaned up only after matching its known identity, not merely its process name. References: [Office threading](https://learn.microsoft.com/en-us/visualstudio/vsto/threading-support-in-office) and [RetryRejectedCall](https://learn.microsoft.com/en-us/windows/win32/api/objidl/nf-objidl-imessagefilter-retryrejectedcall), accessed 2026-09-15.

## Validation

Read-only [../scripts/validate-brand.py](../scripts/validate-brand.py) has this CLI:

```text
scripts/validate-brand.py DECK --output QA.json [--baseline SOURCE --changes changes.json] [--template]
```

Use configured Python and a new JSON output. `--template` checks the starter; preservation uses `--baseline` and the **same changes JSON** as Populate/Polish: exact `find/replace`, four repair operations, and allowlisted deletion.

Preservation compares shape/run XML, protected originals, notes, payload hashes, slide order, designs, sections, and timing, not exact ZIP bytes/rendered fidelity. Verify repair values in after-inspection: allowances constrain property scope, not every intended value. Investigate Office normalization instead of ignoring differences.

Read `errors`, `manual_review`, and preservation separately. Exit zero means no errors, not completed manual review. Static checks include effective text colors/sizes, heading tags, and simple table headers. Logos/images/charts, complex surfaces/groups, reading order, and non-text contrast remain manual. This **does not certify WCAG**.

Run generic package validation separately with `--original` for template-derived decks. `CheckFit` measures text/table bounds; charts/groups, rotation, and non-left-aligned table cases remain manual. Inspect every native render for clipping, contrast, furniture, assets, and hierarchy.

## Standalone Verification

The implementation was exercised with a 14-slide synthetic deck spanning all eleven body patterns. Two full native runs passed 21 checks each, including editable chart workbook/cache changes, backups, faithful edits, repair, idempotent finalization, capacity rejection, and missing-media rejection. Subsequent focused checks covered picture/artwork guards and numeric repair setters. Independent OOXML checks passed for faithful and four-target repair outputs; the current static suite contains 47 passing tests. Treat these as bounded regression evidence, not immunity to Office runtime failures. Keep error stage/slide evidence and rerun the relevant check after changes.

The final release run passed 23 native checks after adding the picture/artwork guards and bounded COM filter. Earlier busy-editor failures were retained as evidence; only the exact abandoned synthetic test document was closed after identity verification. Final evidence is in the sibling `bri-powerpoint-workspace/release-native-3` directory, which is not a runtime dependency or bundled customer data. Production Office interactions can still block, and all visual/accessibility caveats remain.

Unit verification: synthetic non-COM [../tests/test_contracts.py](../tests/test_contracts.py), from the skill root with configured Python:

```powershell
python -m unittest discover -s .\tests -p "test_*.py" -v
```

Native verification, separately and serially, requires PowerPoint, Excel, fonts, and starter:

```powershell
& .\tests\native-smoke.ps1
```

[../tests/native-smoke.ps1](../tests/native-smoke.ps1) uses synthetic content/fresh temporary outputs; `-ChartsOnly` is a subset, not full verification. Inspect previews. Link-readiness checks include the generated catalog. [../tests/prepare-evals.ps1](../tests/prepare-evals.ps1) creates mixed-run/blank-placeholder and repair fixtures, and checks that an already-open synthetic sentinel document stays unchanged. [../tests/review-evals.py](../tests/review-evals.py) grades existing outputs without launching Office.

The three [../evals/evals.json](../evals/evals.json) scenarios were exercised by independent authoring agents, with native execution serialized by the main worker. With-skill outputs met all 24 objective assertions after the repair-coordinate and semantic-tag validation fixes. Without-skill runs encountered an occupied-Office refusal, a runtime failure, or an early preservation refusal; retain their partial evidence rather than claiming an aesthetic or model-performance win. No comparable authoring token/time measurements were collected. The repair fixture still contains source composition outside its allowlist; review that separately rather than silently expanding repair scope.

For repeat testing, use the documented entry points, fresh directories, and the same input fixtures for both conditions. Visual review and the native Accessibility Checker remain separate gates. A static `manual_review` status is expected for images, chart labels, connectors, and complex backgrounds.

## Delivery

Return deck, map/changes, hashes/backup, inspection/QA, fit, previews, citations, and unresolved items. Separate package validity, preservation, fit, accessibility, and visual acceptance; unavailable review remains pending.
