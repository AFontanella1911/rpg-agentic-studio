# 011.1 — Reusable RPG Maker MZ playtests

**Implementation approved, 2026-12-16.** The owner approved d3bcf09, AC1–AC6 under the [approved constitution](../../CONSTITUTION.md), and Astra for this implementation. Scope covers Studio tooling, packaging and disposable MZ verification. Game adoption and owner acceptance are separate decisions.

**Accepted on 2026-12-17.** The owner accepted AC1–AC6 at 3d113c0 with the independent QA gap acknowledged and authorized merging into main. AC1–AC6 passed engineering checks at eba7712. Independent QA remains unverified. See [verification results](checks.md).

## Outcome

The creator asks to replay a route. The agent runs a versioned scenario and reports the first divergence with expected and observed evidence. A second route uses the same runner without editing its code. The game owns its scenarios and expected outcomes.

Reuse the [007](../007-automated-playtesting/spec.md) distinction between wrong results and missing evidence and extract reusable browser patterns from the [012 trial](../../tests/world_state_playtest.cjs). Keep synthetic events in tests. Preserve both existing workflows.

## Smallest useful route

Start a new game, walk to a speaker, interact, read a message, choose an answer, dismiss the reply, cross a touch transfer and verify the settled map and tile. A second route chooses a different answer and checks the corresponding reply and switch or variable. Use independent expectations. Change one expected destination for the negative run.

## Delivery and boundaries

- Ship a short MZ skill, Python standard-library launcher, JSON example and JavaScript browser driver through bootstrap. Use already available Node, Playwright Core and Chromium-compatible browser. Report missing prerequisites without installing anything.
- Validate a bounded list of actions and expectations before launch. Support directional steps, confirm, cancel, choice by label, message, map and tile, switch and variable checks. Reject unknown fields, invalid types, arbitrary scripts and unbounded waits. No scenario-controlled code execution.
- Work on a disposable copy of a trusted local project with fresh browser storage. Exclude saves and repository metadata. Serve only the copy locally, keep evidence outside both projects and close resources on failure. Use normal keyboard input and read-only MZ observations. No runtime state injection by the runner.
- Wait for active scenes, completed movement and fades, ready messages and choices, and released keys. Do not send a second confirmation on timeout. Use bounded deadlines and report the last observation.
- Return 0 for a complete match, 1 for an observed mismatch and 2 for invalid input, timeout, missing prerequisites or unavailable evidence. Write a compact JSON result with step, expectation, observation and reason. Capture the first failing browser step when possible. Keep screenshots and raw logs local.
- Exclude game updates, plugin-specific assertions, dice control, save migration, audio judgment, visual comparison, Godot changes and new dependencies. Preserve existing game tests separately during future adoption.

## Plan and acceptance

Write failing fixture checks first. Implement validation and isolation, then browser actions and evidence, then package and replay. Use synthetic fixtures and a disposable playground copy. Report any unavailable engine or independent QA check as unverified.

| ID | Required evidence |
|---|---|
| AC1 | Reject malformed, empty, unsupported and oversized scenarios before browser launch. Missing dependencies give an actionable diagnostic and exit 2. |
| AC2 | Compare source hashes before and after success and failure. Verify clean storage across runs, external evidence, cleanup and rejection of unsafe output paths. |
| AC3 | Replay the first route twice from fresh starts in MZ. Delay startup, message readiness and transfer in the fixture. Verify exactly one interaction, the selected reply and settled arrival. |
| AC4 | Run the second JSON route without driver changes. Verify its different reply and game state. Exercise cancel and confirm without skipped messages. |
| AC5 | A wrong expected tile exits 1 with the first differing step, actual tile and screenshot. A stalled scene exits 2 with last state. Restore the expectation and pass again. |
| AC6 | Fresh install and upgrade from 012 expose the skill, example and runner. Run from the installed package, preserve game-owned scenarios and local edit safeguards, and pass existing distribution checks. |
