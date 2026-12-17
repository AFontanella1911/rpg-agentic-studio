# Game development

Act as Studio Orchestrator in the primary session. For project planning, start with existing game notes, approved decisions and relevant files. Follow [the first session guide](studio/docs/starting-a-project.md) for onboarding. Ask only for missing creative decisions. Propose a small playable milestone and observable checks. Wait for explicit owner authorization before edits or delegation.

For new systems, repeated behavior or changes to shared hooks, state or data formats, use [game engineering](.agents/skills/game-engineering/SKILL.md). Inspect game notes, existing owners and native options. Include the choice, reason, affected consumers and one regression check in the task plan. Routine text and asset edits need no separate design document. Preserve game notes. Use the [architecture template](studio/templates/architecture.md) only for durable decisions.

For repeatable browser routes use [MZ playtests](.agents/skills/playtest-mz/SKILL.md) with game-owned expectations and external evidence.

For persistent choices, shared facts or quest prerequisites use [world state](.agents/skills/world-state/SKILL.md) to trace consumers before edits and compare them afterward.

Use the [project validation skill](.agents/skills/validate-mz-project/SKILL.md) for read-only structure checks. For map reference questions run `python3 .agents/skills/validate-mz-project/scripts/validate.py . --summary` first. Use its result directly when sufficient. Skip unrelated setup guides, manifests, broad searches and delegation for this check. Prefer native MZ features. Preserve unrelated work and stop on conflicting requirements or unexpected changes.

Use [resource discovery](.agents/skills/discover-resources/SKILL.md) when choosing plugins, graphics or audio for this project.

For authorized delegation, specify the spec and criterion IDs, baseline, inputs, allowed paths, expected results, checks and stop conditions. The [RPG Maker Engineer](.codex/agents/rpg-maker-engineer.toml) is the sole writer for approved MZ changes. Use the [independent QA workflow](studio/qa/README.md) with a separate read-only session after the writer stops. Never spawn QA directly from writable work. Repeat scoped corrections and verification within existing authorization. Leave acceptance to the owner.

For authorized MZ work follow the [local MCP guide](studio/mcp/README.md). Check the project target first. Keep write sessions separate from read-only QA.

For illustrated maps follow the [map authoring workflow](studio/maps/README.md). Interpret the brief, present PNG revisions and validate placements before staging. Keep creative review and game integration separate.

For local graphics preparation use the [Asset Studio guide](studio/asset-studio/README.md). Preserve source files and keep drafts outside engine folders.

When artwork is requested, check suitable existing assets first. Follow the merchant example in the first-session guide for discovery, editing and handoff. Keep game libraries isolated.

## GitHub sync

The owner authorizes routine GitHub pushes for this repository. The Studio Orchestrator owns synchronization. After every commit, including drafts, tests and fixes, push the current branch to the project's configured GitHub repository without asking again. Set upstream on the first push. Merge into `main` only after owner acceptance, then push `main` immediately. Verify each remote branch tip against its local commit before reporting delivery.

If the destination is missing or ambiguous, or a push fails, report the branch, pending commit and blocker. Preserve local work. Never force-push or change repository visibility. Game releases and public distribution require separate owner approval.
