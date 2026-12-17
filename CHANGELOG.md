# Studio changelog

## 014 — Independent QA workflow · accepted 2026-12-17

- A writable lead can run a separate read-only QA CLI session against two pinned Git snapshots. No native permission override is assumed. The owner retains final acceptance.
- MZ kits add a [review command and operating guide](distribution/studio/qa/README.md) and [plan template](distribution/studio/templates/qa-plan.json). The shared QA profile still requires read-only native delegation. The MZ writer must stop before review.
- A supported sandbox, scoped paths, exact command evidence and an independent finding are required for PASS. Scratch checks run in separate temporary copies. macOS is the qualified target. Missing support produces UNVERIFIED.
- No changes to engine data or save formats. Godot development stays paused.

### Upgrade from 013

Use a trusted local Studio checkout containing both revisions. Start on a dedicated branch in the game with a clean worktree. Set STUDIO to the Studio directory, GAME to the game root and REV to the full reviewed 014 commit ID. Run from outside the game.

```sh
python3 "$STUDIO/tools/bootstrap.py" check "$GAME"
python3 "$STUDIO/tools/bootstrap.py" preview-update "$GAME" --revision "$REV"
python3 "$STUDIO/tools/bootstrap.py" update "$GAME" --revision "$REV"
python3 "$STUDIO/tools/bootstrap.py" check "$GAME"
```

Inspect the preview before applying. Stop on edited managed files or an unexpected delta. Preserve local changes and resolve ownership before retrying. Expect the two agent profiles, game instructions, review command, guide, template and manifest. Review the diff, commit and sync the game branch. Reload agent configuration in a fresh session. Test a known failure and correction on a disposable project before relying on the workflow. To recover, revert only the upgrade commit on its branch and verify the previous manifest. No automatic game migration or release publication.
