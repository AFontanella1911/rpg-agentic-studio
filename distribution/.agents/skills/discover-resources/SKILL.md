---
name: discover-resources
description: Find and compare engine plugins, graphics, music or sound effects against built-in options. Use for resource selection, cost, compatibility and licensing questions. Discovery only, without installation or asset creation.
---

# Choose a resource

Start with the user's desired result. Read relevant project notes and check the active engine and version, platform, existing resources and constraints when available. Ask only about missing facts that could change the decision. Keep private filenames and unpublished game details out of web queries.

Check native engine features or included files first. If they meet the need, explain how to try them and stop unless the user requested alternatives. Distinguish files actually present from stock examples. A filename alone cannot confirm how a sound plays or a sprite looks.

## Compare when useful

Respect the user's requested breadth. Otherwise follow promising leads while a different dependency, price, license or adaptation could change the choice. If a candidate fails an essential constraint or has unclear rights, assess other plausible options. Stop when the trade-off is clear or reliable evidence runs out. Apply the same project criteria throughout. No fixed shortlist size.

Use current creator documentation, distributor listings and the terms covering the specific version or pack. For each shortlisted resource, link the primary evidence alongside the claim and give the date checked. Include price and currency or explicitly free, required extras and any charge for commercial use. Check permission for commercial use, credit, edits and redistribution, distinguishing shipping a game from sharing source files. A free download alone establishes no rights. Mark missing or conflicting evidence as unknown and defer adoption until clarified. If browsing is unavailable, state which claims remain unverified.

- **Plugins.** Check supported engine versions, release or last maintenance evidence, dependencies, load order and overlap with active plugins. Distinguish documented support from a verified run on this particular setup. Describe removal, including dependent events, settings and possible save effects. Suggest one observable comparison on a disposable copy with and without the plugin.
- **Graphics.** Compare frame dimensions, grid, direction order, scale and style where relevant. Identify missing frames or required rearrangement before import. Suggest a preview at game scale, checking movement and alignment for animated sheets.
- **Audio.** Check the target playback context, format and loop requirements. Identify conversion or loop work and suggest a short listening check in context.

## Report

Lead with the recommendation, decisive trade-off and next check. Keep comparisons short. Separate known limitations from untested compatibility. Never claim a test ran without evidence. If nothing fits, explain the blocker.

Keep this task read-only. Do not fetch candidate files, spend money, install, import or run experiments. Leave project preferences and adoption decisions with the game owner. Ask separately before any playground trial.

## Plugin handoff for a separately authorized trial

Discovery ends with a recommendation. Pass the selected version, evidence, constraints, allowed paths and one observable success condition to the Engineer. Compare a native event, a prepared asset and a script with the plugin. Name the behavior that justifies the extra dependency.

- Engineer alone works on a disposable copy. Close other writers. Check the target, back up every affected file outside the project and record the full inventory. Review settings, plugin commands and documented prerequisites. Inspect registry data without executing JavaScript.
- Use [plugin_checks.py](scripts/plugin_checks.py) from a Python session at the game root. Supply reviewed entries in registry order and only documented earlier dependencies. This checks explicit declarations. It cannot infer conflicts, save compatibility or undocumented requirements.

```python
import runpy
checks = runpy.run_path(".agents/skills/discover-resources/scripts/plugin_checks.py")
check_order = checks["check_order"]
check_hashes = checks["check_hashes"]
check_order(entries, plugin_name, required_before)
check_hashes(expected)
```

Here entries is a list of name/status dictionaries, plugin_name is the enabled plugin and required_before is a list of names. Set expected to a mapping of every authorized path to its expected current SHA-256 hex digest. Check all paths together immediately before each change and recovery. Stop on any exception or unexpected diff. Record new hashes only after verifying the exact change.

- Run identical normal inputs in fresh sessions with the plugin enabled, disabled and re-enabled. Compare captures before and after the action, verify control inputs still work and record errors. A failed launch cannot prove a missing effect. QA independently reviews evidence and inventories read-only.
- For recovery, verify backup hashes and all current hashes first. Restore exact bytes, including dependent events and registry order. Compare the full inventory. Preflight cannot prevent concurrent writes or roll back an interrupted restore. Stop on interruption and preserve the backups.
