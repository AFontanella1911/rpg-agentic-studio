# 012 verification — 2026-12-15

The owner approved d28dcae. Studio package 0ff0bf0 and browser checks da5c4b2 are on branch 012-world-state. The first five tests failed before the new command and example existed. The final suite passed 52 tests with zero skips, including eight world-state cases, existing 007 and 011 regressions and package checks. Independent QA is unverified. The owner accepted the milestone at 1df7af8 on 2026-12-15.

## Evidence by criterion

| Criterion | Result | Observation |
|---|---|---|
| AC1 | PASS | Named switch 3 and unnamed referenced IDs were excluded from candidates. A second writer to switch 12 produced a conflict. The unrelated clock still responded after completion. |
| AC2 | PASS | Direct acceptance and refusal followed by repeat refusal and reconsideration reached the active state. The witness distinguished an unsolicited encounter, an active request and a refusal. Leaving the initial choice kept the default state. |
| AC3 | PASS | The witness-first route persisted the early clue across reload and refusal. An active request without a clue produced “Any news?”. After reporting once both speakers acknowledged completion and the player moved south. |
| AC4 | PASS on simulated legacy saves | Four saves were created with menu inputs under the older event layout. After Continue, the first reader on map 2 resolved neither flag to 0, A to 2, B to 1 and A+B to 2. Current saves preserved an early clue, reconsideration and completion. Fresh contexts started at zero. |
| AC5 | PASS | The seeded fault returned 1 at step 3 with “Already delivered” instead of “Any news?”. Truncating before that step returned 2 for missing evidence. The restored direct route returned 0. |
| AC6 | PASS | Installed 0ff0bf0 fresh and upgraded from 957d619 in temporary projects. Both passed bootstrap check, preserved pre-existing game files and ran all four commands. Existing package and regression tests passed. |
| AC7 | PASS | Scan without a registry caught a page condition, ranged write, comparison operands, message reference, common trigger, nested call and scoped self switch. Recursive calls, indirect selection and script uses returned 2. Hash-equivalent byte snapshots covered all four operations. |
| AC8 | PASS | Variable 12 and switch 12 coexisted. Rejected a duplicate binding, unknown prerequisite, bad default or target, duplicate JSON key and unsupported version. A plugin command plus writer conflict reported both with status 2. |
| AC9 | PASS | Follow-up → delivery → clue worked upstream. Impact traced the reverse direction, included event sites and excluded the unrelated control. Common callers propagated to a second event. A cycle terminated and repeated JSON agreed. |
| AC10 | PASS by installed walkthrough | On both installation paths the pre-existing registry survived byte for byte. The installed skill guided the gate review below. |

### Gate review

- Observed in the fixture: map 2, event 1, page 1 reads switch 5 in its second condition.
- Declared in the registry: the accept transition requires gate_open. The keeper also reads the delivery variable.
- Unresolved by this evidence: whether the route has another entrance. Walk the intended approaches before deciding whether closing the gate strands a character.

## Reproduce

Run `python3 -m unittest discover -s tests -v` in the existing Studio test environment. See [static and distribution cases](../../tests/test_world_state.py), the [skill](../../distribution/.agents/skills/world-state/SKILL.md) and [CLI guide](../../distribution/studio/world-state/README.md).

The optional [browser harness](../../tests/world_state_playtest.cjs) uses an existing local Playwright Core and Chrome installation and a disposable copy of the stock MZ playground with a walkable start at (8,6), People1 and no enabled plugins. It supplies synthetic JSON responses in memory and drives keyboard input. Use a fresh browser context per scenario. Save logs outside Studio. Example from the repository root:

```sh
node tests/world_state_playtest.cjs "$fixture" "$playwright_core" "$chrome" direct > "$evidence/direct.log"
python3 tests/check_world_trace.py < "$evidence/direct.log"
```

Repeat the browser command for decline, early, old, oldA, oldB and oldAB. All seven routes passed. The optional fault route intentionally fails. Feed its output or the first three lines of the direct trace into the [offline checker](../../tests/check_world_trace.py) for the wrong and incomplete cases. The checker uses 007 comparison logic and separate direct-route expectations.

The first browser attempts sampled map zero during startup, confirmed dialogue before its wait ended and checked the menu during scene replacement. Waiting for an active map, settled messages and ready menus resolved these harness failures. The synthetic migration uses a one-time common event with two literal script conditions reading the original event's self switches. That is a deliberate static coverage gap. The read-only scanner flags script conditions and never runs them. The browser test exercises migration in the engine. Real projects need their own mapping and approval.
