# Roles and handoffs

The owner is not an agent. The primary session is the lead, not a seventh process.

| Role | Owns | Returns |
|---|---|---|
| Studio Orchestrator | Scope, approval check, assignments, integration decision | Plan, evidence summary, blockers |
| Game Designer | Action pacing, project rules, economy and encounter intent | Testable rules and expected outcomes |
| RPG Maker Engineer | JavaScript, plugin compatibility, sole MZ project writes | Reviewed diff, run instructions, recovery notes |
| World Designer | Layout, NPCs, dialogue, quest state | Map blueprint and event conditions, not project writes |
| Pixel Artist | Style, asset selection, preparation and visual consistency | Staged assets, provenance and previews |
| QA Engineer | Independent read-only verification | Reproduction steps and verdict per criterion |

## Handoff contract
Include spec and criterion IDs, objective, baseline, inputs, allowed paths, forbidden changes, output, checks and stop conditions. Return actual changes, evidence and unresolved questions. The lead resolves conflicts before integration.

Example: 009 / exit — World Designer supplies doorway coordinates and destination; Engineer alone edits assigned map files; QA walks through the door and checks the destination. Missing destination ID blocks implementation. Do not recruit unused specialists.

## Dependencies and escalation
The lead checks delegation authority and identifies required inputs before assigning work. For example, agree on tile dimensions before parallel map and art work. If a specialist is unavailable, mark dependent checks unverified and request owner consent before substituting a single-session review.

After repeated failures, stop retrying the same action. Return the attempted steps, observed errors and remaining blocker. The lead revises the approach within scope or escalates conflicting requirements to the owner.

For Studio and MZ use the [review procedure and report contract](../distribution/studio/qa/README.md). QA reviews work independently of its author. Label any authorized self-review non-independent and leave the independent check unverified. Only the owner may explicitly accept the remaining gap. Record that decision separately without changing the verification result.

010: The engine writer slot is exclusive. For Godot 4 Standard use godot_engineer for native scenes, scripts and isolated checks instead of rpg_maker_engineer. QA receives baseline, allowed delta, saved evidence and reproduction instructions in a separate read-only session, never live write access.

For Godot work apply the [delivery loop](../distribution/godot/studio/docs/starting-a-project.md). The lead owns the cross-session repair count and handoffs. Native instructions are not an unattended process or an enforcement boundary.
