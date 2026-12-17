# RPG Agentic Studio

Use Codex with one engine per game: RPG Maker MZ (default) or Godot 4 Standard with GDScript (experimental). Install in a separate game repository. The primary session leads one selected engine writer and independent QA. Project defaults: Sol medium for lead and writer, Luna high for QA. Verify actual routing before relying on it. Use only reviewed local commits: preflight executes the selected revision's Python validator, even for preview.

## Try Godot without touching your game

From a clean checkout with Python 3 and Godot 4 Standard on PATH:

```sh
python3 tools/godot_smoke.py
# On macOS, close the game window to finish:
trial="$(mktemp -d)"
python3 tools/godot_smoke.py --godot /Applications/Godot.app/Contents/MacOS/Godot --keep "$trial/game" --window
```

The middle FAIL collision is intentional; a restored pass and detected script fault must follow. In window mode hold Right until blocked, release, press Enter to talk and again to exit. Inspect the sibling game-room.png. This is a technical fixture, not final artwork. See [010 checks](specs/010-multi-engine-efficiency/checks.md) before adoption.

For an existing Godot project use a fresh disposable copy, inspect preview, then install:

```sh
game="/path/to/disposable-copy"
revision="$(git rev-parse HEAD)"
python3 tools/bootstrap.py preview "$game" --engine godot --revision "$revision"
python3 tools/bootstrap.py install "$game" --engine godot --revision "$revision"
python3 tools/bootstrap.py check "$game"
```

The [optional Godot MCP](distribution/godot/studio/mcp/README.md) is off by default. Bootstrap never fetches it. Keep the two engines in separate targets. Use --engine rpg-maker-mz or omit it for the original workflow. Legacy manifests without engine are MZ.

## Install into an existing MZ game

Create the game in RPG Maker MZ first. Keep this studio checkout separate. From the studio root, use Git and Python 3 (tested with 3.9.12) to preview a local commit. Replace the example path with the folder containing game.rmmzproject.

```sh
game="/path/to/my-game"
revision="$(git rev-parse HEAD)"
python3 tools/bootstrap.py preview "$game" --revision "$revision"
```

Review the listed paths. If the preview succeeds, run these commands in the same shell.

```sh
python3 tools/bootstrap.py install "$game" --revision "$revision"
python3 tools/bootstrap.py check "$game"
```

Installation adds game-specific instructions, two profiles, a validation skill, a first-session guide, a brief template and a checksum manifest. Existing destination files block installation. Run check again to detect missing or edited package files. Automatic updates and conflict merging are outside the current scope.

## Update an installed Studio

Close the editor and stop other writers. Back up the entire project folder outside the game, including hidden files. From the Studio checkout, select a reviewed local commit and preview the changes.

```sh
game="/path/to/my-game"
revision="$(git rev-parse HEAD)"
python3 tools/bootstrap.py preview-update "$game" --revision "$revision"
```

Check the two revisions and the paths marked add, change or unchanged. If the preview succeeds and you want those changes, use the same shell and revision.

```sh
python3 tools/bootstrap.py update "$game" --revision "$revision"
python3 tools/bootstrap.py check "$game"
```

The updater preserves the installed engine. It accepts complete MZ layouts from 005, 006, 006.1, 007, 008 and 009.1 and the earlier Godot package from 7291d25. Switching engines requires a separate project. Both commits must be available locally. Select the same commit or a descendant containing the full current package. The offline check compares files with their recorded checksums. Updates additionally verify the baseline against Git and repeat preflight before writing.

Resolve any reported conflicts manually, preserving local work, then preview again. No dependencies are installed. The manifest is written last. A disk error can leave a partial update. If interrupted, move the affected folder aside, restore the complete backup into a clean location and run check on the restored project before retrying.

## Start a game session

Open the game folder in Codex and ask it to validate the project and help plan the first playable minute. Follow the [first-session guide](distribution/studio/docs/starting-a-project.md). To run the read-only structure and map reference check yourself, run this from the game root.

```sh
python3 .agents/skills/validate-mz-project/scripts/validate.py .
```

## Find plugins and assets

Ask Codex in a fresh installation to compare a plugin, sprite sheet or sound pack with what the project already provides. The [resource discovery skill](distribution/.agents/skills/discover-resources/SKILL.md) checks costs, terms and compatibility. It leaves purchases, installation and game decisions to the owner. Its plugin handoff includes read-only checks for declared load order and file hashes. See the [disposable plugin trial](specs/008-plugin-integration/checks.md) for a worked example.

## Prepare graphics

[Asset Studio](distribution/studio/asset-studio/README.md) provides local folder import, a searchable library, reversible transforms, walking previews and batch PNG export. Use the same isolated Pillow environment for the editor and asset tests. Select a character visually from a standard eight-character sheet, recolor clothing and correct individual pixels. Export a single walking character. Engine import remains a separate approved operation. See the [merchant workflow](distribution/studio/docs/starting-a-project.md#example-a-town-merchant).

For a read-only MZ map overview, run `python3 .agents/skills/validate-mz-project/scripts/validate.py . --summary` from the installed game root. Static references cannot establish runtime behavior.

See [010 verification](specs/010-multi-engine-efficiency/checks.md) for Godot 4.8 native tests, the optional MCP license blocker and measured MZ usage. Token savings remain unproven.

## Optional MZ MCP integration on macOS

Fresh installs include [local MCP configuration and setup instructions](distribution/studio/mcp/README.md) for macOS. Bootstrap does not download dependencies. Install the pinned package separately only in an authorized test copy. Use the [simulated project check](specs/004-mz-mcp-integration/checks.md) before attempting the scenario on a copy of rpg-studio-playground. Keep my-first-rpg separate.

## Game engineering

For a new system or repeated behavior, the [game engineering skill](distribution/.agents/skills/game-engineering/SKILL.md) guides the choice between native events, existing configuration and shared code. Include the reason and a regression check in the task plan. For lasting decisions, use the [optional template](distribution/studio/templates/architecture.md) in game-owned notes. Updates leave those notes alone.

## Automated playtesting

Use the [gated exit recipe](distribution/studio/mcp/gated-exit.md) for a reproducible browser check. The installed Python checker generates inputs and verifies a saved MCP result offline. It reports a wrong destination separately from an incomplete run.

For cross-map choices, start with the [world-state skill](distribution/.agents/skills/world-state/SKILL.md). Run `python3 studio/world-state/world_state.py scan` from the installed MZ root to inspect switch and variable use. The [command guide](distribution/studio/world-state/README.md) explains how to check a game-owned registry and trace prerequisites or downstream effects before changing an event.

## Verification and roadmap

Run `python3 -m unittest discover -s tests -v` from the studio root. The tests use disposable simulated projects. A separate Codex CLI session discovered both profiles and ran the installed skill. See [004 evidence](specs/004-mz-mcp-integration/spec.md) for specialist checks. Browser rendering and dialogue passed on a disposable MZ 1.10.0 playground copy.

[Operating model](specs/001-studio-foundation/spec.md) · [Agent profiles](specs/002-agent-profiles/spec.md) · [Distribution and evidence](specs/003-studio-distribution/spec.md) · [Roadmap](docs/roadmap.md)

[Vision](docs/vision.md) · [Architecture](docs/architecture.md) · [Roles](docs/agent-responsibilities.md) · [Skills](docs/skills-catalog.md) · [Integrations](docs/integration-strategy.md)

## Independent QA

For a writable lead use the [separate review workflow](distribution/studio/qa/README.md) and [014 upgrade notes](CHANGELOG.md). The installed MZ command is also available from Studio at `distribution/studio/qa/review.py`.
