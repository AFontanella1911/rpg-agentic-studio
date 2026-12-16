---
name: playtest-mz
description: Replay versioned RPG Maker MZ browser routes and diagnose the first divergent interaction, message, transfer or state check.
---

# Replay a route

Use trusted local MZ projects only. Keep the approved route in the game repository outside managed Studio files. Copy the [example](../../../studio/playtest/example.json) and adapt its expectations to the design. The example uses a synthetic map. Never derive the expected destination from the transfer being tested.

Run from the game root with a new external evidence directory per attempt.

```sh
python3 studio/playtest/run.py . tests/route.json "$EVIDENCE/run-1" --chrome "$CHROME" --playwright "$PLAYWRIGHT_CORE"
```

Set EVIDENCE to an existing external folder, CHROME to the browser executable and PLAYWRIGHT_CORE to an existing playwright-core package directory. Node must be on PATH. Omit --playwright for the local studio/mcp/node_modules/playwright-core. Do not install dependencies. Use disposable input for any fixture edits. The runner skips hidden files, links, save directories, studio and node_modules.

Each JSON array has 1–200 single-key steps within 64 KiB. Start is automatic at New Game. Use move with up, down, left or right for one key stroke, confirm or cancel with true, message for exact MZ source text at a pause, choice for a unique label (includes confirmation), tile for [map,x,y], switch for [id,boolean] and variable for [id,integer]. Check a tile after movement to prove arrival. Check a message before dismissing it. Use cancel at a choice with a defined cancel branch. Normal map input, paused text and native choices are supported. Custom menus and plugin windows need separate review.

Read result.json or stdout. Exit 0 means the route matched, 1 means an observed difference, 2 means invalid input or incomplete evidence. Step 0 covers setup. Inspect failure.png when available. Keep captures local. Report the first difference and any unverified behavior. Replay after repairs with unchanged expectations.
