# 003.1 — Updating an installed Studio

Status: DRAFT for owner review. Implementation is pending explicit approval under the [constitution](../../CONSTITUTION.md). [003](../003-studio-distribution/spec.md) remains the baseline.

## Outcome

Adopt a selected Studio commit in an existing MZ project without reinstalling over local work. Today check compares the manifest keys to the current package, so adding a tool can invalidate an intact older installation.

## Proposed contract

From the Studio checkout, with a backed-up game and no concurrent writers, use the same local full commit ID for both commands.

```sh
python3 tools/bootstrap.py preview-update GAME_ROOT --revision FULL_COMMIT_ID
python3 tools/bootstrap.py update GAME_ROOT --revision FULL_COMMIT_ID
python3 tools/bootstrap.py check GAME_ROOT
```

- Support the complete 005, 006 and 006.1 package layouts initially. Recognize only known complete destination sets in check. Keep check read-only and independent of Git history. Earlier layouts and file removals are deferred.
- For updates, require both commits locally. Verify recorded hashes against the original package bytes and installed files. Read only known package paths from Git without running historical code. Require the target to be the same commit or a descendant with a complete current package.
- Preview reports both revisions, added, changed and unchanged paths, manifest changes and conflicts without writing. Update repeats all checks including 003 project validation and path protections. Refuse missing or modified files, occupied additions, unsafe paths and unsupported layouts before writing. Report relative paths and exit nonzero on failure.
- Write only additions and changed managed files, then the manifest last. Preserve unrelated files including local art and dependencies. A repeated update to the same clean revision writes nothing. On unexpected I/O failure report completed writes and the failing path. Document recovery from backup. No automatic rollback, merging, deletion, dependency installation or game migration.

## Checks and order

Use disposable Git histories and simulated MZ projects. Define failing tests first, then implement baseline checks, preview and update in order. Compare snapshots including hidden files and verify exit codes.

| ID | Failure and passing evidence |
|---|---|
| AC1 | Check accepts intact supported layouts without Git access. Reject an incomplete path set, unsafe entry or invalid hash and identify missing or edited files. No writes. |
| AC2 | Preview 005 to 006.1 lists Asset Studio additions and changed files. Reject missing commits, a divergent target and a forged baseline. Ignore checkout edits. All snapshots remain identical. |
| AC3 | Try a local edit after preview, missing file, occupied addition, symlink, invalid MZ project and unsupported layout separately. Update refuses each without writes inside or outside the target. |
| AC4 | Upgrade from 005 and 006 to 006.1 and from 006.1 to a later fixture. Compare bytes and hashes independently, preserve unrelated content, pass check and verify a repeat writes nothing. |
| AC5 | Inject a write failure after one change. Verify diagnostics and unchanged baseline manifest, restore the fixture from backup following the documented procedure and pass check. Run existing bootstrap tests. |

## Owner decisions

Confirm the proposed 005 minimum and the stop-on-conflict policy. Verification and acceptance remain pending.
