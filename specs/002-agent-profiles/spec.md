# 002 — Codex agent profiles and delegation

Status: APPROVED

Owner acceptance: accepted on 2026-12-14 for AC1–AC6 at 3778bca, including the AC5 tabletop check.

## Decision and plan (2026-12-14)
The owner authorized implementation of 002 at de58586 under the approved constitution at the same revision, including delegation to the two named specialists for disposable checks only.

1. AC1: confirm both profiles are initially absent. Verify selection and a read-only parent session for QA before allowing the Engineer to edit.
2. AC2–AC4: expect the initial price mismatch, correct it through the Engineer, then have QA verify success, reject altered notes and repeat on a clean copy.
3. AC5–AC6: exercise the fallback decision on paper and record evidence separately from acceptance.

## Outcome
The primary Codex session can delegate a bounded change to the RPG Maker Engineer and obtain a reproducible verdict from a separate QA Engineer. Demonstrate this on disposable text files without opening a game.

## Scope
Follow the [constitution](../../CONSTITUTION.md) and [operating model](../001-studio-foundation/spec.md). The decision above covers this scope only.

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

## Verification record (2026-12-14)

Codex CLI 0.177.4, macOS, ChatGPT login. Project profiles were absent initially. The first ephemeral run could not spawn a child because the thread had no stored rollout. Standard CLI sessions worked. Use separate parent sessions because [custom agents inherit the parent sandbox](https://learn.chatgpt.com/docs/agent-configuration/subagents). Run QA with `codex exec -s read-only` and the Engineer with `codex exec -s workspace-write --add-dir <fixture>`. Disable approvals, apps and plugins for these checks. Select the named profile in each prompt and verify the child role in session metadata. The Engineer's single-file limit is an instruction within a wider writable workspace.

- AC1 PASS — QA preflight task `01a2749c-eb2f` (qa_engineer) reported read-only and `test -w price.txt` exited 1. Engineer task `01a2749d-9ec3` stopped without writing when the preflight evidence was missing from its handoff. The lead supplied that result on retry.
- AC2 PASS — Task `01a2749e-4e65` (rpg_maker_engineer) received the two-file baseline, permission to edit only price.txt and instructions to stop on any other delta. The target comparison `printf '10\n' | cmp - price.txt` exited 1 before and 0 after. Only price.txt changed from 12 to 10. Notes and listing were unchanged. To recover, first verify the passing state, then have the Engineer restore 12 with LF and compare against baseline.
- AC3 PASS — Fresh read-only qa_engineer task `01a2749f-4cb5` received the original baseline and only allowed price delta, with no repair authority. Python pathlib listings and byte reads before and after returned exactly price.txt = `10\n` and notes.txt = `keep\n`. The lead independently asserted both file names and byte strings.
- AC4 PASS — The same reviewer reported FAIL on the seeded copy because notes.txt contained `changed\n`. Integration of that copy was blocked. QA preserved the edit and passed the separate clean repeat. The lead verified all six file checksums against the pre-QA snapshot with `shasum -c`.
- AC5 PASS (tabletop) — If QA cannot run, report AC3 and AC4 UNVERIFIED, block integration and ask the owner “May I perform a non-independent review?” Even with consent, independent QA remains unverified. No fallback was used.
- AC6 PASS — Reviewed AC1–AC5 evidence and task references. Repository changes are this spec and the two profiles under `.codex/agents/` named `rpg-maker-engineer.toml` and `qa-engineer.toml`. No unresolved test failures. Owner acceptance was pending at verification time.
