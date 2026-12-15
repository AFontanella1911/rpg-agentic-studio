# World state

Run from the MZ game root with Python 3.9 or later. These offline commands read project data and never run game code. Use the short output for triage and append --json for deterministic evidence.

```sh
python3 studio/world-state/world_state.py scan
python3 studio/world-state/world_state.py validate --json
python3 studio/world-state/world_state.py dependencies delivery
python3 studio/world-state/world_state.py impact clue_known --json
```

Scan works without a registry. It inventories named, referenced and reserved IDs within each System database range. Candidate lists exclude all three. Check manually for plugins, other databases and dynamic uses before allocation. Validate compares registered state against actual read and write sites. Unregistered state remains visible to scan. An ID with the same number in another namespace is independent.

Exit 0 means no detected issues within scope, 1 means confirmed conflicts and 2 means invalid input or incomplete coverage. Gaps take priority over conflicts and both lists are reported. Resolve conflicts and inspect gaps before relying on candidates or paths.

## Registry version 1

Use [example.json](example.json) as a synthetic design example. After authorization create docs/world-state.json with project-specific entries. Keep it in the game repository. Saves hold current values. Retain the same logical keys and bindings across revisions unless an explicit migration is approved.

- states maps each stable name to an ordered list of unique values, one default, an owner, readers (include the owner if it reads), persistence and reset descriptions. Use boolean values for switches and symbolic strings for variables.
- mz.consumers maps logical names to map:1/event:1 or common:1 locations. A common event owns its own direct references. Impact follows its callers. Use one binding per state under mz. A variable requires a one-to-one integer values mapping. A switch uses its ID. A local binding looks like `{"self":[1,1,"A"]}` for map, event and letter.
- transitions lists named edges with id, quest, from, to and requires. All prerequisites in one object must hold together. Separate transitions express alternatives. Graph queries follow declared dependencies across all alternatives and show one shortest reason path per result. They describe potential effects across states, without simulating a save.

## Evidence boundaries

Sites use one-based page numbers and zero-based command indices. Check map pages, common triggers, commands, literal ranges and variable operands. Scripts, active plugins, unsupported commands, recursive calls and indirect selections require review. The scanner covers System names, registered maps and CommonEvents. Other databases and runtime-only effects need their own checks. A read does not prove a particular branch will run.

For a proposed gate closure, inspect the gate's condition and its callers. Compare quest prerequisites against the registry. Walk all intended approaches before reporting that a destination is lost. For old saves compare original page precedence, including combined flags. Initialize the new state once before either reader and revisit after another save and load.
