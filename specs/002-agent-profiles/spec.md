# 002 — Codex agent profiles and delegation

Status: DRAFT

Owner approval: pending

## Outcome
The primary Codex session can delegate a bounded change to the RPG Maker Engineer and obtain a reproducible verdict from a separate QA Engineer. Demonstrate this on disposable text files without opening a game.

## Scope
Follow the [constitution](../../CONSTITUTION.md) and [operating model](../001-studio-foundation/spec.md). This draft authorizes review only. Before implementation, record owner approval of the applicable revisions and scope, confirm delegation authority and write a short plan with the expected initial failures.

Limit profile work to the two specialists under `.codex/agents/`. The Studio Orchestrator remains the primary session. Exclude other profiles, skills, bootstrap, MCP, installation, paid services and game changes.

## Requirements
- R1. The lead verifies that Codex can select each project profile. Record the tested environment, profile names and effective permissions. Distinguish runtime restrictions from instructions. Stop if read-only QA cannot be enforced.
- R2. The lead gives each specialist a separate [handoff](../../docs/agent-responsibilities.md#handoff-contract) with only relevant context. Include the baseline, expected result and stop conditions. Neither specialist may delegate further.
- R3. The Engineer alone writes the assigned fixture file. Return changed paths, diff, reproducible checks and recovery steps. Preserve pre-existing edits and stop on unexpected changes.
- R4. QA independently inspects the actual result against the baseline and criteria. Use deterministic comparisons for exact content and changed paths. Report commands, observations and a verdict per criterion without editing or repairing anything.
- R5. The lead blocks on unexpected edits or failed checks. If delegation is unavailable, mark dependent checks UNVERIFIED and request owner consent before any single-session review. Such a review cannot establish independent QA.
- R6. The lead records sanitized evidence with this spec, including distinct task references, changed paths, verdicts and unresolved issues. Only the owner accepts the result.

## Acceptance checks after approval
Use an isolated disposable directory. Start with two one-line UTF-8 files ending in LF. The file `price.txt` contains `12` and `notes.txt` contains `keep`. Capture both files and the directory listing before delegation. The target price is `10`. No additional files are allowed in the fixture.

| ID | Requirements | Required observation |
|---|---|---|
| AC1 | R1, R2 | Show both project profiles selected in distinct tasks, the effective QA read-only restriction and the two scoped handoffs. |
| AC2 | R2, R3 | The initial price comparison fails. The Engineer changes only the price to 10 and returns a diff and recovery steps. |
| AC3 | R4 | Separate QA reproduces the passing price, notes and file-list checks. The fixture is identical before and after QA. |
| AC4 | R3, R4, R5 | On a fresh disposable copy of the passing result, the lead seeds a changed notes line as test setup. Give QA the original baseline. QA flags the unexpected edit and the lead blocks integration. Preserve the edit and repeat on a clean copy. |
| AC5 | R5, R6 | Walk through unavailable QA. Show the UNVERIFIED verdict and consent request. Any authorized fallback stays labeled non-independent. |
| AC6 | R6 | Report PASS, FAIL or UNVERIFIED for AC1–AC6 with supporting observations. Separate the expected rejection in AC4 from the passing run and leave acceptance pending. |

AC1–AC4 require observed execution. AC5 is a tabletop check. AC6 reviews the evidence record. A profile file alone cannot demonstrate delegation.
