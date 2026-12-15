# 011 — Map authoring

**DRAFT for owner review, 2026-12-15.** Under the [approved constitution](../../CONSTITUTION.md), the owner authorized this draft and the roadmap update, including Astra for that work. Implementation, installation and game edits require separate authorization. MZ is the priority. Godot development is paused.

## Outcome

Given a prepared illustration, a creator can mark where the player can walk, see whether a doorway is reachable and try the result in a disposable RPG Maker MZ project. A second map should require new artwork and placement data without editing Python or JavaScript.

The first outdoor map used hand-coded floor spans, obstacle exceptions and a flood fill from the arrival cell. Preserve the useful checks. Scene coordinates, event templates, tile IDs and art belong to the game. Use synthetic examples in Studio.

## Decisions for review

1. **Workspace.** Add a map view to [Asset Studio](../../distribution/studio/asset-studio/README.md). Save a separate editable map plan alongside project art. Keep the existing image edits and original PNG intact.
2. **Movement.** Start with a rectangular, non-looping grid, four-way walking, fixed obstacles and one arrival. Use 48-pixel cells for the first MZ export. Defer moving characters, conditional pages, directional passage, vehicles and plugin-defined collision.
3. **Delivery.** Preview the change set and build a candidate in a fresh disposable copy. The creator can inspect and play it before deciding on game integration. Leave live imports to the existing game approval process.

## Proposed workflow

Select a static PNG. Display its dimensions and overlay the grid. Start blocked, paint or erase floor, undo a stroke and reopen the saved plan. Mark the arrival, a stationary character, a sign and a return door. Each interaction has a designated adjacent standing cell and facing direction. Show inaccessible cells on the artwork and highlight a route to the selected standing cell.

Use the same saved plan for browser and command-line validation. Coordinates start at the top left at (0, 0). The traversal check visits orthogonal floor neighbors, excludes occupied cells and reports reached and total free cells. A door can stand on blocked ground. The player must be able to face it from the designated cell. Static checks cover only this movement model.

Keep image alignment, grid editing and traversal independent of engine data. The MZ exporter owns parallax naming, passability flags, event commands, identifiers and version handling. Use native scrolling and a verified transparent floor tile in a dedicated tileset. Verify tile transparency and passage against the target assets before export. Avoid a new runtime plugin or a second exporter.

## Plan and acceptance checks

After approval, establish the failing fixtures first. Then implement plan validation and traversal, the visual editor, and finally MZ staging and runtime checks. Exercise the installed package through its normal entry points.

| ID | Failure to demonstrate | Passing evidence |
|---|---|---|
| AC1 | A partial cell or a changed source image silently shifts the overlay. | Reject misaligned dimensions and flag a changed source before replay. Paint, erase, undo and reopen. Compare the saved cells and original image hash. |
| AC2 | A diagonal gap or an occupied choke point falsely connects two areas. | In a 5 × 3 grid with a wall in the middle column, reach 6 of 12 free cells from the left. Open the center to reach 13 of 13. Place a character there to restore 6 of 12. Browser and CLI agree. |
| AC3 | A blocked arrival, overlapping markers, invalid facing or inaccessible interaction passes validation. | Report the offending coordinates and prevent export. Repair the plan and show a route to each standing cell. Repeat with a second layout using the same tools. |
| AC4 | A stale baseline, occupied ID, opaque floor tile or interrupted build damages the source or yields a playable-looking partial result. | Preview paths and IDs. Refuse conflicts. Stage in a fresh directory and expose the candidate only after validation. Compare source hashes after success and failure. Rebuild from identical inputs and compare generated file hashes. |
| AC5 | A broken return destination, misaligned collision or transfer loop escapes static checks. | In a disposable MZ fixture, enter from an existing map, scroll, bump an obstacle, walk around it, read the sign and return twice. Verify position, direction and restored movement. Break a destination, detect it and restore the route. |
| AC6 | The new workflow overwrites existing content or breaks installed Asset Studio projects. | Compare existing map and event IDs, tilesets and unrelated bytes against the preview. Load a prior fixture save and use the new exit. Verify fresh install, upgrade from 010, existing sprite edits and package checks. |

For AC4–6, allow only the new map and illustration, appended map and tileset entries, one agreed outbound event on the source map and the MZ version update. Define both landing cells in the preview. Preserve existing events and refuse unsupported source-map behavior. Use the existing validator for references and runtime play for collision and visual alignment.

Record pass, fail or unverified per criterion, including the fixture revision, input route and observed result. Keep private captures outside Studio. Report independent QA and owner acceptance separately.

## Deferred

Procedural dungeons, automatic collision inference, quest state, a general event editor, reusable playtest infrastructure and new Godot integration remain outside this proposal. Revisit each when a playable milestone needs it.
