# Roadmap

## Current state

The owner accepted 001 and 002. Next is planning for 003. Its specification has not been drafted or approved.

## Open decisions for 003

- Choose a first reusable procedure from the [skills catalog](skills-catalog.md). Candidate Python checks include validating MZ project structure and references between data files.
- Decide which studio files a separate game project needs and how to preview a pinned revision and detect local edits before copying files.

## Milestones

| ID | Status | Scope | Exit evidence |
|---|---|---|---|
| [001](../specs/001-studio-foundation/spec.md) | Accepted | Studio architecture and operating model | Walk through a scoped task and a blocked task |
| [002](../specs/002-agent-profiles/spec.md) | Accepted | Codex profiles and delegation | Observe developer and independent QA on a disposable change; add other roles on demand |
| 003 | Next | Skills and project bootstrap | Preview a pinned install and detect local edits |
| 004 | Planned | MZ MCP integration | Prove scoped write, render, playtest and recovery |
| 005 | Planned | Plugin and asset discovery | Compare a native option and a candidate with cost and license |
| 006 | Planned | Pixel art pipeline | Import one validated sprite and inspect movement |
| 007 | Planned | Automated playtesting | Catch a deliberately broken exit in a disposable copy |
| 008 | Planned | RPG design knowledge | Verify one reproducible d20 check and CTB example |
| 009 | Planned | End-to-end validation | Play the tavern scenario and inspect evidence |

Start the separate game after 004 if the integration works. Attempt the tavern early with stock assets; do not wait for every capability. Use 009 as the repeatable regression milestone.
