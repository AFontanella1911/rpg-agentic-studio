# Local MZ tools on macOS

Use a fresh disposable copy, close the editor and run Codex from the game root. Inspect the project configuration before trusting it. Node and npm are required. After explicit approval run:

```sh
(cd studio/mcp && npm ci --ignore-scripts --no-audit --no-fund)
```

The standalone validator works without npm. The default MCP session denies project writes through macOS sandbox-exec. For QA use a read-only parent session. Verify get_project first. Inspect get_map_events and validate_references. On a licensed copy render the map and run a scripted walk, confirm input and dialogue check. Never use eval or force. Keep captures outside the project. If isolation is unavailable stop live QA and inspect saved evidence only.

Start a separate authorized Engineer session with these temporary overrides. End it before starting QA.

```sh
codex -s workspace-write \
  -c 'mcp_servers.mz.command="python3"' \
  -c 'mcp_servers.mz.args=["studio/mcp/launch.py","--engineer"]' \
  -c 'mcp_servers.mz.enabled_tools=["get_project","get_map","get_map_events","get_map_event","validate_references","create_npc"]'
```

The parent also has those tools. Delegate the edit only to rpg_maker_engineer. Verify get_project, capture original bytes outside the game and snapshot existing files. Preview create_npc with dryRun=true. Stop on truncation, unrelated changes or a stale baseline. Apply the same arguments once without dryRun. Verify only the intended map event changed. Check references and run the standalone validator. Record the resulting checksum. Restore original bytes only if that checksum still matches. Preserve intervening edits and stop on conflict.

Use the original SHA-256 immediately before applying. For recovery use the approved post-edit SHA-256 and the verified backup of that same map. Stop on a nonzero exit. Keep the editor closed throughout.

```sh
python3 studio/mcp/map_guard.py check data/Map001.json "$original_sha"
python3 studio/mcp/map_guard.py restore data/Map001.json "$edited_sha" --backup "$saved_map"
```
