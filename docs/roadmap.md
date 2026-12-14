# Roadmap

## Current state

The owner accepted 001 and 002. [003](../specs/003-studio-distribution/spec.md) passed AC1–AC6 on simulated projects. Live Codex discovery and independent QA remain unverified. Owner acceptance is pending.

## Decisions for 003

The creator makes a separate game project in RPG Maker MZ. Install only game development resources into its root. Use disposable simulated projects for initial checks.

Use explicit file mappings for pinned installs. Reserve MCP integration for 004. Real MZ validation remains pending.

## Milestones

| ID | Status | Scope | Exit evidence |
|---|---|---|---|
| [001](../specs/001-studio-foundation/spec.md) | Accepted | Studio architecture and operating model | Walk through a scoped task and a blocked task |
| [002](../specs/002-agent-profiles/spec.md) | Accepted | Codex profiles and delegation | Observe developer and independent QA on a disposable change; add other roles on demand |
| [003](../specs/003-studio-distribution/spec.md) | Awaiting acceptance | Studio distribution, skills and bootstrap | Verify pinned install, local edit detection and isolated validation |
| 004 | Planned | MZ MCP integration | Prove scoped write, render, playtest and recovery |
| 005 | Planned | Plugin and asset discovery | Compare a native option and a candidate with cost and license |
| 006 | Planned | Pixel art pipeline | Import one validated sprite and inspect movement |
| 007 | Planned | Automated playtesting | Catch a deliberately broken exit in a disposable copy |
| 008 | Planned | RPG design knowledge | Verify one reproducible d20 check and CTB example |
| 009 | Planned | End-to-end validation | Play the tavern scenario and inspect evidence |

Start the separate game after 004 if the integration works. Attempt the tavern early with stock assets; do not wait for every capability. Use 009 as the repeatable regression milestone.
