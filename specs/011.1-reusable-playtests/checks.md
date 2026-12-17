# 011.1 verification — 2026-12-16

The owner approved d3bcf09. Test revision 7caade0 failed before the runner and files existed. The tested implementation is eba7712. These are engineering checks in the primary session. Independent QA and human acceptance remain separate.

All 57 suite tests passed with Python 3.9 and Pillow 11.3.0 in the existing test environment. The default interpreter lacked Pillow. All seven live cases produced the expected outcomes with Node 25, Playwright Core 1.66 and Chrome. The upgraded package also passed a separate movement check.

## Reproduce

Use the existing Studio test environment with Pillow for the full historical suite. The launcher itself uses Python's standard library. The live test needs a trusted stock MZ playground starting at map 1 (8,6), an installed playwright-core package and a Chromium executable. Run from the Studio root with the tested package committed at HEAD and a new external evidence folder.

```sh
python3 -m unittest discover -s tests -v
python3 tests/playtest_mz.py "$PLAYGROUND" "$EVIDENCE" "$PLAYWRIGHT_CORE" "$CHROME"
```

The [live test](../../tests/playtest_mz.py) creates synthetic events only on an isolated copy, installs the package from Git, and runs its launcher against independent expectations. Keep the fixture, licensed files, reports and screenshots local. Remove the external fixture after inspection. The shipped [skill](../../distribution/.agents/skills/playtest-mz/SKILL.md) describes the route format and single-run command.

## Coverage

- AC1 — [CLI tests](../../tests/test_playtest.py) reject malformed JSON, duplicate keys, invalid types, unsupported operations, extra fields, empty arrays and both size limits before dependency lookup. An absent Playwright directory reports the required flag and exits 2.
- AC2 — The tests cover private file exclusions, symlinks, existing output and output inside the game. The live fixture checks storage on boot and compares file hashes for the original playground and installed fixture after each run. Each evidence directory contains just the report and, on failure, a screenshot.
- AC3 — Two fresh runs of the 12-step route check one conversation via variable 1, the affirmative reply and switch 1, then arrive on map 2 at (8,6). The fixture delays boot by 350 ms and inserts native waits before text, choices and transfer.
- AC4 — A second JSON route selects No, checks the alternate reply, switch off and one interaction. A separate cancel route checks the cancellation reply and confirms back to the map. Both finish at (8,5) on map 1.
- AC5 — The wrong tile run stops at step 12 before an extra move, expecting (9,6) and observing (8,6) on map 2 with exit 1. A long event wait leaves the player at the expected tile (7,6) on map 1 with the scene still busy. It times out at step 2 with exit 2. Both failures retain screenshots. Restoring the original route returns exit 0.
- AC6 — Fresh installation via bootstrap and upgrade fixtures cover managed files and local edits. Preview and actual upgrade from 807f8b2 to eba7712 on a separate stock copy added the four playtest files, changed AGENTS.md and refreshed the manifest. The game-owned route stayed byte-identical. Bootstrap check passed. The upgraded runner walked from (8,6) to (8,7) on map 1.

## Limits

The first startup delay in the test fixture deferred MZ's script URL lookup past its valid lifetime. Delaying Scene_Boot instead preserved the normal bootstrap. No engine edits ship. The tests exercise stock MZ keyboard interactions in Chrome. They do not establish compatibility with custom windows, historical saves or a particular game. The runner assumes trusted local game code. Browser isolation protects normal test data and does not sandbox malicious plugins.
