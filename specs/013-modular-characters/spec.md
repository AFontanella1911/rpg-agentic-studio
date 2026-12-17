# 013 · Modular walking characters

Approved for implementation on 2026-12-17 by the owner under the approved constitution. Base 807f8b2. The approved scope covers four-direction preview, interchangeable hair and outfits, alignment checks and MZ export for protagonists and NPCs. No purchases, runtime equipment hooks or changes to a game.

**Accepted on 2026-12-17.** The owner accepted AC1–AC5 at 9e058ba and authorized merging into main after functional verification. All 66 tests passed again. Independent QA remains unverified. Acceptance covers the tool only. Game adoption and final character art remain separate decisions. See [verification](checks.md).

## Plan

1. Exercise missing composition and export behavior with synthetic transparent sheets.
2. Reuse the current library, transform pipeline, staging area and local server. Compose a base, clothing and hair in that order. Keep layers on the same twelve-pose grid. Never infer separate parts from a flattened sprite.
3. Preview the actual composite, compare frames and bind export to the reviewed revision. Keep MZ-only resources out of the Godot package.
4. Report test, browser and engine evidence separately.

| Criterion | Check |
| --- | --- |
| AC1 | Change hair and clothing independently. Compare all twelve poses and verify source pixels, including transparent areas. |
| AC2 | Reject missing, opaque or mismatched poses. Flag foot drift, border contact and overlays below the feet. Check art visually before export. |
| AC3 | Preview all directions at actual and enlarged scales with a moving or paused cycle. Invalidate review on change. |
| AC4 | Stage a single $ PNG for a hero or NPC. Check current source rights, review, stale previews, linked paths and collisions. Retain the recipe and provenance. |
| AC5 | Check MZ package addition, prior layout recognition, Godot isolation and unchanged library behavior. |

Future work requires a separate decision on face layers, battle artwork, additional equipment slots, game persistence and event-specific rendering. This milestone prepares alternatives offline.
