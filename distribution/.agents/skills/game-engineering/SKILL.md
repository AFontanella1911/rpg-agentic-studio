---
name: game-engineering
description: Plan or review RPG Maker MZ changes involving a new system, repeated behavior, shared plugin hooks, state ownership or data formats. Choose the smallest maintainable design and define regressions.
---

# Game engineering

Use this review inside the existing plan. It grants no permission to edit, delegate or install. Skip it for routine copy or asset replacements that keep the same behavior and format.

## Find the owner

Read relevant game notes and inspect the implementation and its callers. Trace one input to its visible result. Identify the event, common event, plugin or database entry that owns the behavior. Check existing configuration and native MZ features first. Name the parts that differ between uses and the behavior that must stay identical.

## Choose a design

- First use. Keep a local event or small function when sufficient. Group varying IDs, asset names and coordinates near their use. A local constant or table is often enough.
- Second use. Compare actual requirements, including coordinate space, lifetime and failure behavior. Configure an existing owner when possible. If two consumers follow the same steps, let one implementation own those steps and pass the differing values as data. Compose optional effects separately so changing one scene does not change all others.
- Before a third equivalent copy, consolidate the common behavior within approved scope. If constraints differ, record the incompatibility and what would justify revisiting it. If extraction exceeds scope, propose the smallest follow-up and wait for approval before widening the change.

A matching appearance alone is weak evidence for sharing. Avoid a new plugin per scene, a configuration file per object or a base class hierarchy without a concrete need.

## Protect existing behavior

For plugin changes inspect the active registry, load order and other wrappers of each affected method. Use an existing extension point where possible. If wrapping, capture the previous handler once, preserve its receiver, arguments and result, and retain required side effects. Keep custom behavior opt-in. Delegate unchanged for unsupported maps, speakers or missing configuration. Clear owned effects and listeners on exit and check that returning does not duplicate them.

For state, name the writer, readers, lifetime and reset rule. Use a self switch for a single event. When another map needs the same fact, check available project switches or variables and use one source of truth. Check existing IDs, old saves and missing values. If an old value cannot be distinguished safely from a default, describe the migration decision and get approval before changing compatibility.

## Plan the smallest check

In the existing handoff, state the chosen owner and reason, varying data, affected consumers and an observable regression check. Define a failure before implementation. Exercise the new behavior, an existing consumer and an unaffected case where applicable. For shared hooks include enter, exit and return. Distinguish static inspection from runtime evidence and mark unrun checks unverified.

When a decision will matter again, update existing game notes with authorization. If needed, use the [optional template](../../../studio/templates/architecture.md) for a short entry in game-owned docs/architecture.md. Never store project decisions in a managed template.
