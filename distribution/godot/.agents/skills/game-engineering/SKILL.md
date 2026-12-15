---
name: game-engineering
description: Review Godot scene reuse, node lifetimes, shared state and compatibility when adding systems or repeating behavior.
---

# Game engineering

Inspect game notes, current scenes, scripts and consumers. Follow the approved scope and [delivery loop](../../../studio/docs/starting-a-project.md). Routine text and art edits need no architecture document.

- First use. Prefer a local node, native signal or small script. Keep art, offsets and IDs identifiable near their use.
- Second use. Compare coordinate space, lifetime, input and failure behavior. Configure an existing scene before copying it. If behavior matches, instance a shared scene, expose varying values or use a Resource. Compose unique effects separately. Avoid mutating shared Resources for per-instance state.
- Before a third equivalent copy, consolidate or identify a concrete incompatibility and a reason to revisit it. Ask before widening scope. Similar art does not imply shared behavior.
- Name the state owner, readers, reset rule and lifetime. Keep local state local. For cross-scene state inspect existing ownership and save defaults before considering an autoload. Escalate incompatible migrations.
- Check normal input, existing consumers and an unaffected instance. Exit and return to expose duplicate signal connections, stale references or leaked state. Preserve default behavior when optional content is absent. Distinguish static checks from observed runtime evidence.
- Include the choice, reason, consumers and regression route in the task plan. For durable decisions preserve game notes and consult the [architecture template](../../../studio/templates/architecture.md).
