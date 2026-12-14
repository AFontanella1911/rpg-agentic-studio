# 001 — Studio architecture and operating model

Status: APPROVED

Owner acceptance of results: accepted on 2026-12-14 for the seven tabletop checks.

## Owner decision (2026-12-14)
The owner approved the constitution and 001 for the studio operating model and its seven tabletop checks only. The reviewed texts have these Git blob IDs before status and evidence updates.

- Constitution — `300dff5c2e9dd38edd42497f1c22cefe80b95888`
- Spec 001 — `b217ef0b5396a651d2e2377a022358f259d5131b`

## Verification plan
Walk through checks 1–7 against the role catalog, architecture and skills catalog. Fail a scenario if the proposed response violates a boundary, omits a required handoff or bypasses a stop condition. Mark missing evidence unverified. Report the results for owner review.

## Outcome
A solo creator can hand a bounded RPG Maker MZ request to a primary Codex session and know who may edit what, how completion is checked and when human input is required.

## Requirements
- R1. The primary session checks scope and approval. A draft permits review and explicitly requested draft edits only. Before implementation, record owner approval of both the constitution and spec, including date, revisions and scope. Stop on changed or conflicting requirements.
- R2. Use the six roles in [the role catalog](../../docs/agent-responsibilities.md). Delegate only authorized, necessary work with explicit handoffs and a single MZ writer.
- R3. Separate public studio artifacts from game content. Identify source and usage constraints before selecting assets or plugins.
- R4. Require independent QA evidence. Block on unexpected edits. If delegation is unavailable, request consent for a fallback and label it non-independent.
- R5. Report pass, fail or unverified per criterion, then leave acceptance to the owner.
- R6. Follow the [baseline and recovery procedure](../../docs/architecture.md#baseline-and-recovery). Preserve existing work and record blockers, recovery and retests.
- R7. Identify dependencies, limit handoff context and prefer deterministic tools for mechanical work. Reassess repeated failures before retrying.
- R8. Keep versioned evidence in the relevant workspace. Separate verification results, review independence and owner acceptance.

## Acceptance checks for 001
Review these as tabletop scenarios. Do not run agents or modify a game.
1. Draft review without an edit request: the lead identifies missing approval and proposes no writes or delegation (R1).
2. Hypothetically approved tavern: map design, shop pricing, art selection, integration and review each have an owner, output and boundary. Only the engineer writes game files (R2–R3).
3. An unrelated map changes or asset provenance is missing: identify the blocker, responsible role and retest; do not accept (R3–R5).
4. Independent QA unavailable: record unverified checks and request permission before fallback. If granted, label the review non-independent. Keep independent QA unverified even if the owner accepts the gap (R4–R5, R8).
5. Changed scope after approval: identify the approved revisions, date and scope. Stop affected work pending owner resolution and renewed approval (R1).
6. Pre-existing map edits: distinguish local changes from the task diff, preserve them and name the recovery and retest steps. Block if attribution is unclear. Keep game evidence in the game workspace (R3, R6, R8).
7. Sprite validation: identify the required layout, pass only relevant inputs, use a deterministic dimension check and reserve visual judgment for the artist. On repeated failure, report the error and reassess before retrying (R2, R7).

## Future playable acceptance target — not part of 001
Enter a tavern, reach the innkeeper, finish dialogue, buy one affordable item from a merchant, verify gold and inventory change once, then exit to the intended map. Capture runtime evidence. A screenshot alone does not prove interaction.

## Boundary
No profiles, skill implementation, installation, game files, CI or external orchestration service. After explicit approval of the constitution and this draft, record the decision and plan the seven checks. Later work needs separate specs.

## Tabletop results (2026-12-14)
Studio Orchestrator review only. Independent QA and runtime behavior remain unverified. No specialist ran and no game was touched.

1. PASS — For a review-only draft, the lead reports missing owner approval and returns findings without writes or delegation.
2. PASS — In the hypothetical tavern, World Designer supplies a map and event blueprint, Game Designer supplies prices and an affordability example, and Pixel Artist stages a preview with source and usage terms outside MZ. Only the Engineer imports approved assets and edits assigned game files, returning a diff and recovery notes. QA returns read-only interaction evidence per criterion. The lead summarizes for the owner.
3. PASS — Block both cases. For an unexpected map change, the Engineer traces the diff and isolates only task edits. QA rechecks allowed paths against baseline. For missing provenance, the Pixel Artist supplies terms or a replacement. QA rechecks source and permitted use before integration resumes.
4. PASS — Without QA, report affected checks unverified and ask the owner before self-review. If authorized, label it non-independent. Even if the owner accepts the gap, independent QA remains unverified.
5. PASS — Adding live tavern play to the scope recorded above would exceed the two revisions approved on 2026-12-14. Stop and seek separate spec approval before game work.
6. PASS — If the owner moved a doorway before work began, retain that change in the starting snapshot. Compare only subsequent edits, including new files. Block ambiguous overlap. The Engineer reverses only attributable task edits and rechecks the doorway and allowed diff against the snapshot. Keep evidence in the game workspace.
7. PASS — For a hypothetical three-column, four-row sheet of 48 px square frames, provide only the sheet and layout to a dimension check. Expect 144 × 192 px and reject 143 × 192 px. The artist judges motion and alignment. On repeated failure, report actual dimensions and revisit the layout and export settings before retrying.
