# Roadmap

## Current state

The owner accepted 001 through [006.1](../specs/006.1-asset-studio-workflow/spec.md). AC1–AC5 passed, including visual character selection, batch replay, independent QA and recovery on a disposable playground copy. The original playground has no studio installation. The game repository owns creative direction and adoption decisions.

## Delivery order

Review [003.1](../specs/003.1-studio-updates/spec.md) first so a game can adopt later Studio improvements safely. Then work through 007 and 008 one at a time. Start real game development with 009. Each milestone needs its own scope, implementation approval, checks and owner acceptance. A roadmap entry grants no permission to change a game.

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
| [003.1](../specs/003.1-studio-updates/spec.md) | Draft, next | Preview and apply a pinned Studio update | Upgrade an older fixture, preserve game files and block local conflicts |
| 007 | Planned | Events, conditions, transfers and automated playtesting | Test both states of a gated exit, detect a broken transfer and pass again after repair on a disposable copy |
| 008 | Planned | Reproducible rule checks and combat plugin integration | Repeat d20 success and failure with controlled inputs and verify a CTB turn sequence in MZ |
| 009 | Planned | First original adventure in my-first-rpg | Play from a new game to both endings across two runs and retain a short regression route |

## Decisions before each milestone

- 003.1 — Confirm supported starting versions and conflict policy in the draft.
- 007 — Pick a gate condition, destination and deliberate fault. Extend MCP access only if the scenario requires it.
- 008 — Select the smallest useful rules example and a compatible plugin after discovery. Record versions and expected turns. Keep the actual ruleset and balancing in the game.
- 009 — Agree on the game brief in its own repository. The Orchestrator can propose an original adventure from scratch. No source adventure or document importer is required. Start with a tavern interaction using stock assets, then connect a small village, NPC choices, one quest, a dungeon, combat, a boss and two outcomes. Treat 30–60 minutes as a target. Cut scope if needed to reach a playable encounter early.

## Proposals after 009

Pick the next problem from actual game work. These IDs reserve discussion topics. Skip or reorder them if a native feature, existing skill or short recipe suffices.

| ID | Candidate capability | Example evidence |
|---|---|---|
| 010 | Adapt reference documents into playable plans | Trace an encounter to its source, choices, required assets and missing decisions |
| 011 | Map and dungeon authoring | Walk a connected route, an alternate entrance and the return path |
| 012 | Bulk MZ database changes | Preview a batch, validate references and preserve existing IDs |
| 013 | World state and quest dependencies | Test out-of-order objectives, mutually exclusive outcomes and persistence after reload |
| 014 | Saves, performance and distribution | Load a prior save and measure a representative route. Check packaged resources only if deployment becomes a goal. |

Asset composition, AI assistance and a full drawing editor remain deferred. Personal play is the immediate goal. Publication is a separate owner decision.

## Project environments

- This repository owns reusable tooling, agent instructions, recipes and verification procedures.
- Use temporary Git fixtures for automated checks and disposable copies of the existing rpg-studio-playground for engine experiments. Preserve the original.
- my-first-rpg owns the MZ project, creative brief, setting, references, rules, assets, saves and adventure decisions. Install the Studio into that project separately. Bring reusable lessons back here and adopt updates explicitly. Never copy the playground wholesale.
