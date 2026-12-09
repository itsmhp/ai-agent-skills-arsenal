# Native Starter Catalog

This catalog describes [the internal BRI starter](../assets/BRI_Internal_DS_v5.potx), not a Microsoft template or a corporate-approved BRI template.
The inventory comes from [template-manifest.json](../assets/template-manifest.json), produced by `deck-tools.ps1 -Action Inspect` in Microsoft PowerPoint 16.0.
Its file fingerprint is recorded in [asset-manifest.json](../assets/asset-manifest.json).

## Exact Layout Names

| Narrative role | Exact native layout | Canvas | Size trio |
| --- | --- | --- | --- |
| Cover | `BRI_Cover_Dark` | `091525` | 66 / 24 / 12 pt |
| Section | `BRI_Section_Dark` | `091525` | 66 / 24 / 12 pt |
| Content | `BRI_Content_Light` | `FFFFFF` | 40 / 20 / 12 pt |
| Closing | `BRI_Closing_Dark` | `091525` | 66 / 24 / 12 pt |

The file contains exactly these four layouts in one design and four sample slides, one per layout.
`Office Theme` is the native design-container name, not permission to use Office's default fonts, table tints, or colors.
The theme's Latin major and minor fonts are Inter SemiBold and Inter.
The content table/chart/reference variant uses 40 / 16 / 12 pt while retaining the same content layout.

The sample slides are authoring samples, not presentation-ready material: title/subtitle may be empty and footer prompts remain.
`Seed` applies the template's layouts to a new presentation and does not insert/delete those samples from a user deck.
`Finalize` checks populated required values on generated decks; faithful/repair preserves intentional blanks.

## Grid and Roles

Slide size is 960 x 540 pt (16:9). Positions below are points, not CSS pixels or inches.

| Role | Native placeholder type | Geometry `x, y, w, h` | Layout shape IDs |
| --- | --- | --- | --- |
| `title`, dark | 1 / `title` | 48, 132, 792, 164 | 3 |
| `title`, content | 1 / `title` | 48, 54, 792, 96 | 3 |
| `subtitle`, dark only | 4 / `subTitle` | 48, 320, 808, 80 | 4 |
| `date` | 16 / `dt` | 48, 492, 220, 20 | 5 |
| `classification` | 15 / `ftr` | 274, 492, 532, 20 | 6 |
| `slide_number` | 13 / `sldNum` | 852, 492, 60, 20 | 7 |
| `logo` | Picture, layout-owned | 868, 48, 40, 40 | 9 dark; 10 content |
| `logo_backing`, content only | Native rectangle | 864, 44, 48, 48 | 8 |

The content body is `48, 170, 864, 280`. Generated `source_note` text is `48, 462, 864, 22`; it is tagged furniture, not a layout placeholder.
No content subtitle exists by design. No empty subtitle is deleted during seeding/finalization.
The original white BRI monogram remains unchanged, with its blue backing on the white content canvas.

**IDs are inspection evidence, not reusable edit selectors.** The sample slide IDs are 256 through 259, while their slide-local shape IDs differ from the layout IDs.
PowerPoint can reassign IDs when applying/cloning layouts. Inspect the actual deck and resolve shape IDs there before editing.
The toolkit resolves starter roles from all slide shapes of native placeholder type; this avoids the incomplete `Shapes.Placeholders` collection observed for footer/date fields.

## Use and Alternatives

- Use these four layouts as the starter skeleton. Choose a body pattern by primary communication intent, not catalog order.
- For a supplied template, inspect its real names, placeholder types, master relationships, and artwork. An exact `layout` override in the map must resolve unambiguously.
- The starter does not advertise photo-cover/gradient/illustrated native variants. Compose such an explicitly authorized variant from a traceable image only after a new preview and role-preservation check; do not invent a native layout name.
- Preserve a genuine title and use the closing title as its visible closing message. A presentation tag does not replace semantic title structure.
- If the starter is regenerated, rerun `Inspect` and refresh this catalog plus the asset fingerprint before relying on it.

## Optional Icon Assets

The bundled set contains `check`, `shield`, and `clock`, each as light (`00529C`) and dark (`78ADE8`) SVG variants under `assets/icons`.
They retain Feather's original paths and its [MIT license](../assets/icons/LICENSE.txt); they are not proprietary BRI icons.
Use them only when they convey information, add meaningful alt text, and choose the variant for the local surface. They are optional, not default decoration for every slide.

## Native Verification

The integration fixture [starter-map.json](../tests/starter-map.json) exercises cover, process, native table, and closing.
The complete [native-smoke.ps1](../tests/native-smoke.ps1) exercises all eleven body patterns and native chart data edits, along with faithful, repair, and no-deletion finalization.
Run the checks in a fresh output directory. A successful technical check is not user approval of the composition or complete accessibility certification.
