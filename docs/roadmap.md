# Roadmap

## Current state

The owner accepted 001 through [014](../specs/014-independent-qa/spec.md), including 003.1, 006.1, 009.1 and 011.1. The first game milestone exposed a risk of duplicating scene-specific code. See 009 for the remaining evidence gaps, including independent regression review.

## Delivery order

The owner closed 010 on the Godot feature branch. Native Godot and MZ checks passed, including a local Apple Silicon MCP trial with six tools enabled. The token target was missed. See [verification results](../specs/010-multi-engine-efficiency/checks.md).

On 2026-12-15 the owner prioritized RPG Maker MZ for development and verification. Godot development and the proposed private parity trial are paused. Retain the existing Godot package. Revisit the pause by owner decision.

The owner accepted 011 after an illustrated town playtest and authorized local merge. A missing walkable cell prevented a loop around an obstacle even though all declared free cells were reachable. See [verification results and limits](../specs/011-map-authoring/checks.md).

The owner accepted 012 at 1df7af8 on 2026-12-15. The suite passed 52 tests and seven MZ playtest routes. Independent QA remains unverified. See [012 verification results](../specs/012-world-state/checks.md).

The owner accepted 011.1 at 3d113c0 on 2026-12-17. All 57 tests passed and seven MZ browser cases produced the expected results. Independent QA remains unverified. See [verification results](../specs/011.1-reusable-playtests/checks.md). The 012 browser trials exposed timing issues during map startup, message confirmation and scene changes.

The owner accepted 013 at 9e058ba on 2026-12-17. Character lab passed a two-outfit MZ trial and the full suite passed all 66 tests. Independent QA remains unverified.

## Milestones

| ID | Status | Scope | Exit evidence |
|---|---|---|---|
| [001](../specs/001-studio-foundation/spec.md) | Accepted | Studio architecture and operating model | Walk through a scoped task and a blocked task |
| [002](../specs/002-agent-profiles/spec.md) | Accepted | Codex profiles and delegation | Observe developer and independent QA on a disposable change; add other roles on demand |
| [003](../specs/003-studio-distribution/spec.md) | Accepted | Studio distribution, skills and bootstrap | Verify pinned install, local edit detection and isolated validation |
| [004](../specs/004-mz-mcp-integration/spec.md) | Accepted | MZ MCP integration | Prove scoped write, render, playtest and recovery |
| [005](../specs/005-plugin-asset-discovery/spec.md) | Accepted | Plugin and asset discovery | Compare a plugin and an asset with native or included options, cost and terms |
| [006](../specs/006-rpg-asset-studio/spec.md) | Accepted | RPG Asset Studio | Compare browser and bulk output and inspect a walking sprite in MZ |
| [006.1](../specs/006.1-asset-studio-workflow/spec.md) | Accepted | Asset Studio workflow | Prepare one character visually, replay edits and verify in game |
| [003.1](../specs/003.1-studio-updates/spec.md) | Accepted | Preview and apply a pinned Studio update | Upgrade an older fixture, preserve game files and block local conflicts |
| [007](../specs/007-automated-playtesting/spec.md) | Accepted | Events, conditions, transfers and automated playtesting | Test both states of a gated exit, detect a broken transfer and pass again after repair on a disposable copy |
| [008](../specs/008-plugin-integration/spec.md) | Accepted | Plugin integration and gameplay systems | Verify one mechanic with controlled inputs, detect a configuration fault and restore the baseline |
| [009](../specs/009-first-game-validation/spec.md) | Accepted | End-to-end Studio validation through the permanent game project | Follow one game-approved playable milestone from brief to playtest and repeat its regression route |
| [009.1](../specs/009.1-game-engineering-standards/spec.md) | Accepted | Game engineering standards | Compare local and shared designs, detect regressions and verify package upgrades |
| [010](../specs/010-multi-engine-efficiency/spec.md) | Accepted | One engine per game, CLI-first Godot workflow, routing and efficiency | Validate both packages, native tests, isolated QA and measured usage |
| [011](../specs/011-map-authoring/spec.md) | Accepted | Conversational map creation and MZ export | Revise a scene in plain language, compare previews and walk a round trip in a disposable MZ project |
| [012](../specs/012-world-state/spec.md) | Accepted | World-state skill, game-owned JSON registry and read-only Python analyzer | Trace a clue across two quests, test dialogue on two maps and reload prior saves |
| [011.1](../specs/011.1-reusable-playtests/spec.md) | Accepted | Reusable MZ browser runner and game-owned JSON routes | Replay two routes, diagnose a wrong tile and distinguish a stalled scene |
| [013](../specs/013-modular-characters/spec.md) | Accepted | Modular MZ walking characters | [Check results](../specs/013-modular-characters/checks.md) cover two outfits in motion |
| [014](../specs/014-independent-qa/spec.md) | Accepted | Independent QA from a writable lead | [75 tests, denial and repair trial](../specs/014-independent-qa/checks.md) |

## Next decision

- The owner accepted 014 on 2026-12-17. The current phase is milestone selection. The proposed next step is a separate MZ kit upgrade and trial on a game regression. Additional platform qualification remains open.

## Future proposals

Pick the next problem from actual game work. IDs remain provisional. The earlier 010 proposal for reference material is unnumbered. Skip or reorder them if a native feature, existing skill or short recipe suffices.

| ID | Candidate capability | Example evidence |
|---|---|---|
| TBD | Adapt reference documents into playable plans | Trace an encounter to its source, choices, required assets and missing decisions |
| TBD | Bulk MZ database changes | Preview a batch, validate references and preserve existing IDs |
| TBD | Dungeon routes | Walk a connected route, an alternate entrance and the return path |
| TBD | Saves, performance and distribution | Load a prior save and measure a representative route. Check packaged resources only if deployment becomes a goal. |

A manual map editor, general asset composition tools and a full drawing editor remain deferred. Personal play is the immediate goal. Publication is a separate owner decision.

## Project environments

- This repository owns reusable tooling, agent instructions, recipes and verification procedures.
- Use temporary Git fixtures for automated checks and disposable copies of the existing rpg-studio-playground for engine experiments. Preserve the original.
- The separate game repository owns the selected engine project, creative brief, setting, references, rules, assets, saves and adventure decisions. Install the Studio into that project separately. Bring reusable lessons back here and adopt updates explicitly. Never copy the playground wholesale.
