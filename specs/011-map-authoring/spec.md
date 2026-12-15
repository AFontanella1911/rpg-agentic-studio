# 011 — Agent-Driven Map Authoring

**ACCEPTED by the owner on 2026-12-15 at eeb52f5.** The owner authorized local merge after the illustrated town playtest. Independent QA remains unverified.

**Implementation approval, 2026-12-15.** The owner approved revision aee5771, AC1–AC7 and Astra for milestone 011 on branch `011-map-authoring`. Scope covers Studio tooling, packaging and disposable verification only. See [verification evidence](checks.md).

**Draft history.** Under the [approved constitution](../../CONSTITUTION.md), the owner authorized this draft and the roadmap update, including Astra for that work. MZ is the priority. Godot development is paused.

## Outcome

The owner chose the creative director role. They describe a location, inspect an illustrated preview, request changes in ordinary language and choose a revision to play. The workflow must work without opening an editor, specifying coordinates or editing scripts. The owner approved the technical design below.

The first outdoor map required hand-coded floor spans, obstacle exceptions and a flood fill. Reuse those techniques with per-scene data. Keep private plans, artwork and captures in the game workspace. Verify Studio with synthetic examples.

## Workflow

1. **Brief.** The orchestrator reads the creative direction and identifies the entrance, landmarks, intended routes and interactions. Use approved art when available. Otherwise use ImageGen to produce a background from the brief. Keep movable actors separate from scenery.
2. **First draft.** The agent inspects the image against a numbered grid and proposes walkable spans, obstacles, an arrival, a stationary character, a sign and a return door. Identify ambiguous edges for visual review. Python expands the plan into cells, checks movement and renders previews.
3. **Review.** Show the owner a clean PNG with actors in place. Provide a companion overlay showing collision boundaries, events, unreachable areas and paths to interactions. Call out uncertain areas in ordinary language. Connectivity alone cannot establish that an obstacle matches its artwork.
4. **Revision.** For “move the guard to the left of the gate”, change placement and recompute routes using the same background. For “widen the path through the trees”, edit the illustration, inspect it for unintended changes and reassess collision boundaries and placements before rendering. Show before and after at the same scale. Flag conflicts with prior creative decisions.
5. **Play.** After the owner selects a revision, preview the MZ change set and stage it in an authorized disposable copy. The RPG Maker Engineer handles approved game integration separately. Choosing a preview authorizes no live writes.

## Implementation choices

- **Revision history.** Save each plan with its parent revision, source image hash, grid dimensions, placements and review notes. Preserve the underlying images. Support replay and return to an earlier revision without another image generation. Reject mismatched images and incomplete cells. Resolve references such as “move it again” against the displayed revision.
- **Tools.** Use the existing agent for visual judgment and conversation. Expose deterministic Python commands for plan validation, traversal, preview rendering and staging. Reuse Asset Studio image handling where compatible. A second layout must work through the same commands with different data.
- **Movement.** Start with a rectangular, non-looping grid, four-way walking, fixed obstacles and one arrival. Use 48-pixel cells for the first MZ export. Defer moving characters, conditional pages, directional passage, vehicles and plugin-defined collision.

Coordinates start at the top left at (0, 0). The traversal check visits orthogonal floor neighbors, excludes occupied cells and reports reached and total free cells. A door can stand on blocked ground. The player must be able to face it from the designated cell. Static checks cover only this movement model.

Keep image alignment, grid calculations and traversal independent of engine data. The MZ exporter owns parallax naming, passability flags, event commands, identifiers and version handling. Use native scrolling and a verified transparent floor tile in a dedicated tileset. Verify tile transparency and passage against the target assets before export. Avoid a new runtime plugin or a second exporter.

## Plan and acceptance checks

After approval, establish the failing fixtures first. Then implement plan validation and traversal, PNG previews and revision replay, followed by MZ staging and runtime checks. Exercise the installed package through its normal entry points.

| ID | Failure to demonstrate | Passing evidence |
|---|---|---|
| AC1 | The creator must draw collisions or enter coordinates to see a first draft. | From a written brief, produce a clean scene and overlay. Inspect boundaries against the artwork. Reject partial cells and stale image hashes. |
| AC2 | A diagonal gap or an occupied choke point falsely connects two areas. | In a 5 × 3 grid with a wall in the middle column, reach 6 of 12 free cells from the left. Open the center to reach 13 of 13. Place a character there to restore 6 of 12. The overlay and command output agree. |
| AC3 | A blocked arrival, overlapping markers, invalid facing or inaccessible interaction passes validation. | Report the offending coordinates and prevent export. Repair the plan and show a route to each standing cell. Repeat with a second layout using the same tools. |
| AC4 | A stale baseline, occupied ID, opaque floor tile or interrupted build damages the source or yields a playable-looking partial result. | Preview paths and IDs. Refuse conflicts. Stage in a fresh directory and expose the candidate only after validation. Compare source hashes after success and failure. Rebuild from identical inputs and compare generated file hashes. |
| AC5 | A broken return destination, misaligned collision or transfer loop escapes static checks. | In a disposable MZ fixture, enter from an existing map, scroll, bump an obstacle, walk around it, read the sign and return twice. Verify position, direction and restored movement. Break a destination, detect it and restore the route. |
| AC6 | The new workflow overwrites existing content or breaks installed Asset Studio projects. | Compare existing map and event IDs, tilesets and unrelated bytes against the preview. Load a prior fixture save and use the new exit. Verify fresh install, upgrade from 010, existing sprite edits and package checks. |
| AC7 | A requested change loses prior decisions or leaves stale collisions. | Move the guard by conversation and verify the background hash and unrelated placements. Then widen the path, inspect the revised artwork and test passage through a newly opened cell. Compare both previews, restore the original plan and reproduce its pixels and routes from saved inputs. |

For AC4–6, allow only the new map and illustration, appended map and tileset entries, one agreed outbound event on the source map and the MZ version update. Define both landing cells in the preview. Preserve existing events and refuse unsupported source-map behavior. Use the existing validator for references and runtime play for collision and visual alignment.

Record pass, fail or unverified per criterion, including the fixture revision, input route and observed result. Keep private captures outside Studio. Report independent QA and owner acceptance separately.

## Deferred

A manual web editor, unattended image-to-collision conversion, procedural dungeons, quest state, a general event editor, reusable playtest infrastructure and new Godot integration remain outside this proposal. Revisit each when a playable milestone needs it.
