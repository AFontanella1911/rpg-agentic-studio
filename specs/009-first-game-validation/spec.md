# 009 — Validate the Studio through a first playable milestone

Status: DRAFT for discussion under the [constitution](../../CONSTITUTION.md). No game edits, installation or delegation authorized.

## Outcome

Use the distributed Studio in my-first-rpg to take one owner-approved idea from a short brief to a playable result. Stop at the smallest meaningful interaction with a visible consequence. A complete adventure can follow in the game repository.

## Plan and acceptance checks

| ID | Work | Evidence |
|---|---|---|
| AC1 | The owner creates a fresh project in MZ. Confirm the separate game root and baseline. With authorization, preview and install the accepted Studio revision and open a fresh session there. | Record the pinned revision, successful bootstrap check, project validation and unchanged pre-existing game files. Stop on conflicts. |
| AC2 | Use the [brief template](../../distribution/studio/templates/project-brief.md) in the game workspace. Agree on a starting point, player action, visible outcome and one alternate or repeat interaction. | The owner approves the game milestone and scope. Define expected observations and failure cases before authoring. |
| AC3 | With game authorization, the Engineer implements the approved interaction. Prefer existing assets and native events where suitable. | Inspect the scoped diff and project checks. From a new game, reach the interaction through normal inputs and observe the expected consequence. |
| AC4 | Repeat the route from a clean start and test the alternate or repeat interaction. Have independent read-only QA review the evidence. | Record inputs, actual outcomes and discrepancies. Check that the route distinguishes the intended consequence from a deliberately wrong expectation. Report unavailable checks as unverified. |
| AC5 | Give the owner a short playtest route and review the process. | Record the owner's game feedback separately from Studio acceptance. Capture reusable friction and identify any justified follow-up, including the option to continue game work without new tooling. |

## Boundaries

Keep the brief, setting, maps, rules, plugins, assets, saves and raw playtest evidence in the game workspace or private evidence storage. Only reusable findings and verification status belong here. No new roles, frameworks or plugin requirements are proposed. Scope any necessary tooling changes separately.
