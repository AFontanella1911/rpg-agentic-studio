# 006 — RPG Asset Studio

Status: APPROVED

On 2026-12-14 the owner endorsed a visual library for all game art with manual and bulk workflows. The owner approved A–C at e946a71 and isolated Pillow installation under the [constitution](../../CONSTITUTION.md). Implementation and owner acceptance are separate decisions.

## Outcome

Drop a folder of mixed art into a local browser window or put it in art/inbox/. Browse the same project library, prepare a walking character and inspect it in motion. Reuse the saved settings from the command line without Codex or a browser. Keep the studio reusable across games.

## First release proposal

- R1. Distribute a local HTML, CSS and JavaScript interface and a Python command line through the existing bootstrap. Use one Python image processor for both paths. Propose Pillow as the only new direct dependency, installed separately with authorization. Serve only on loopback. Restrict access to the selected project's art directory, reject escaping paths and links, and keep processing offline.
- R2. Accept local files, drag and drop, folder selection and recursive inbox scans. Support PNG, JPEG, WebP and GIF previews. Identify animated sources and preserve every original byte. Do not silently flatten animations. Report corrupt or unsupported files individually. Keep same-name files distinct and make unchanged rescans idempotent.
- R3. Use a dark interface with a searchable thumbnail gallery, central pixel canvas, properties and a playback strip. Allow selection, zoom, grid, transparent or contrasting backgrounds and comparison with the original. Offer editable categories for characters, creatures, weapons, armor, items, icons, portraits, environments, tilesets, backgrounds, effects, UI, references and uncategorized art. Keep category independent of export format. An armor icon and a wearable overlay require different treatment.
- R4. Store originals, source or creator, usage terms, review status, settings and derived files under the game's art/ directory. Preserve the inbox and external inputs. Keep unknown-rights images available as references and block game-ready export until rights are confirmed. Keep the library, creative choices and licensed content out of the studio repository.
- R5. For still images support crop, exact background color removal, integer nearest-neighbor enlargement and transparent padding. Save reversible settings. Allow batch preview and application to compatible inputs only. Require explicit frame dimensions and selection when ambiguous. Report ready, needs review or failed per file with reasons. Never overwrite an existing output implicitly.
- R6. First engine preset covers a single walking character. Select three poses per direction from a grid, reorder rows and frames, and preview down, left, right and up with play, pause, speed and frame stepping. Check uniform cells, alpha, empty or clipped poses and visible foot baseline shifts. Show alignment guides and require visual review for ambiguous silhouettes. Export a transparent 3 by 4 PNG with a $ filename prefix into art/processed/. Follow [MZ asset standards](https://rpgmakerofficial.com/product/MZ_help-en/01_11_01.html).
- R7. Keep export separate from engine import. After specific approval only the Engineer may import one cleared output into a disposable playground copy. Verify movement at game scale, record observations and restore the baseline. Preserve unrelated work.

## Incremental plan and checks

After approval, record the scope and define failing checks before changing behavior. Start with original synthetic inputs. Deliver each increment through the same installation. Compare decoded pixels and dimensions independently of PNG compression.

| Increment | ID | Scope | Failure case and passing evidence |
|---|---|---|---|
| A — Library | AC1 | R1–R3 | Bootstrap into a disposable project. Load the same nested folder by browser and inbox. Compare entries, including duplicate names, animated GIF, bad file and repeat scan. Reject path escapes. |
| A — Library | AC2 | R3–R4 | Reopen the gallery, filter by category and correct a label. Confirm metadata persists, input hashes match and an unknown-rights reference cannot be exported as ready. |
| B — Editing | AC3 | R5 | Crop and key a known color, enlarge and pad. Replay saved settings in bulk. Verify identical RGBA pixels, unchanged originals, skipped incompatible inputs and safe output collisions. |
| C — Walking sprite | AC4 | R6 | Flag an empty pose, shifted feet and incorrect frame selection. Map a known four-pose source to three poses. Inspect facing, playback and alignment in the browser. Verify the exported grid and alpha. |
| C — Playground | AC5 | R7 | Import an approved original test sprite on a disposable licensed copy. Inspect all four directions in motion for jitter or clipping, record captures outside Git and verify recovery. |

All checks are UNVERIFIED. Browser preview alone cannot establish in-engine movement.

## Further proposals

Keep all categories browsable from A. Add dedicated workflows as needed. D covers icons, equipment, portraits and battlers. E covers tilesets, scenery and backgrounds. F covers character layers and optional AI assistance. URL ingestion, pixel painting, palette editing, animated frame extraction and runtime equipment changes need separate scope decisions. No purchases, remote fetching, model calls or edits to a permanent game in this release.
