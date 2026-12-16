# Studio skills

## Distributed procedures

- [Playtest MZ](../distribution/.agents/skills/playtest-mz/SKILL.md) replays JSON routes in a disposable browser session and reports the first divergence.
- [Game engineering](../distribution/.agents/skills/game-engineering/SKILL.md) guides reuse, MZ compatibility and regression checks.
- [Validate MZ projects](../distribution/.agents/skills/validate-mz-project/SKILL.md) checks project structure and map references.
- [Discover resources](../distribution/.agents/skills/discover-resources/SKILL.md) compares plugins and assets against available options without installing them.

Godot installations substitute [Godot engineering](../distribution/godot/.agents/skills/game-engineering/SKILL.md), [structural validation](../distribution/godot/.agents/skills/validate-godot-project/SKILL.md) and [resource discovery](../distribution/godot/.agents/skills/discover-resources/SKILL.md). Use [Asset Studio](../distribution/godot/studio/asset-studio/README.md) for PNG grids. Verify movement and scene changes in the engine.

## Proposed capabilities

Logical capabilities only. Add a reusable procedure when a real task needs it.

| Owner | Capabilities | Evidence |
|---|---|---|
| Lead | spec review, scoped delegation, dependency research | decision and scope record |
| Game Designer | design class, spell, encounter, simulate encounter balance | expected vs observed outcomes |
| Engineer | create map, NPC and event; manage database; integrate or develop plugin | project diff and reference checks |
| World Designer | design location, branching quest and dialogue; check lore | reachable states and exits |
| Pixel Artist | source or generate sprites, portraits, icons and tilesets; compose sheets | provenance, frame checks and preview |
| QA | playtest, visual review, validate references, replay combat | scenario results and failures |

## Pixel art workflow
Read the game's target frame layout, palette, scale, facing order and anchor. Prefer a coherent licensed pack or generator. Create original missing art only when needed. Stage outside the engine folder. Check transparency, dimensions, frame count and foot alignment mechanically. Preview at game scale in motion; reject jitter or inconsistent silhouettes. Only the engineer imports approved outputs.

## Deterministic first
Check native features and existing tools before writing code. Prefer Python for standalone automation and JavaScript for MZ integration where required. Keep a script with its skill until multiple procedures need it. Document inputs, how to run it, expected output and how to recognize failure.

For example, a combat simulation can record its rules revision, starting state, random seed and trial count. The tool calculates outcomes. The Game Designer interprets the results and recommends changes. A replay with identical inputs should reproduce the same results.
