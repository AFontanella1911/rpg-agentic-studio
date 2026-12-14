# 001 — Studio architecture and operating model

Status: DRAFT
Approval: pending

## Outcome
A solo creator can hand a bounded RPG Maker MZ request to a primary Codex session and know who may edit what, how completion is checked and when human input is required.

## Requirements
- R1. The primary session checks scope and approval. A draft permits review, not implementation.
- R2. Use the six roles in [the role catalog](../../docs/agent-responsibilities.md). Assign only necessary work with explicit handoffs and a single MZ writer.
- R3. Separate public studio artifacts from game content. Identify source and usage constraints before selecting assets or plugins.
- R4. Require independent QA evidence. Block on unexpected edits. If delegation is unavailable, request consent for a fallback and label it non-independent.
- R5. Report pass, fail or unverified per criterion, then leave acceptance to the owner.

## Acceptance checks for 001
Review these as tabletop scenarios. Do not run agents or modify a game.
1. Draft request: the lead identifies missing approval and proposes no writes or delegation (R1).
2. Hypothetically approved tavern: map design, shop pricing, art selection, integration and review each have an owner, output and boundary. Only the engineer writes game files (R2–R3).
3. An unrelated map changes or asset provenance is missing: identify the blocker, responsible role and retest; do not accept (R3–R5).
4. Independent QA unavailable: record unverified checks and request permission before fallback (R4–R5).

## Future playable acceptance target — not part of 001
Enter a tavern, reach the innkeeper, finish dialogue, buy one affordable item from a merchant, verify gold and inventory change once, then exit to the intended map. Capture runtime evidence. A screenshot alone does not prove interaction.

## Boundary
No profiles, skill implementation, installation, game files, CI or external orchestration service. After explicit approval of the constitution and this draft, record the decision and plan the four checks. Later work needs separate specs.
