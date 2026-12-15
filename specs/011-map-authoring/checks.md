# 011 verification — 2026-12-15

Owner approved aee5771. The MZ package tested was f64f61b. The suite at ee89e4a contains the same payload. All 44 tests passed with Python and Pillow 11.3.0 via `python -m unittest discover -s tests`. The initial three map tests failed against the missing command. The first full run caught a simulated 006.1 manifest that included 011 files. Correcting that historical fixture restored the upgrade check.

## Reproduction and observations

Use the [installed workflow](../../distribution/studio/maps/README.md) with a disposable copy of the MZ playground. The design brief was a passage running east from a gate, with a stationary character by the entrance, a narrow detour around an obstacle and a sign at the far end. Use a schematic background to make cell boundaries explicit. The three revisions use 24 × 13 cells, a door at (3,5), arrival at (3,6) and sign at (18,5). Start with rows 6 through 8 open from x=1 to 22 except (10,6) and (10,7). Face up for the three interactions. Source map 1 has a new door at (8,5) facing up from (8,6). Use base tileset 2 and transparent tile 1544. Keep licensed inputs and playtest captures outside Git.

| ID | Result | Observation |
|---|---|---|
| AC1 | PASS, synthetic brief | Inspected clean and overlaid PNGs with the actor, obstacle, interaction labels and route. The CLI rejected partial cells and changed image bytes. Visual interpretation of arbitrary generated scenery still requires agent review. |
| AC2 | PASS | The closed, open and occupied gap cases reported 6/12, 13/13 and 6/12. Overlay samples agreed. |
| AC3 | PASS | Blocked arrival, duplicate position, invalid facing and an unreachable standing cell failed with coordinates. The small test layout and the scrolling fixture both produced routes. |
| AC4 | PASS | Occupied target, opaque tile, stale receipt and nested output failed. A late reference error left no candidate. Two complete staging runs returned the same six file hashes. Staging compared source and candidate snapshots before publication. |
| AC5 | PASS | Playwright drove native MZ in Chrome with keyboard input. Entered at (3,6) facing up, hit the obstacle east of (9,6), went south and crossed (10,7). Camera scrolled. Read “East gate” from (18,6), returned via (3,6), landed at (8,6) facing down. Repeated twice in total and stepped right. Inspected the sign capture. A separate static test changed the return map to 999 and detected the unresolved reference. The intact rebuild passed. |
| AC6 | PASS | Fresh install and upgrade from 4c6aa67 passed checksum checks. Preserved previous tilesets and map entries, added one source event and incremented only the system version. Loaded a save created via native DataManager before the map change using Continue and used the new door. The first browser run sent confirmation too early on the load screen. Waiting for the transition allowed both round trips. Existing sprite and distribution checks passed. |
| AC7 | PASS, scripted requests | “Move the guard left of the gate” moved (6,5) to (2,5), retaining the background hash, sign and door. “Widen the path” opened (10,7), increasing the connected count from 64/64 to 65/65. The new route used it in play. Replay reproduced revision one's plan, routes and PNG bytes. |

The browser check used an isolated origin and temporary automation. The repository tests cover deterministic operations. Live ImageGen quality, conversation with a second human reviewer and independent QA remain unverified. Owner acceptance is pending. Active plugins are conservatively rejected during staging, including projects with custom passage hooks. Game-specific compatibility requires a separate decision.
