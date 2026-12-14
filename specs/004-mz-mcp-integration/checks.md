# Disposable integration check

Use macOS, Git, Python 3, Node, npm and Codex CLI. Run only with explicit permission for local dependencies and the two specialist sessions. Keep private logs outside Git. Start in the studio checkout.

```sh
work=$(mktemp -d)
game="$work/game"
python3 tests/create_playground.py "$game"
rev=$(git rev-parse HEAD)
python3 tools/bootstrap.py preview "$game" --revision "$rev"
python3 tools/bootstrap.py install "$game" --revision "$rev"
python3 tools/bootstrap.py check "$game"
cd "$game"
python3 .agents/skills/validate-mz-project/scripts/validate.py .
git add .
git commit -m 'Disposable baseline'
echo 'unrelated edit' >> game.rmmzproject
(cd studio/mcp && npm ci --ignore-scripts --no-audit --no-fund)
cp data/Map001.json ../original
shasum -a 256 ../original
```

Record a sorted SHA-256 inventory of every file except Git metadata before editing, after editing, after QA and after recovery. Keep snapshots in the temporary parent directory.

1. Follow the [installed session guide](../../distribution/studio/mcp/README.md). Delegate to rpg_maker_engineer. Verify get_project matches the game root. Use create_npc with mapId 1, x 2, y 2, name Innkeeper and text ["The north road is closed."]. Expect the missing graphic warning on this synthetic fixture. Inspect dryRun before authorizing a single change. Check the original hash immediately before applying. Compare parsed map data against HEAD with only the previewed event appended. Run validate_references and the standalone validator. Record the edited hash and close the session.
2. Start a fresh read-only parent with the default project configuration. Delegate to qa_engineer. List actual tools and stop if create_npc is exposed. Verify target, reference integrity, event, line and inventory independently. The pre-existing marker edit must survive. No writes or delegated repairs.
3. In a separate Engineer session verify the saved original against HEAD and use map_guard.py restore with the recorded edited hash. Compare the full inventory with the starting snapshot. The automated conflict test covers a stale checksum.
4. For AC4 use a disposable copy of the real playground with an accessible map and an installed character sprite. Choose coordinates from that map. Verify movement, confirm input, dialogue, screenshot and a deliberately wrong expected line. Keep evidence outside the game.

The fixture has blank tiles, no sprite sheets and no engine. It cannot provide visual or gameplay evidence.
