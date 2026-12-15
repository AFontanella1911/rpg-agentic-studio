# 006.1 — Asset Studio in game development

Status: ACCEPTED

The owner accepted AC1–AC5 at b8b6dab on 2026-12-14.

On 2026-12-14 the owner requested improvements and a practical game workflow. The owner approved 567399b on 2026-12-14 including the Engineer import, QA trial and recovery on a disposable playground copy only, under the [constitution](../../CONSTITUTION.md). Retain the [006](../006-rpg-asset-studio/spec.md) boundaries.

## Outcome

From a game workspace, ask for a new merchant. Reuse an existing character when suitable. When a sheet needs work, select a character visually, recolor its coat, preview movement and hand the approved PNG to the Engineer. A browser session and a later batch run must reproduce the same result.

## Proposed scope

- R1. Update distributed instructions and the first-session guide with a short example. Check existing game art first. Use resource discovery for missing sources. Launch the local editor from the selected game root only when useful. Show its project name, library location and a direct way to scan art/inbox/. Keep each game's library and decisions separate. Never run two writers against the same catalog.
- R2. Propose likely walking grids in bulk using names, dimensions and transparency. Show evidence and a grid overlay. Allow correction. Leave ambiguous layouts for review. Never infer usage rights or clear a file for import automatically.
- R3. Let users click a character in a standard eight-character sheet, select poses and reorder directions visually. Keep numeric controls for precise edits. Preview selected cells and all four walking directions before export.
- R4. Add edge-connected background removal with adjustable tolerance and sampled color replacement with before/after preview. Preserve exact color removal. Include pencil, eraser, eyedropper and undo/redo for small corrections. Keep edits reversible and originals intact.
- R5. Save settings and corrections for deterministic CLI replay. Keep pixel strokes local to the source. Copy only compatible transforms across assets. Invalidate previous motion review after edits. Preserve 006 catalogs and collision protection.
- R6. Show the selected export, source, rights status, intended MZ destination and proposed use in the handoff. Export only to staging. After separate authorization the Engineer imports only the selected PNG and assigns it to the intended event. QA checks appearance and movement against the approved preview. Keep drafts and private source material out of game builds.

## Plan and acceptance checks

After approval, define failing examples before changing behavior. Build the project entry point and selection first, then editing and replay, then verify the installed workflow.

| Check | Requirements | Expected evidence |
|---|---|---|
| AC1 | R1 | Two disposable projects stay isolated. An existing suitable NPC needs no editor launch. A new sheet goes to the correct library. |
| AC2 | R2, R3 | Mix single, eight-character and ambiguous sheets. Confirm a non-first character, correct an incorrect suggestion and verify facing and poses. Ambiguous inputs require review. |
| AC3 | R4 | Retain enclosed colors during edge removal. Check tolerance, palette replacement, single-pixel corrections and undo/redo against known pixels. |
| AC4 | R5 | Reopen a 006 catalog, edit and replay in CLI. Compare decoded RGBA, preserve originals, block stale reviews and prevent copying strokes to unrelated files. |
| AC5 | R6 | Block unclear rights. With explicit trial approval, verify one merchant on a disposable playground copy, inspect the diff and movement, then restore the baseline. |

AC1–AC5 passed on 2026-12-14. See [verification evidence and limitations](checks.md). Full drawing tools, layers, AI generation, new dependencies and permanent game changes are outside this release.
