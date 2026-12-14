# 009.1 — Game engineering standards

Status: ACCEPTED under the [constitution](../../CONSTITUTION.md). On 2026-12-15 the owner approved implementation of fcb3373 for the Studio package, profiles, documentation and synthetic checks only. On 2026-12-15 the owner accepted AC1–AC5 at 884a1e4, authorized the local merge and separately approved updating the game workspace and applying the guidance from the next sprint. No preemptive refactor.

## Outcome

Make the smallest maintainable change when a game adds content. The [009 retrospective](../009-first-game-validation/spec.md) found that local presentation code could be copied for each new scene. Give the existing roles a practical way to decide what varies, what should be shared and what must keep working.

## Contract

1. **Orchestrator.** In distribution/AGENTS.md, trigger a short design review for new systems, repeated behavior or changes to shared hooks, state or data formats. Inspect relevant game notes, existing code and native MZ options first. Include the chosen approach, reason, affected consumers and one regression check in the existing task plan. Routine text or asset edits need no separate design document.
2. **Engineer.** Update the existing profile. Prefer native events and existing APIs. Keep content values such as IDs, coordinates and asset names identifiable at the point of use. Configure existing behavior before copying it. Keep responsibilities separate where they change independently. A local constant or table can be enough. Avoid mandatory external files, base classes and new plugins per scene.
3. **Reuse decision.** Put the detailed procedure in a distributed game-engineering skill. First use may stay local. At the second real use compare behavior and constraints. Extract only what actually varies together or reuse an existing implementation. Before a third equivalent copy, consolidate the shared behavior or explain a concrete incompatibility and the trigger for reconsideration. Similar appearance alone does not establish a shared requirement. No automatic refactor outside the approved scope.
4. **MZ boundaries.** For plugin work, identify affected methods and load order. Limit changes to opted-in content, preserve the existing method chain and return values elsewhere, and check entry, exit and return. Distinguish event-local state from cross-map or persistent state. Identify effects on existing saves and configuration defaults when relevant. Surface incompatible changes for a separate decision.
5. **QA.** Update the read-only profile to compare the requested change with an existing consumer and an unaffected case where applicable. Report concrete duplication, leaked state or fallback failures with evidence. Separate static findings from runtime observations. Retain the protected parent and sole-writer rules.
6. **Project memory.** Ship studio/templates/architecture.md as an optional starting point for game-owned docs/architecture.md. Record durable decisions, responsibilities, dependencies, configuration, save impact, regression routes and known limits only when useful. Preserve existing notes. Bootstrap must never create or overwrite game-owned architecture decisions.

## Plan and acceptance checks

Define failing packaging checks and expected design decisions first. Then update instructions, profiles, skill, template and bootstrap. Test on disposable projects and review the reasoning in short scenarios. A keyword match alone cannot demonstrate design judgment.

| ID | Check | Passing evidence |
|---|---|---|
| AC1 | Fresh install and upgrade from accepted 008 | Both expose the linked skill, template and matching profiles. Preserve pre-existing game notes and refuse a conflicting managed file without writes. Retain supported older layouts and run the existing suite. |
| AC2 | One local interaction and a text-only edit | A walkthrough selects native events when sufficient, identifies local content and avoids unrelated hooks, mandatory architecture notes or a new framework. |
| AC3 | A second scene shares rendering but has different art, coordinates and one unique effect | Compare a copied plugin with shared rendering and local values. Identify the existing owner, isolate the unique effect and explain how to add a third scene without copying behavior. Also show why an incompatible scene may remain separate. |
| AC4 | A proposed shared hook forces one portrait on every speaker and bypasses the previous handler | Review catches both faults. Specify positive, alternate-speaker and unaffected-map expectations, including leaving and returning. Identify any missing runtime evidence. |
| AC5 | A local interaction becomes relevant on another map | Explain when local state stops being sufficient, identify ownership and existing-save behavior, and show a short game-owned decision with a regression route. Verify no real project or supplied game content enters the package. |

## Boundaries

No new role, runtime framework, map editor, automatic rewrite, live game changes or dependency installation. Use synthetic cases. The owner decides separately whether to adopt the package in a game or authorize a concrete refactor.

## Verification (2026-12-15)

- AC1 PASS. Both new packaging tests failed before implementation. At 65829d3 the existing environment with Pillow passed 30/30 via `python3 -m unittest discover -s tests -v`. Disposable fixtures populated from 22c4677, 328596f, 1212af2, f7267dc and d73e068 upgraded successfully. Installed files matched the package and game-owned notes survived. A modified managed file on 008 and an occupied template in the synthetic history blocked updates without writes.
- AC2 PASS by walkthrough. Local event state and a text edit required no new system.
- AC3 PASS by walkthrough. The compatible rooms share rendering and retain separate content. A different camera contract justifies deferral.
- AC4 PASS by design review and a synthetic Node probe. It detected both the fixed portrait and the bypassed predecessor.
- AC5 PASS by walkthrough and package inspection. The state decision includes an old-save check. The package gained only a generic skill and template alongside instruction and profile changes.

See the [case decisions and limits](checks.md). No live MZ run, specialist execution, game update or actual refactor took place. These checks do not establish future agent behavior in a real project.
