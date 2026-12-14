# 004 — RPG Maker MZ MCP integration

Status: APPROVED

On 2026-12-14 the owner approved implementation of f6c8943 under the [approved constitution](../../CONSTITUTION.md) at e1e37fd. Scope covers temporary dependency installation, official bootstrap and separate Engineer and QA checks on a disposable simulated project. Defer licensed runtime checks until available. Owner acceptance is separate.

## First playable outcome

On a disposable copy of a tavern map, the Engineer adds one innkeeper who says “The north road is closed.” QA walks up, interacts and verifies the line. Restore the original map. Keep the editor closed during external writes.

## Integration choice

Use [Redseb 1.4.0](https://registry.npmjs.org/rpgmaker-mz-mcp/1.4.0) over stdio. Its NPC preview and scripted playtest cover this scenario. The npm gitHead ff018ac0 differs from the [reviewed source](https://github.com/Redseb/rpgmaker-mz-mcp/compare/ff018ac0...5119a9a3) only in documentation and executable path spelling. Verify the actual installed package separately. [twrsm666](https://github.com/twrsm666/rpgmaker-mcp/tree/5ee2dbf78cb0b2c7983757da34a73a471f0c6206) offers map undo but requires engine files on open and can repair System.json automatically. Avoid a fork, merger or second server.

## Scope and boundaries

- R1. Extend [003](../003-studio-distribution/spec.md) for fresh installs with a pinned npm manifest and lockfile, project-local Codex configuration and a short setup guide. Bootstrap stays offline and preserves existing files. Dependency installation is explicit and separate. Keep machine paths, credentials, node_modules, game data and engine files out of the studio repository. Missing dependencies must leave the standalone validator usable.
- R2. Run one local server at a time against the designated copy. Verify the target before use. Start with inspection, NPC creation, reference checks, rendering and scripted interaction only. Exclude retargeting, deletion, forced writes and arbitrary JavaScript from the scenario. Verify actual tool exposure in separate Engineer and QA sessions. QA requires a read-only parent and enforced protection of project files from the server, including nested playtest operations. Instructions alone are insufficient. If enforcement fails, stop live QA, report the gap and restrict QA to inspecting saved evidence.
- R3. The Engineer alone applies the approved NPC change. Capture the original file bytes and a project snapshot including unrelated local edits. Preview with dryRun, inspect the event and reject truncated or unexpected changes. Recheck the baseline before applying. Permit only the intended event in one existing map. Validate structure and references. Stop on any unexpected change.
- R4. QA records the rendered scene, player position, interaction input, observed text and runtime errors outside the project. Verify reachability through movement and normal player input. Direct event invocation alone cannot prove reachability.
- R5. The Engineer restores the saved map bytes only if the current file still matches the expected result. Preserve intervening edits and report conflicts. Never reset the entire working tree.

## Plan and acceptance checks

After approval, define failing tests first. Run AC1–AC3 and AC5 on disposable fixtures, then AC4 and the full recovery sequence on a licensed disposable MZ project when available. Record commands, versions, file differences and evidence per check.

| ID | Requirements | Failure case and passing evidence |
|---|---|---|
| AC1 | R1 | Existing config blocks install without writes. Clean preview and install agree. Verify package integrity, validator independence and 003 regressions. |
| AC2 | R2 | Wrong target or writable QA access blocks the scenario. Demonstrate role permissions in fresh sessions, including rejection of a controlled write to a disposable test file. |
| AC3 | R3 | Reject an unexpected diff or stale baseline. Preview leaves bytes intact. Applying once adds exactly one NPC and both validation checks pass. |
| AC4 | R4 | A wrong expected line fails. Capture the innkeeper on screen and the correct dialogue after walking and interacting. Record errors separately. |
| AC5 | R5 | An intervening map edit blocks restoration. A clean repeat restores the exact original snapshot, including unrelated changes. |

All criteria are UNVERIFIED. Simulated tests cannot establish real rendering or gameplay. No dependency installation, specialist runs or real project access have occurred for this draft.

## Deferred

Existing installation upgrades, additional content skills, general playtest automation and CTB plugin selection. No purchases, publication or changes to a real game.
