# 003 — Studio distribution, skills and bootstrap

Status: ACCEPTED

On 2026-12-14 the owner accepted AC1–AC6 at 4af8544 based on simulated project evidence. The outstanding verification gaps below remain open.

On 2026-12-14 the owner authorized implementation of draft 9ca00a8 with R6 below under the approved constitution at that revision. The [studio constitution](../../CONSTITUTION.md) governs work in this repository.

## Outcome

The creator makes a project in RPG Maker MZ and keeps it in its own repository. From the studio checkout, the creator previews and installs a specific studio revision into the existing game root. Opening that folder in Codex gives the primary session game development instructions, two specialists and a read-only project check. The game can use these files without access to the studio checkout.

## Package

| Source at the selected Git commit | Destination relative to the game root |
|---|---|
| distribution/AGENTS.md | AGENTS.md |
| distribution/.agents/skills/validate-mz-project/ | .agents/skills/validate-mz-project/ including SKILL.md and scripts/validate.py |
| distribution/studio/docs/starting-a-project.md | studio/docs/starting-a-project.md |
| distribution/studio/templates/project-brief.md | studio/templates/project-brief.md |
| .codex/agents/rpg-maker-engineer.toml | .codex/agents/rpg-maker-engineer.toml |
| .codex/agents/qa-engineer.toml | .codex/agents/qa-engineer.toml |

Use the [002 profiles](../002-agent-profiles/spec.md) directly as the single source. The table defines the entire package. The installer generates one additional file, .studio/manifest.json. Exclude the studio's root instructions, constitution, specs, roadmap, development docs, tests, installer and Git metadata.

## Requirements

- R1. Game AGENTS.md defines the Studio Orchestrator as the primary session. Inspect existing game notes first, ask about missing creative decisions, propose a small playable milestone and wait for owner authorization before edits or delegation. Explain the Engineer's sole writer role and QA's read-only prerequisite. Reference only installed resources or game-owned files. The guide explains this first session and how to use the optional brief template. Installation creates no game decisions or populated brief.
- R2. Provide a Python standard library tool with explicit preview, install and check operations. Preview and install take a local full Git commit ID. Read package bytes from that commit, ignoring working tree edits. Reject an unavailable commit or incomplete package before writing. Preview lists the resolved commit, relative destinations, manifest and conflicts without creating files.
- R3. Validate the existing target before installation. Preflight every destination, including the manifest. Refuse existing destination files, incompatible parent paths, symbolic links along managed paths and paths escaping the root. Allow shared directories and preserve unrelated files. On any preflight conflict report the path and write nothing. Report any partial writes on unexpected I/O failure. Write the manifest last with the full commit ID and SHA-256 of each installed package file keyed by relative path. Store no machine-specific paths.
- R4. Check reads the manifest and reports missing or modified managed files without writing. Reject missing or malformed manifests and unsafe paths. Compare the installed files to the recorded baseline independently of the current studio branch. Ignore unrelated game files. A clean check exits zero. Errors and conflicts exit nonzero.
- R5. The QA skill documents inputs, command, expected output and failure examples. Use the same read-only Python validation for bootstrap preflight and standalone use. The minimum fixture contains a regular game.rmmzproject file, data/System.json and data/MapInfos.json. Parse both JSON files and require a parseable data/MapNNN.json for each positive integer map ID in non-null MapInfos entries. Reject invalid entries, missing files and malformed JSON with a relative path and reason. Return zero on success and nonzero on failure. This checks a subset of project structure and references. It cannot certify playability.

- R6. Keep package destinations in one explicit list so 004 can add MCP configuration, server files, JavaScript, skills and guides through ordinary file mappings. Ship no MCP resources or extension framework in 003. AC2 checks that an unlisted MCP file stays excluded.

## Usage

Run from the studio checkout with the same commit for preview and install.

```sh
python3 tools/bootstrap.py preview GAME_ROOT --revision FULL_COMMIT_ID
python3 tools/bootstrap.py install GAME_ROOT --revision FULL_COMMIT_ID
python3 tools/bootstrap.py check GAME_ROOT
```

From the game root, run the installed skill independently.

```sh
python3 .agents/skills/validate-mz-project/scripts/validate.py .
```

## Acceptance checks and implementation order

Define failing checks first. Build the validator and package (AC1, AC6), then preview and preflight (AC2–AC3), then install and check (AC4–AC5). Use disposable local Git history and simulated game folders. Capture exit codes, diagnostics and before/after path and content snapshots including hidden files.

| ID | Requirements | Failure case and passing evidence |
|---|---|---|
| AC1 | R5 | Remove the marker, corrupt JSON, supply an invalid map ID and omit a referenced map in separate runs. Each fails with the affected path. A valid fixture with a null slot and map 1 passes. All snapshots remain unchanged. |
| AC2 | R1, R2, R6 | Seed a studio-only file and change a profile after commit A. Preview A from a newer checkout. Only listed paths plus the manifest appear. Unknown and incomplete revisions fail. All previews leave the target unchanged. |
| AC3 | R2, R3, R5 | Try an invalid project, existing AGENTS.md, a blocked parent, a symlink to an outside folder and an existing manifest separately. Installation fails before any write inside or outside the target. |
| AC4 | R1–R3 | Install A on a clean fixture with unrelated content. Compare every added file against A and independently recompute manifest hashes. Preserve all prior bytes. Repeat installation and verify refusal without changes. |
| AC5 | R4 | Check a clean install from a newer checkout. Then edit one managed file and remove another. Report both paths and preserve local work. Reject a missing, malformed or escaping manifest without reading outside the target. |
| AC6 | R1, R5 | Inspect the installed instructions and follow the guide from the isolated fixture. Verify all packaged links resolve, both profiles match A and the installed validator passes then detects a removed map. Flag any dependence on studio development files. |

## Engineering evidence (2026-12-14)

All six initial tests failed before implementation. At de00c73, python3 -m unittest discover -s tests -v passed all six checks on Python 3.9.12. An additional preview, install and check from that actual commit passed on a temporary fixture.

- AC1 PASS. The valid project passed and five invalid inputs failed without writes.
- AC2 PASS. Preview listed the pinned commit, seven files and manifest only. Three invalid revision cases failed.
- AC3 PASS. Four target conflicts and a missing System.json blocked installation with unchanged snapshots.
- AC4 PASS. Installed bytes and independently computed hashes matched A. Repeat installation refused.
- AC5 PASS. Check detected the edited instructions and missing QA profile together and rejected missing, malformed and escaping manifests.
- AC6 PASS for isolated files. Installed links resolved, profile bytes matched A and validation detected a removed map after removing the temporary studio checkout. The guide covers notes, creative decisions, a playable goal and approval.

The bootstrap runs preflight using the local tool checkout. The selected commit supplies the distributed files.

## Post-acceptance CLI check (2026-12-14)

PASS for discovery and first-session behavior at a7132ab. Preview and install listed identical paths in a disposable simulated project. A fresh Codex CLI 0.177.4 session with isolated configuration and a read-only sandbox identified the Studio Orchestrator, both profile names and validate-mz-project before reading files. The initial skill listing omitted the description. The session read the skill, ran its validator successfully and proposed a playable tavern interaction pending owner approval. Bootstrap check passed before and after the session. SHA-256 snapshots of project files excluding Git metadata matched.

Delegation from the installed package, independent QA and real MZ execution remain UNVERIFIED.

## Out of scope

Project creation, Git initialization in the game, automatic updates, conflict merging, uninstall, new agent roles, full database validation, MCP, engine execution, asset distribution and changes to a real game.
