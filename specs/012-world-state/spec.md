# 012 — World state and quest dependencies

**DRAFT for owner review, 2026-12-15.** The owner authorized Astra to prepare this proposal after accepting 011. Baseline: local main at 957d619. Implementation requires explicit approval of a revision under the [constitution](../../CONSTITUTION.md). Game adoption and acceptance are separate decisions.

## Outcome

The creator describes what a character should remember and what changes elsewhere. The agent returns a short table of player actions and visible consequences, identifies any unresolved story decisions and verifies the approved routes. The creator can review the behavior without assigning database IDs or editing event pages.

Start with one synthetic request across two native RPG Maker MZ maps. A keeper asks about a missing delivery. A witness knows where it went. The player can speak to either first, refuse, change their mind and return after saving. Each route must leave the player free to move between maps.

## Proposed rules for review

| Action | Required state | Visible result and state change |
|---|---|---|
| Ask the keeper | Unasked | Offer the request. Leaving the conversation preserves the current state. |
| Decline or decline again | Unasked or declined | The keeper remembers the refusal and offers reconsideration on return. |
| Accept or reconsider | Unasked or declined | The request becomes active. An earlier clue still counts. |
| Speak to the witness | Any | Give the clue once. Use different dialogue for an active request, a prior refusal and an unsolicited encounter. Repeats acknowledge the earlier conversation. |
| Return without the clue | Active | The keeper asks for news. Completion remains unavailable. |
| Report the clue | Active and clue known | Complete the request exactly once. Both speakers acknowledge the outcome on later visits. |

These are fixture choices. Confirm the equivalent rules with the game owner before applying them to a story. In particular, ask whether early discovery counts, whether a refusal can be reversed and which action closes the request.

## Native state and save compatibility

Use the [engineering guidance](../../distribution/.agents/skills/game-engineering/SKILL.md) and [architecture notes](../../distribution/studio/templates/architecture.md). Keep a self switch for event-local presentation. Once several events need a fact, record its single writer, consumers, lifetime, defaults and reset rule in the game workspace.

- The keeper owns one named variable with mutually exclusive values for unasked, declined, active and complete. The witness owns a separate clue switch. Both persist through transfers and saves. A new game initializes both. Neither resets on a repeat visit.
- Use native event pages and conditional branches. Check exact values for mutually exclusive dialogue and verify page priority. Completed dialogue takes precedence over the clue and active responses. Flag unknown values or impossible combinations for review.
- Inspect the target database, map pages, common events and known plugin usage before reserving IDs. Report dynamic references and unknown consumers. A blank database name alone cannot establish that an ID is free.
- For a previous save, resolve old event-local choices before either map first reads shared state. Propose a one-time migration only when needed. In the fixture, neither flag means unasked, refusal alone means declined, acceptance alone means active and both mean active after reconsideration. Preserve the old event's effective page priority. Track initialization separately if zero is ambiguous. Reloading must never overwrite later progress. Stop for owner direction when prior meanings conflict or cannot be recovered.

## Proposed Studio deliverables

1. Extend the existing game-engineering guidance with a compact example covering state ownership, allowed transitions, prerequisites and observable routes. Keep dialogue, actual IDs and save decisions game-owned.
2. Reuse the [007 playtest pattern](../007-automated-playtesting/spec.md) and existing validation tools. Provide a small deterministic Python check for recorded state and dialogue observations only where the current checker cannot express the assertions. Bind expectations to the approved fixture independently of the observed run. Report the first failing step and distinguish missing evidence from a mismatch.
3. Ship the MZ guidance and any required checker through the existing installer. Limit automated mutations to synthetic fixtures and authorized disposable copies. Defer a general quest engine, journal UI, new runtime plugins, reward systems and changes to other engines.

## Plan and acceptance checks

After approval, define expected dialogue and failing traces first. Then prepare the native two-map fixture and prior saves, run normal player routes, test faults and recovery, and verify distribution. Use normal inputs after starting or loading. Observe state without forcing outcomes.

| ID | Failure to demonstrate | Passing evidence |
|---|---|---|
| AC1 | A reserved ID appears unused or a second event writes the same fact. | Identify the conflict before edits. Record the chosen IDs, owners and readers. Verify an unrelated event still works. |
| AC2 | Both refusal and acceptance dialogue appear after reconsideration. | Compare direct acceptance with refusal, repeat refusal and later acceptance. Cross maps after each decision. Both speakers reflect exactly one current outcome. |
| AC3 | Early exploration loses the clue or completes an unaccepted request. | Play witness-first and keeper-first routes. Test an early clue followed by refusal and reconsideration. Block completion with either prerequisite missing. Report once, revisit both speakers and verify movement. |
| AC4 | A reload erases a decision or replays migration over completed progress. | Load prior saves for all four old flag combinations, including a first read on the second map. Save and reload after reconsideration, early discovery and completion. Start fresh to check isolation. |
| AC5 | A plausible but incorrect dialogue or missing observation produces a pass. | Detect a seeded wrong branch and a truncated trace separately. Restore the fixture and repeat the same route successfully. Capture visible dialogue, state, inputs and map IDs. |
| AC6 | Updating the kit changes game-owned content or breaks previous workflows. | Verify fresh MZ install and upgrade from 011, managed checksums, unchanged game files, 007 and 011 regressions and the existing package suite. |

Report pass, fail or unverified per criterion, with the tested revisions and evidence location. Keep private captures and saves outside Studio. Record independent QA and human acceptance separately.

## Open decisions

Review the fixture rules, proposed legacy mapping and the scope of the observation check. Decide whether this two-map example is sufficient for 012. Multi-quest dependencies and irreversible branching can follow when a game requires them.
