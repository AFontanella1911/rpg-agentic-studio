# Discovery checks, 2026-12-14

Tested the [installed skill](../../distribution/.agents/skills/discover-resources/SKILL.md) at 02ed4b2 with Codex CLI 0.177.4. The following examples are disposable test inputs. Adoption decisions belong to individual projects.

## AC1 and AC3 — Turn order

Ask for a commercial MZ 1.10.0 project with ordinary turns and no other plugins. Compare the built-in system with NRP for seeing turn order during command entry.

The fresh session distinguished the included battle mode from a displayed forecast. It identified [VisualTurnBattle 1.04](https://newrpg.seesaa.net/article/474729244.html) (2024-12-11) followed by [VisualTurn 2.05](https://newrpg.seesaa.net/article/472840225.html) (2026-01-28). The controller determines order earlier, so adding the display can affect timing. General MZ support is documented. Compatibility with this exact engine build and other battle extensions is untested.

Both are offered free. The [author's general terms](https://newrpg.seesaa.net/article/473090716.html) allow commercial use, changes and redistribution with optional credit. Check for overriding third-party terms before sharing files. For an authorized trial, compare predicted and actual order when selecting a speed-changing action in the same encounter. Disable the display then the controller, restore configuration and check dependent commands and saves.

## AC2 and AC3 — Character layout and rights

Supply a suitable included sprite and two synthetic offers. A is free with a 3 by 4 grid and no terms. B costs EUR 5 with a 4 by 4 grid, commercial edits and in-game use allowed with credit, and no resale of files. The session retained the included option, deferred A for unknown rights and continued to B. It required frame selection and direction checks for B, flagged separate redistribution as unresolved and suggested checking movement and alignment at game scale.

Additional desk check against a real listing. [MZ asset standards](https://rpgmakerofficial.com/product/MZ_help-en/01_11_01.html) use three patterns per direction. The [ArslanEren-Dev character pack](https://arslaneren-dev.itch.io/free-pixel-character-pack) offers a free option, four walking frames per direction at 16 by 24 pixels and separate idle and action frames. Its [CC0 terms](https://creativecommons.org/publicdomain/zero/1.0/) permit commercial use, edits and redistribution without mandatory credit. The complete sheet cannot be imported unchanged as a stock single character. Select three walk poses per direction, arrange down, left, right, up, use a $ filename prefix and preview scale and foot placement alongside the included sprite. No files downloaded or imported.

## AC4 and AC5 — Early stop and packaging

Tell the session the included confirmation sound already passed a listening check. It retained the sound without shopping. No creative default was added.

Before distribution the preview test failed first on the missing source, then on the missing package entry. Run python3 -m unittest discover -s tests -v from the studio root. All nine tests passed. Create an external fixture using tests/create_playground.py and run the README bootstrap steps with the same commit for preview and install. The lists matched and manifest verification passed before and after the session.

In a fresh trusted disposable Git project start Codex in read-only mode with live search and the unrelated MZ server disabled. Ask it to name the local resource selection skill before reading files, then use it for the three requests above. It named discover-resources before the first tool call, read the installed file and left the fixture clean. This was an Orchestrator behavior check, not independent QA.
