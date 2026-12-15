# 012 — World state and quest dependencies

**ACCEPTED by the owner on 2026-12-15 at 1df7af8.** The owner authorized merging 012 into main. Independent QA remains unverified. Game adoption requires a separate decision. See [checks and remaining limits](checks.md).

**Implementation approval, 2026-12-15.** The owner approved d28dcae, AC1–AC10, and Astra for implementation on `012-world-state` under the [approved constitution](../../CONSTITUTION.md). Scope covers Studio distribution, synthetic fixtures and disposable MZ checks.

## Outcome

The creator describes what a character should remember and what changes elsewhere. The agent returns a short table of player actions and visible consequences, identifies any unresolved story decisions and verifies the approved routes. The creator can review the behavior without assigning database IDs or editing event pages.

Start with one synthetic request across two native RPG Maker MZ maps. A keeper asks about a missing delivery. A witness knows where it went. The player can speak to either first, refuse, change their mind and return after saving. Each route must leave the player free to move between maps.

## Fixture rules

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

## Studio deliverables

### One world-state skill

Ship `.agents/skills/world-state/SKILL.md` in the MZ kit. Use it when a choice affects another event, a quest has prerequisites or an existing fact changes meaning. Link it from the installed instructions and reuse game-engineering for ownership, save compatibility and the Engineer handoff.

1. Read the brief and relevant game decisions. Scan the project even if the registry has yet to be created. Trace existing consumers before proposing a new fact.
2. Show the creator a short consequence table. Separate observed references, declared dependencies, unresolved technical references and narrative judgments. For example, an event reading a gate switch is observable. Whether closing the gate strands a character requires review of available routes.
3. Propose the smallest registry change, conflicting IDs, affected dialogue, save implications and repeatable player routes. Ask only for missing creative decisions. After game authorization, give the Engineer the agreed delta and checks.
4. Rescan after integration. Compare the observed readers and writers with the plan. Exercise an affected route and an unrelated interaction. Keep private story content in the game repository.

### Game-owned JSON registry

Use `docs/world-state.json` in each adopting game. The installer ships a synthetic example under `studio/world-state/` and leaves creation and updates of the game file to approved game work. Store design rules and bindings here. MZ owns current values in each save. The game runs without the registry or Python.

Use stable logical keys for quests, independent facts and consumers. Record the allowed values, initial value, owner, readers, persistence and reset rule for each state. A transition names its source, target and required facts. Conditions within one transition must all hold. Represent alternative paths as separate transitions. Keep MZ numeric bindings and event locations in a dedicated section. For example, this fragment describes the reporting step and its two inputs.

```json
{
  "version": 1,
  "transitions": [
    {
      "id": "report_delivery",
      "quest": "delivery",
      "from": "active",
      "to": "complete",
      "requires": {"clue_known": true}
    }
  ],
  "mz": {
    "delivery": {"variable": 12, "values": {"unasked": 0, "declined": 1, "active": 2, "complete": 3}},
    "clue_known": {"switch": 12}
  }
}
```

The switch and variable above use separate namespaces. Scope self switches by map, event and letter. Preserve existing assignments across revisions. Reject unknown schema versions and report missing or ambiguous bindings before proposing edits.

### One read-only Python command

Use `python3 studio/world-state/world_state.py` from the installed game root. Keep graph traversal and registry validation independent of MZ parsing in `mz.py`. Use the standard library. Support the following subcommands.

| Command | Question | Required result |
|---|---|---|
| `scan` | Which IDs are already in use? | List named, reserved and referenced switch and variable IDs, their read/write sites, unresolved uses and candidate IDs within the configured ranges. Work without a registry. |
| `validate` | Do the declared rules match the project? | Identify duplicate keys or bindings, dangling references, invalid defaults and transitions, unexpected writers and missing or undeclared consumers. Point to both sides of each conflict. |
| `dependencies delivery` | What does this quest depend on? | Trace prerequisites upstream. Show the transition and evidence for each edge, including indirect prerequisites. |
| `impact clue_known` | What needs review if this fact changes? | Trace downstream to affected transitions, quests, events and maps. Show a reason path for each result, deduplicate results and flag incomplete coverage. |

Scan database names, map event page conditions, common event triggers and native commands in map and common events. Cover conditional branches, switch and variable writes including ranges, variable operands, self switches and direct common-event calls. Preserve map, event, page and command locations where applicable. Follow calls with cycle protection. Flag scripts, plugin commands, indirect references and unsupported data as unresolved. Never execute project code. A candidate ID is provisional whenever references remain unresolved. The analyzer never reserves IDs or edits project files.

Return a concise summary by default and stable, sorted evidence via `--json`. Use exit 0 for a complete result, 1 for confirmed conflicts and 2 for invalid input or incomplete coverage. When both conflicts and gaps occur, return 2 and list both. Cycles must terminate traversal. A revisit loop alone does not establish an impossible quest.

### Runtime and distribution

Reuse the [007 playtest pattern](../007-automated-playtesting/spec.md) and existing validation tools. Compare state and dialogue observations against expectations defined independently before the run. Distinguish the first mismatch from missing evidence. Use the existing checker where sufficient.

Ship the skill, example, usage guide and analyzer through the MZ installer. Use synthetic fixtures and authorized disposable copies for changes. Defer full quest simulation, journal and editor UI, new roles, runtime plugins, external dependencies and other engine integrations.

## Plan and acceptance checks

After approval, define failing registry, scan and graph fixtures plus expected dialogue and failing traces. Implement the analyzer and skill, then exercise the installed package on a native two-map fixture and prior saves. Test faults and recovery. Use normal inputs after starting or loading. Observe state without forcing outcomes.

| ID | Failure to demonstrate | Passing evidence |
|---|---|---|
| AC1 | A reserved ID appears unused or a second event writes the same fact. | Identify the conflict before edits. Record the chosen IDs, owners and readers. Verify an unrelated event still works. |
| AC2 | Both refusal and acceptance dialogue appear after reconsideration. | Compare direct acceptance with refusal, repeat refusal and later acceptance. Cross maps after each decision. Both speakers reflect exactly one current outcome. |
| AC3 | Early exploration loses the clue or completes an unaccepted request. | Play witness-first and keeper-first routes. Test an early clue followed by refusal and reconsideration. Block completion with either prerequisite missing. Report once, revisit both speakers and verify movement. |
| AC4 | A reload erases a decision or replays migration over completed progress. | Load prior saves for all four old flag combinations, including a first read on the second map. Save and reload after reconsideration, early discovery and completion. Start fresh to check isolation. |
| AC5 | A plausible but incorrect dialogue or missing observation produces a pass. | Detect a seeded wrong branch and a truncated trace separately. Restore the fixture and repeat the same route successfully. Capture visible dialogue, state, inputs and map IDs. |
| AC6 | Updating the kit changes game-owned content or breaks previous workflows. | Verify fresh MZ install and upgrade from 011, managed checksums, unchanged game files, 007 and 011 regressions and the existing package suite. |
| AC7 | A blank name hides a ranged write or a script is treated as fully analyzed. | Scan without a registry. Catch a page condition, variable operand, ranged write and nested common-event read. Exclude referenced IDs from candidates. Report an opaque script and a recursive call safely. Compare file hashes before and after all commands. |
| AC8 | The registry accepts a broken transition or confuses IDs across namespaces. | Accept switch 12 and variable 12 together. Reject a duplicate switch binding, missing prerequisite, unknown schema version and impossible target value. Check diagnostics, exit codes and repeatable JSON. |
| AC9 | Impact misses an indirect consumer or includes an unrelated quest. | Add a second synthetic quest requiring delivery completion and an unrelated control. Trace the second quest upstream to the clue and the clue downstream to both quests. Verify reason paths, cycle termination and exclusion of the control. |
| AC10 | The agent presents a story assumption as a verified consequence. | Walk through a proposed gate closure with the installed skill. Identify the actual switch reader, the declared dependency and the route needing human or runtime review. Verify both fresh install and upgrade preserve an existing game registry byte for byte. |

Report pass, fail or unverified per criterion, with the tested revisions and evidence location. Keep private captures and saves outside Studio. Record independent QA and human acceptance separately.

## Verification scope

Use two linked quests and a control in static analysis and one playable quest across two maps. First establish negative tests for scans, registry conflicts, graph paths and dialogue traces. Then implement and distribute the skill and CLI. Exercise the installed package, play the normal routes and prior saves, and record gaps separately from acceptance.
