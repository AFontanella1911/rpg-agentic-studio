# 005 — Plugin and asset discovery

Status: APPROVED

The owner requested both plugins and assets on 2026-12-14. The owner approved implementation of d6e4668 on 2026-12-14 under the [approved constitution](../../CONSTITUTION.md). Owner acceptance is separate.

## Outcome

Given a request for a capability or resource, the Orchestrator can recommend using what the project already has, evaluating external alternatives or deferring the decision. Deliver one Markdown skill, discover-resources, with short branches for plugins and assets. Reuse the existing bootstrap and [integration strategy](../../docs/integration-strategy.md).

## Scope

- R1. Read the goal, constraints and target MZ version from the request and relevant project notes. Ask only for missing details that would change the recommendation. Compare native features or available project assets first. Stop early when they satisfy the request unless a comparison was requested.
- R2. When research is needed, compare relevant alternatives against the baseline using the same project criteria. Follow the requested breadth. Otherwise, expand the search while another option could change the decision, for example by avoiding a dependency, resolving unclear rights or reducing conversion work. Set no fixed candidate count. Use dated links to the creator, distributor and applicable terms. Report price and currency, permitted use including commercial use, attribution, modification and redistribution constraints. Mark unknowns explicitly. A free download alone establishes no usage rights.
- R3. For plugins, check version, dependencies, load order, known conflicts, maintenance evidence and removal steps. Suggest one observable test on a disposable copy. Distinguish documented support from tested compatibility.
- R4. For assets, check only relevant properties. For graphics consider sheet layout, scale and style. For audio consider format and looping. Identify conversion work and suggest a preview in context. Keep licensed files outside the studio.
- R5. Return a short comparison, a recommendation with the main trade-off and the next check. Flag unresolved rights or compatibility before adoption. Keep the project's creative direction, budget and adoption decisions in the game workspace. Playground experiments require separate authorization.

## Plan and acceptance checks

Scope covers a single skill, bootstrap integration and AC1–AC5 on disposable installations. Define failing examples before editing the distribution. Write the skill, include it in the bootstrap file list, then exercise it in a fresh disposable installation.

| ID | Requirements | Failure case and passing evidence |
|---|---|---|
| AC1 | R1, R3, R5 | Compare a native battle option with a plugin for visible turn order. Reject a claim of tested compatibility based solely on documentation. Record dependencies, removal and one timing check. |
| AC2 | R1, R4, R5 | Compare an included sprite with a third-party sheet. Reject an incompatible layout presented as ready to import. Explain any adaptation and how to inspect movement. |
| AC3 | R2, R5 | Verify dated primary links, price and rights for each shortlisted candidate in both comparisons. If the first sheet has unclear commercial terms and another plausible option has explicit terms, flag the uncertainty, defer adoption of the first and assess the second. Stopping at the first result fails. |
| AC4 | R1, R2, R5 | A request satisfied by an included sound ends without unnecessary shopping. No example turns a test preference into a studio default or changes a game. |
| AC5 | R1–R5 | Confirm the skill is absent before distribution, then verify preview, install, manifest check and discovery in a fresh Codex session. Existing bootstrap tests still pass. |

AC1–AC5 passed on 2026-12-14. See [inputs, sources and observed results](checks.md). Owner acceptance is pending. Examples exercise discovery only. No plugin or asset is selected for any game.

## Out of scope

Purchases, downloading or installing candidates, importing assets, game edits, custom plugins, asset generation, automated catalogs, new agents and additional services.
