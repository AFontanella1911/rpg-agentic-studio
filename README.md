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

## Start a game session

Open the game folder in Codex and ask it to validate the project and help plan the first playable minute. Follow the [first-session guide](distribution/studio/docs/starting-a-project.md). To run the read-only structure and map reference check yourself, run this from the game root.

```sh
python3 .agents/skills/validate-mz-project/scripts/validate.py .
```

## Find plugins and assets

Ask Codex in a fresh installation to compare a plugin, sprite sheet or sound pack with what the project already provides. The [resource discovery skill](distribution/.agents/skills/discover-resources/SKILL.md) checks costs, terms and compatibility. It leaves purchases, installation and game decisions to the owner.

## Prepare graphics

[Asset Studio](distribution/studio/asset-studio/README.md) provides local folder import, a searchable library, reversible transforms, walking previews and batch PNG export. Use the same isolated Pillow environment for the editor and asset tests. The first engine preset supports single walking characters. Engine import remains a separate approved operation.

## Optional MZ MCP integration on macOS

Fresh installs include [local MCP configuration and setup instructions](distribution/studio/mcp/README.md) for macOS. Bootstrap does not download dependencies. Install the pinned package separately only in an authorized test copy. Use the [simulated project check](specs/004-mz-mcp-integration/checks.md) before attempting the scenario on a copy of rpg-studio-playground. Keep my-first-rpg separate.

## Verification and roadmap

Run `python3 -m unittest discover -s tests -v` from the studio root. The tests use disposable simulated projects. A separate Codex CLI session discovered both profiles and ran the installed skill. See [004 evidence](specs/004-mz-mcp-integration/spec.md) for specialist checks. Browser rendering and dialogue passed on a disposable MZ 1.10.0 playground copy.

[Operating model](specs/001-studio-foundation/spec.md) · [Agent profiles](specs/002-agent-profiles/spec.md) · [Distribution and evidence](specs/003-studio-distribution/spec.md) · [Roadmap](docs/roadmap.md)

[Vision](docs/vision.md) · [Architecture](docs/architecture.md) · [Roles](docs/agent-responsibilities.md) · [Skills](docs/skills-catalog.md) · [Integrations](docs/integration-strategy.md)
