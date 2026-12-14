# Roles and handoffs

The owner is not an agent. The primary session is the lead, not a seventh process.

| Role | Owns | Returns |
|---|---|---|
| Studio Orchestrator | Scope, approval check, assignments, integration decision | Plan, evidence summary, blockers |
| Game Designer | CTB pacing, d20 rules, economy and encounter intent | Testable rules and expected outcomes |
| RPG Maker Engineer | JavaScript, plugin compatibility, sole MZ project writes | Reviewed diff, run instructions, recovery notes |
| World Designer | Layout, NPCs, dialogue, quest state | Map blueprint and event conditions, not project writes |
| Pixel Artist | Style, asset selection, preparation and visual consistency | Staged assets, provenance and previews |
| QA Engineer | Independent read-only verification | Reproduction steps and verdict per criterion |

## Handoff contract
Include spec and criterion IDs, objective, baseline, inputs, allowed paths, forbidden changes, output, checks and stop conditions. Return actual changes, evidence and unresolved questions. The lead resolves conflicts before integration.

Example: 009 / exit — World Designer supplies doorway coordinates and destination; Engineer alone edits assigned map files; QA walks through the door and checks the destination. Missing destination ID blocks implementation. Do not recruit unused specialists.
