# 007 — Automated playtesting of a gated exit

Status: ACCEPTED. On 2026-12-14 the owner accepted AC1–AC5 at f192406. On 2026-12-14 the owner authorized revision 6ef9101, including the same-map scenario and scoped Engineer and independent QA runs on a disposable copy under the [constitution](../../CONSTITUTION.md).

## Outcome

Give a game team a repeatable way to detect a working event that sends a player to the wrong tile. Build on the [004 browser playtest](../004-mz-mcp-integration/checks.md) and existing read-only run_playtest access. Ship a short recipe and a deterministic Python standard library check for observed results. Keep the fixture and fault injection outside the distributed package.

## Proposed scenario

Use an isolated copy of the stock 17 by 13 grass map. Confirm walkability, unused event slots and an unused switch before editing. Record the switch ID. These coordinates are test data only.

1. Start a fresh run on map 1 at (8,6). Walk north to (8,5) and interact with the exit at (8,4). Require the exact message "Exit locked." and verify the player remains at (8,5) after dismissing it.
2. Walk left to (7,5), face north and activate a lever at (7,4). It turns the switch on. Require "Exit unlocked." and dismiss it.
3. Return to (8,5), face north and interact again. The higher event page requires the switch and transfers the player to map 1 at (12,6). Verify the settled map ID and coordinates before any further movement.
4. For the negative run, change only the transfer destination to (13,6), another valid tile. Repeat the identical inputs and expectations from a fresh start. Restore (12,6) and repeat again.

Use normal player inputs after initial load. Never force runtime state or use eval. A successful tool call, a screenshot or a valid map reference alone cannot prove arrival.

## Delivery and boundaries

- Inspect the pinned MCP result format first. Use existing tools and bounded waits. If a required observation is unavailable, report it as unverified and review the smallest necessary change with the owner before expanding permissions or dependencies.
- Keep expected values separate from the event under test. Report the first failing step with expected and observed values. Exit zero only for a complete match. Distinguish missing evidence or a tool error from a demonstrated wrong destination.
- Distribute the recipe and check through bootstrap. Preserve offline checks and upgrades for the 005, 006 and 006.1 layouts from [003.1](../003.1-studio-updates/spec.md). Keep captures, raw logs, backups and licensed files outside the Studio repository.
- With owner authorization, the RPG Maker Engineer alone edits data/Map001.json in a disposable copy. Use the existing guarded backup and recovery procedure. Independent QA runs read-only between edits. Stop on baseline drift. No original playground edits, game changes, dependency installation, new maps or general test framework.

## Acceptance checks and order

Define failing fixture checks first, then implement the result check and package it. After verification on fixtures, run the browser scenario and recover the baseline.

| ID | Evidence required |
|---|---|
| AC1 | Reject a wrong map, wrong tile, wrong message, missing step, timeout and tool failure separately. A complete matching trace passes. Verify exit codes and diagnostics. |
| AC2 | Fresh installation and upgrade from 006.1 expose the documented check. Run it from the isolated project. Existing distribution and update tests pass. |
| AC3 | On a disposable MZ copy, independent QA observes the locked attempt, lever interaction and correct arrival in a single fresh run. Confirm unchanged project hashes across QA. |
| AC4 | The real faulty transfer fails at arrival with expected (12,6) and observed (13,6). The same check passes after repair. Retain the three results outside the project. |
| AC5 | Verify the Engineer changed only the intended map and only the destination during fault injection. Restore original bytes after testing, compare with the baseline and demonstrate refusal on a stale checksum in a fixture. |

Human acceptance follows verification.

On 2026-12-14 the owner granted a single setup exception for the disposable copy. Restore only pinned MCP dependencies from the local cache with `npm ci --offline --ignore-scripts --no-audit --no-fund`.

## Engineering evidence (2026-12-14)

The two new tests failed before implementation. At 9c8a17e the existing Python environment with Pillow passed all 25 tests via `python3 -m unittest discover -s tests -v`. The [installed recipe](../../distribution/studio/mcp/gated-exit.md) describes reproduction and exit codes.

- AC1 PASS. A complete trace returned 0. Wrong map, position and dialogue returned 1. Missing evidence, a timeout and tool failure returned 2.
- AC2 PASS. Fresh installation and simulated upgrade passed. A separate fixture populated from 006.1 commit 1212af2 upgraded to 9c8a17e, adding only the guide and checker and updating the manifest. The installed checker accepted the good browser result and rejected the fault.
- AC3 browser observations. On a disposable MZ 1.10.0 copy, the Engineer added events 1 and 2 using previously unused switch 20. The Orchestrator ran MCP 1.4.0 with the default project write protection. The 14 inputs produced "Exit locked.", departure from (8,5), "Exit unlocked." and arrival at (12,6) on map 1.
- AC4 browser observations. The Engineer changed only the transfer X coordinate. The real faulty run completed every input and passed reference validation. The checker returned 1 at finalState.x, expected 12 and observed 13. After guarded repair, a fresh run returned 0 and its trace matched the first byte for byte.
- AC5 recovery. The Engineer restored the original map with map_guard.py. All 5,397 file hashes matched the pre-edit inventory. The existing stale-checksum test refused both check and restore without losing intervening edits.

Three fresh browser runs used identical inputs and left project hashes unchanged. All logged a browser permissions-policy error for unload, also seen in 004. No native editor run was attempted. The copy used the pre-007 package for MCP. The checker ran outside the copy and was separately verified in the upgraded fixture.

Independent QA reviewed saved results in a separate read-only Codex session after the initial session declined the writable parent. AC3 and AC4 passed. AC5 initially lacked the stale-checksum log in the review folder. A second read-only review passed AC5 after the guard fixture was repeated and the logs supplied. QA inspected saved evidence and did not drive the browser. Results, requests, checksums and reviews are stored privately outside Git.
