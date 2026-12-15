# 009 — Validate the Studio through a first playable milestone

Status: ACCEPTED by the owner on 2026-12-15 at 1d46389 with verification gaps recorded below under the [constitution](../../CONSTITUTION.md). On 2026-12-14 the owner authorized AC1 of dba44cb for the permanent game repository, including local Git, Studio 008, initial notes, offline locked MCP dependencies without scripts and read-only verification. The Studio authorization covered setup only. Subsequent game work took place separately.

## Outcome

Use the distributed Studio in the separate game repository to take one owner-approved idea from a short brief to a playable result. Stop at the smallest meaningful interaction with a visible consequence. A complete adventure can follow in the game repository.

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

## AC1 evidence (2026-12-14)

PASS. A separate local Git repository preserves the original MZ 1.10.0 project on main and setup on 009-setup. Preview and installation used the accepted Studio commit d73e068. Bootstrap check and structure validation passed. All 1,312 original file hashes matched after setup. An initial aggregate comparison used a different sort order. Repeating with the original path ordering matched exactly.

The locked MCP dependencies installed offline with scripts disabled. The protected launcher returned the expected project and zero reference warnings. A fresh read-only Codex session read the game notes and specialist configurations and summarized the proposed interaction. No gameplay, delegated work or editor playtest was attempted. This was the AC1 setup check only.

## Retrospective and acceptance (2026-12-15)

The owner closed 009 following two game sprints. The retrospective inspected game main at 7ffebe6 read-only. No new playtest or specialist session ran during this review.

- AC2 PARTIAL. The game records an approved opening, a repeat interaction and alternate outcomes. The exact timing of the checks relative to authoring was not independently established.
- AC3 PARTIAL. The game records an accepted playtest. Native event pages implement the branching outcome. The visual update preserved the map data. Structure and Studio integrity checks passed. Writer attribution and a fresh runtime replay were not verified here.
- AC4 PARTIAL. The game records both routes and recovery of movement. Static reachability covered all 105 open cells. Independent QA and rejection of a deliberately wrong expectation remain unverified. The game also lists audio review as open.
- AC5 PASS. The owner played the milestone and reported positive results. The review found scene-specific identifiers, presentation and collision behavior coupled in one plugin. The next step is to guide reuse decisions before a second use case leads to duplication.

Acceptance closes this Studio milestone without treating unverified checks as passed. No follow-up game edits are authorized by this record.
