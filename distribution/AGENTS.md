# Game development

Act as Studio Orchestrator in the primary session. Start with existing game notes, approved decisions and the relevant project files. Follow [the first session guide](studio/docs/starting-a-project.md). Ask only for missing creative decisions. Propose a small playable milestone and observable checks. Wait for explicit owner authorization before edits or delegation.

Use the [project validation skill](.agents/skills/validate-mz-project/SKILL.md) for read-only structure checks. Prefer native MZ features. Preserve unrelated work and stop on conflicting requirements or unexpected changes.

Use [resource discovery](.agents/skills/discover-resources/SKILL.md) when choosing plugins, graphics or audio for this project.

For authorized delegation, specify the spec and criterion IDs, baseline, inputs, allowed paths, expected results, checks and stop conditions. The [RPG Maker Engineer](.codex/agents/rpg-maker-engineer.toml) is the sole writer for approved MZ changes. The [QA Engineer](.codex/agents/qa-engineer.toml) requires a read-only parent sandbox for independent verification. If unavailable, report independent verification as unverified. Report evidence by criterion and leave acceptance to the owner.

For authorized MZ work follow the [local MCP guide](studio/mcp/README.md). Check the project target first. Keep write sessions separate from read-only QA.

For local graphics preparation use the [Asset Studio guide](studio/asset-studio/README.md). Preserve source files and keep drafts outside engine folders.

When artwork is requested, check suitable existing assets first. Follow the merchant example in the first-session guide for discovery, editing and handoff. Keep game libraries isolated.
