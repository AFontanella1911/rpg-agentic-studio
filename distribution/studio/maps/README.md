# Direct an illustrated map

The owner describes the scene and reviews images. The agent prepares all coordinates and commands. Ask for missing creative decisions only. Keep drafts and licensed inputs private. Use an existing Asset Studio Python environment with Pillow. Run from the installed MZ root with a single writer.

1. Read the brief and art direction. Use approved art or generate the static background with ImageGen. Include the door and sign in the illustration. Leave movable people off it. Prepare a grid-aligned PNG and inspect the numbered grid. Preserve the source.
2. Write the plan beside a copy of each required character sheet. Inspect obstacles at foot level. Record uncertain edges in notes. Run save and inspect both output images. A reachable path can still cross a painted wall.
3. Show clean.png first, then offer overlay.png. Green marks floor, red blocked cells, purple isolated floor, cyan routes and gold interactions. Report any ambiguous boundaries. Use the displayed revision as the parent of the next edit.
4. For a placement request reuse the background. For changed scenery edit the image, inspect the entire new grid and update affected spans and events. Compare unrelated placements and present both clean images at equal scale. To revert, replay the chosen revision into a new directory.
5. On selection, preview the MZ change set. Stage only with authorization in a new disposable directory outside both inputs. Close other writers. The Engineer owns game integration. Keep the candidate private and separate from the live game.

## Commands

Use fresh output names and existing parent directories. The grid command reports size and SHA-256. Substitute the actual hash below. Use the receipt from preview for stage.

```sh
tool=studio/maps/maps.py
python "$tool" grid art/court.png art/grid.png
python "$tool" save art/plan.json art/court.png art/r1
python "$tool" check art/r1
python "$tool" replay art/r1 art/restored
python "$tool" preview art/r1 .
python "$tool" stage art/r1 . RECEIPT ../court-test
```

Example plan for a 960 × 624 background with one 48-pixel cell per tile. The floor is a horizontal corridor. Other rows are blocked by default.

```json
{
  "name": "Court",
  "parent": null,
  "notes": "Check the north door threshold.",
  "sha256": "REPLACE_WITH_GRID_HASH",
  "size": [20, 13],
  "arrival": [2, 6],
  "floor": [[6, 1, 18], [7, 1, 18]],
  "events": [
    {"kind": "door", "at": [2, 5], "face": 8},
    {"kind": "actor", "at": [9, 6], "face": 8, "sheet": "People1", "index": 0},
    {"kind": "sign", "at": [16, 5], "face": 8, "text": "East gate"}
  ],
  "mz": {"source": 1, "at": [8, 5], "face": 8, "tileset": 2, "tile": 1544}
}
```

Floor spans are inclusive [row, left, right], origin top left. The player faces 2 down, 4 left, 6 right or 8 up from the adjacent standing cell. The source door uses the same convention. Its standing cell is the return landing. Choose a safe arrival on the new map. A parent is a sibling directory name such as r1. Each revision stores the plan, hashes, PNG and standard 576 × 384 character sheets, with indices 0 through 7. Use simple ASCII identifiers. Keep revisions immutable.

MZ staging requires one return door, a non-looping native source map with no map notes, automatic or moving events or active plugins, a fully passable landing and a transparent A5 floor tile in the selected base tileset. Tile 1544 is an example. Check the target sheet. Staging copies the project except root Git metadata and validates references before publishing. Any source change requires a fresh preview. Verify scrolling, obstacle contact, dialogue, return, prior saves and alignment in play. Report unsupported source behavior for separate review.
