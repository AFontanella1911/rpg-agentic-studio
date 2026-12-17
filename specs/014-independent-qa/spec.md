# 014 — Independent QA workflow

Implementation requested by the owner on 2026-12-17 under the [approved constitution](../../CONSTITUTION.md). Scope follows the owner's nine criteria, including a real isolated Engineer and QA trial, Studio instructions and MZ 013 upgrades. No game migration, release publication or human acceptance implied.

**Accepted on 2026-12-17.** The owner accepted AC1–AC9 at 155c32d and authorized merging into main. Qualification covers macOS with Codex CLI 0.177.4. Other platforms, browser playtests inside the scratch sandbox and real historical saves remain unverified. See [checks, qualification boundaries and evidence](checks.md).

## Plan

Define negative tests, then build a standard-library coordinator for one review per stable revision. Separate the writable lead from a fresh read-only QA CLI session. Collect actual command output in sandboxed snapshots. Keep corrections with the authorized writer. Package the workflow, run a deliberately failing transfer trial and verify again after correction.

| ID | Evidence |
|---|---|
| AC1 | Writable Orchestrator can coordinate and record results. |
| AC2 | Authorized Engineer performs and checks a scoped edit. |
| AC3 | Launch separate QA without changing the lead's permissions. |
| AC4 | Require OS sandbox, clean revision, isolated copy and unchanged source. |
| AC5 | Attempt a real denied write on a disposable project with a positive control. |
| AC6 | Engineer → QA failure → Engineer correction → fresh QA on new revision. |
| AC7 | Refuse unsupported PASS, stale results and incomplete evidence. |
| AC8 | Fresh install and upgrade from 013, existing tests and local edit protections. |
| AC9 | Document upgrade, reporting, limitations and changelog. |

The official [subagent policy](https://learn.chatgpt.com/docs/agent-configuration/subagents) specifies inheritance. Use [non-interactive sessions](https://learn.chatgpt.com/docs/non-interactive-mode) and [sandbox commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli) instead of relying on TOML overrides. Unsupported environments must return UNVERIFIED.
