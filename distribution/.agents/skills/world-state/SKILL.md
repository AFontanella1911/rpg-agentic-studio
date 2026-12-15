---
name: world-state
description: Trace persistent choices, quest prerequisites and cross-event consequences in an RPG Maker MZ game before planning or checking a change.
---

# World state

Use the installed [command guide](../../../studio/world-state/README.md) from the game root. Read only the relevant decisions, then run `python3 studio/world-state/world_state.py scan`. This works before the game adopts a registry. Treat candidates as provisional when coverage is incomplete. Inspect only relevant sites in JSON. Never execute scripts to resolve a static gap.

1. For an existing registry, run validate, dependencies on the affected quest and impact on the changed fact. Follow common-event callers and inspect page priority, exact comparisons and repeat visits. For a first registry, propose the smallest entries using the shipped example, keeping game data in the game repository.
2. Give the owner a short action → visible consequence table. Label each claim observed, declared, unresolved or narrative judgment. A gate switch read proves a condition exists. A declared quest prerequisite describes intent. A script may hide another use. Whether closing the gate strands a character depends on alternate routes and needs a walk or design decision.
3. Identify the owner, readers, reserved IDs, default, lifetime, reset, migration, dialogue and unaffected control. Ask only about missing creative choices such as early discovery or irreversible refusal. Stop on unclear save meanings or conflicting requirements.
4. Use [game engineering](../game-engineering/SKILL.md) for the authorized Engineer handoff. Include allowed paths, expected changes, a failing route and recovery. Keep the game registry outside managed files. Rescan and compare readers and writers after integration.
5. Exercise both orders of discovery, repeated interactions, refusal and reconsideration, transfers and reloads. Record inputs, dialogue, map IDs and state at each checkpoint. Compare against expectations fixed before play. Report missing observations separately from wrong outcomes and leave acceptance to the owner.
