# 013 · Verification and resource review

2026-12-17 · Implementation branch `013-modular-characters`. Acceptance pending.

## Evidence

Run from the Studio root in an isolated Asset Studio environment.

```sh
python -m unittest discover -s tests -p test_assets.py
python -m unittest discover -s tests -p test_modular.py
node --check distribution/studio/asset-studio/characters.js
```

The initial modular test failed with a missing module. After implementation nine existing asset tests and eight modular tests passed on Linux with the available Pillow 13.0.0. No dependency change. Repeat with the repository pin before adoption.

- AC1. All twelve cells verified, including opacity, draw order, omitted overlays and alternate hair and clothing. An external exercise produced 18 distinct 48 × 96 frame combinations with two bases, two hair sheets and two outfits plus empty slots. No game art in the Studio package.
- AC2. Mismatch, missing cell, opacity, edge, low overlay and variable baseline fixtures exercised. Registration is a visual decision beyond the geometric checks.
- AC3. Real loopback server delivered the page, script and composite. JavaScript syntax checked. Actual browser input, playback and zoom remain unverified. Run the [lab walkthrough](../../distribution/studio/asset-studio/README.md) with the browser at desktop and narrow widths. Compare the paused center pose against each exported center cell.
- AC4. Confirmed metadata round trip, stale selection refusal, rights check, explicit review, collision and linked directory refusal. Cross-origin request refused.
- AC5. Checked prior MZ package path set and exclusion of new files from Godot. Full bootstrap upgrade, full repository suite, independent QA and in-engine movement remain unverified.

## Alternatives checked on 2026-12-17

- [Official Character Generator Expansion Plugin](https://store.rpgmakerofficial.com/products/character-generator-expansion-plugin-mz). Listed at JPY 1,400, regular JPY 2,000. Uses PluginCommonBase.js. Equipment-driven substitutions and events are promising for a future runtime trial. Verify exact version, custom sheet dimensions, package license, credit, edits and commercial redistribution terms before adoption.
- [Antahonist](https://antahonist.itch.io/isometric-character-generator). Listed at USD 11.89, regular USD 17.49. Browser tool with part exports and MZ formats. Confirm whether both apply to the same output, registration and proportions on the target Mac. Author allows edits and commercial use of exported characters without mandatory credit, restricts repackaging and redistribution of tool data. Check full license and third-party credits for selected content. No adoption.
- Existing Asset Studio already handles saved transformations, source tracking and motion review. Extend this pipeline for the offline step. No paid component required or installed. Runtime plugins solve a separate problem.
