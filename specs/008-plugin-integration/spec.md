# 008 — Plugin integration and gameplay systems

Status: VERIFIED, awaiting owner acceptance. On 2026-12-14 the owner authorized revision 1f2e940 under the [constitution](../../CONSTITUTION.md). Authorization covers the TextPicture scenario, scoped Engineer edits on the restored disposable copy and independent read-only QA.

## Outcome

Give the Engineer and QA a short, repeatable way to configure one selected MZ plugin, prove the intended effect in play, detect a configuration mistake and recover. Extend the installed [discovery skill](../../distribution/.agents/skills/discover-resources/SKILL.md) with a concise handoff and verification recipe. Keep the example in Studio test documentation. The game owns plugin selection, rules and balancing.

## Approved example

Display a temporary text label while the player can still walk. Compare native Show Text, Show Picture with a prepared image, a script and a bundled plugin. For this test use TextPicture, already present in the stock playground. Its set command supplies text to the next unnamed picture. No custom plugin, download or change to engine source is needed.

1. Reuse a verified, restored disposable MZ copy with the pinned MCP setup. Confirm the baseline, empty plugin registry, available picture slot, passable route and unused event slot. Stop on drift or missing prerequisites.
2. On map 1 start at (8,6). Walk north to (8,5) and interact with a test event at (8,4). Show "Route open" near the top left using TextPicture and Show Picture. Walk right to (9,5) with the label visible. Capture the scene before activation and after movement.
3. Start a fresh browser session with only the plugin enabled flag changed to false. Repeat the same inputs. Require the same walk and a missing label. A failed launch, missing capture or blocked walk cannot demonstrate this fault.
4. Re-enable the plugin, restart and reproduce the first result. Restore the original registry and map after the runs.

## Boundaries

- Record plugin provenance, MZ version, file hash, documented requirements, compatibility limits, relevant settings and removal steps. Distinguish an empty dependency list from unknown compatibility. Check dependency order separately on synthetic examples because the playground registry is empty.
- On the disposable copy the Engineer alone may change js/plugins.js and data/Map001.json after backing up both outside the project. Verify expected hashes for both before each change and recovery. Preserve intervening edits and stop on conflict. No edits to plugin source, original playground or real game.
- Reuse the read-only MCP launcher and normal player inputs. Keep requests, results, inventories and screenshots outside the project. Independent QA reviews the evidence in a read-only session. Report browser problems separately. No dependency installation, new permissions, package manager or general plugin framework.

## Checks and order

Define failing checks first. Verify the installed recipe and simulated cases, then run the browser comparison and recovery.

| ID | Passing evidence |
|---|---|
| AC1 | The installed skill covers the native comparison, plugin choice, scoped handoff, observed effect and recovery. Verify a fresh install and upgrade from 007 and run the existing suite. |
| AC2 | Given a declared dependency, identify a missing, disabled or late dependency in three fixtures and accept the correct order. Record what the single-plugin live test cannot establish. |
| AC3 | Independent QA confirms the label appears after activation and remains visible at (9,5). Compare captured frames and the recorded walk with the baseline. |
| AC4 | Only the enabled flag changes for the fault. The label disappears and returns after repair with identical inputs and successful movement in all three runs. |
| AC5 | Check project hashes around each run and verify exact full recovery. Demonstrate that a stale checksum for either file blocks recovery before either is overwritten in a fixture. |

Owner acceptance follows verification.

## Engineering evidence (2026-12-14)

All three new checks initially failed or errored. The first full run flagged an example Python call as a Markdown link. After revising the example, `python3 -m unittest discover -s tests -v` passed 28/28 at b9d82e3 in the existing Python environment with Pillow. See the [reproduction steps](checks.md) for plugin provenance, comparison and inputs.

- AC1 PASS. Fresh installation included the skill and helper. A fixture populated from 007 commit f7267dc passed check, upgraded to b9d82e3 and passed check again. Only the skill, its new helper and manifest changed.
- AC2 PASS. Synthetic registry tests rejected missing, disabled, late and duplicate entries and accepted the correct order. The live trial used one bundled plugin with no declared prerequisite. Compatibility with other plugins remains unverified.
- AC3 PASS. On a restored MZ 1.10.0 copy, the Engineer added one event and one registry entry. The Orchestrator ran MCP 1.4.0 with project write protection. The label appeared after activation and remained visible at (9,5).
- AC4 PASS. The Engineer changed only the enabled flag for the negative case. All three comparison runs followed the same ten inputs and reached (9,5). The label vanished while disabled. All three repaired PNGs matched the initial positive captures byte for byte.
- AC5 PASS. Each run preserved the inventory. The Engineer verified both current hashes and both backups before restoring. All 5,397 file hashes matched baseline. Separate stale-map and stale-registry fixtures stopped before either write.

An earlier pilot reported one step but reached (13,5). It was excluded. The comparison used a longer pause after activation and checked actual positions. The cause of the overshoot remains unknown. Chrome reported the same unload permissions-policy error seen in 007. No native editor or save compatibility checks were performed.

Independent QA reviewed all nine comparison frames, trace coordinates, file inventories, backups and stale-checksum evidence in a separate read-only session. AC3–AC5 passed. Raw evidence and the excluded pilot remain private outside Git.
