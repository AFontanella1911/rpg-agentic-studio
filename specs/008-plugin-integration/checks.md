# Reproduce the label comparison

## Selection

Use a licensed disposable MZ 1.10.0 project with the stock map and the existing [protected MCP setup](../../distribution/studio/mcp/README.md). Show Text normally pauses movement. Show Picture alone works for prepared art, but changing the words would require another image. A custom JavaScript overlay would add rendering and cleanup code. The bundled TextPicture command can reuse Show Picture with event-supplied text.

The local js/plugins/TextPicture.js header credits Yoji Ojima and targets MZ. The tested file has SHA-256 `4ec28b5df38b26c358b0b0b618f13800f2ed232c5a44daf7afaeeecd2ae33908`. No version number, required dependency, ordering constraint or plugin parameter was declared in that header. Only this file in an otherwise empty registry was tested. Other combinations, saves and platforms remain unverified. Keep the licensed plugin local.

## Procedure

1. Follow the [authorized trial handoff](../../distribution/.agents/skills/discover-resources/SKILL.md). Inspect the registry, map and picture slot first. Record all hashes. Back up the registry and map outside the project.
2. Enable TextPicture with no parameters. On map 1 put an action-button event at (8,4) at character priority. Run TextPicture set with text "Route open", then Show Picture with slot 1, empty image name, upper-left origin, (24,24), 100% scale, full opacity and normal blending.
3. In a fresh read-only browser run, send the following steps to run_playtest with an external capture directory. Keep the raw response. Compare actual coordinates even when the requested step count was reported successful.

```json
[
 {"action":"load","mapId":1,"x":8,"y":6},
 {"action":"walk","direction":"up","steps":1},
 {"action":"wait","ms":400},
 {"action":"screenshot","name":"before"},
 {"action":"press","button":"ok"},
 {"action":"wait","ms":1500},
 {"action":"screenshot","name":"active"},
 {"action":"walk","direction":"right","steps":1},
 {"action":"wait","ms":500},
 {"action":"screenshot","name":"after"}
]
```

4. Expect arrival at (8,5) before activation and (9,5) after walking right. Expect a clear top left before activation and the label in both later frames. Disable only the registry entry and restart. Expect no label in any frame with the same movement. Re-enable, restart and repeat the positive case.
5. Compare complete inventories around each run. After the last run verify both current files against the expected edited hashes and both backups against baseline before restoring either. Restore the original registry and map together and compare all files. Leave the pre-existing plugin source untouched.
