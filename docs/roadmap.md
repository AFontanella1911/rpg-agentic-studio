# Roadmap

## Current state

[010](../specs/010-multi-engine-efficiency/spec.md) is in verification on feature/godot-engine-support. [Evidence and remaining checks](../specs/010-multi-engine-efficiency/checks.md). No game migration or owner acceptance yet.

The owner accepted 001 through [006 A–C](../specs/006-rpg-asset-studio/spec.md). AC1–AC5 passed, including browser and bulk PNG comparison, four-direction movement and recovery on a disposable playground copy. The original playground has no studio installation. The game repository owns creative direction and adoption decisions.

## Planning for 007

Choose a small exit scenario, the expected destination and a reproducible way to break the transfer on a disposable copy. Verify that the test detects the defect and passes after restoration. No 007 spec has been approved.

## Asset Studio proposals

Prioritize bulk classification, sprite sheet extraction and conversion, then improved background removal. Later candidates include palette replacement, small manual touch-ups, composition and AI assistance. Defer a full drawing editor. These proposals require separate scope approval.

## Milestones

| ID | Status | Scope | Exit evidence |
|---|---|---|---|
| [001](../specs/001-studio-foundation/spec.md) | Accepted | Studio architecture and operating model | Walk through a scoped task and a blocked task |
| [002](../specs/002-agent-profiles/spec.md) | Accepted | Codex profiles and delegation | Observe developer and independent QA on a disposable change; add other roles on demand |
| [003](../specs/003-studio-distribution/spec.md) | Accepted | Studio distribution, skills and bootstrap | Verify pinned install, local edit detection and isolated validation |
| [004](../specs/004-mz-mcp-integration/spec.md) | Accepted | MZ MCP integration | Prove scoped write, render, playtest and recovery |
| [005](../specs/005-plugin-asset-discovery/spec.md) | Accepted | Plugin and asset discovery | Compare a plugin and an asset with native or included options, cost and terms |
| [006](../specs/006-rpg-asset-studio/spec.md) | Accepted | RPG Asset Studio | Compare browser and bulk output and inspect a walking sprite in MZ |
| 007 | Next | Automated playtesting | Catch a deliberately broken exit in a disposable copy |
| 008 | Planned | RPG design knowledge | Verify one reproducible d20 check and CTB example |
| 009 | Planned | End-to-end validation | Play the tavern scenario and inspect evidence |

## Project environments

Keep three separate repositories. This studio owns tools and recipes. Use disposable temporary Git projects for automated checks, installed through the normal bootstrap. Once MZ is available, create rpg-studio-playground in the editor as a reusable experimental project for MCP, plugins, assets and playtests. Use disposable copies for risky trials. Keep my-first-rpg separate for the actual game. Promote verified procedures through the studio, never copy the playground wholesale.

Start the separate game after 004 if the integration works. Attempt the tavern early with stock assets; do not wait for every capability. Use 009 as the repeatable regression milestone.
