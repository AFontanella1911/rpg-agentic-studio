# Roadmap

## Current state

The owner accepted 001, 002 and [003](../specs/003-studio-distribution/spec.md). AC1–AC6 passed on simulated projects. A fresh Codex CLI session discovered the installed profiles and ran the skill. 004 subsequently verified delegation and independent QA on simulated data. Real MZ execution remains unverified.

## 004 verification

[004](../specs/004-mz-mcp-integration/spec.md) is in progress. Redseb 1.4.0 passed simulated NPC creation, QA isolation and recovery. Next, create a licensed playground and test a visible NPC, rendering, movement, dialogue and recovery on a disposable copy.

For 005, evaluate a reusable CTB plugin before considering custom work. No plugin has been selected.

## Milestones

| ID | Status | Scope | Exit evidence |
|---|---|---|---|
| [001](../specs/001-studio-foundation/spec.md) | Accepted | Studio architecture and operating model | Walk through a scoped task and a blocked task |
| [002](../specs/002-agent-profiles/spec.md) | Accepted | Codex profiles and delegation | Observe developer and independent QA on a disposable change; add other roles on demand |
| [003](../specs/003-studio-distribution/spec.md) | Accepted | Studio distribution, skills and bootstrap | Verify pinned install, local edit detection and isolated validation |
| [004](../specs/004-mz-mcp-integration/spec.md) | In progress | MZ MCP integration | Prove scoped write, render, playtest and recovery |
| 005 | Planned | Plugin and asset discovery | Compare a native option and a candidate with cost and license |
| 006 | Planned | Pixel art pipeline | Import one validated sprite and inspect movement |
| 007 | Planned | Automated playtesting | Catch a deliberately broken exit in a disposable copy |
| 008 | Planned | RPG design knowledge | Verify one reproducible d20 check and CTB example |
| 009 | Planned | End-to-end validation | Play the tavern scenario and inspect evidence |

## Project environments

Keep three separate repositories. This studio owns tools and recipes. Use disposable temporary Git projects for automated checks, installed through the normal bootstrap. Once MZ is available, create rpg-studio-playground in the editor as a reusable experimental project for MCP, plugins, assets and playtests. Use disposable copies for risky trials. Keep my-first-rpg separate for the actual game. Promote verified procedures through the studio, never copy the playground wholesale.

Start the separate game after 004 if the integration works. Attempt the tavern early with stock assets; do not wait for every capability. Use 009 as the repeatable regression milestone.
