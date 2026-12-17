# 014 verification · 2026-12-17

Target implementation 4db4a6f, baseline 9ffcd3d. macOS, Codex CLI 0.177.4, Python 3.9. The writable Studio Orchestrator used openai-docs. The RPG Maker Engineer ran two scoped assignments on a synthetic repository. Separate Luna high Codex CLI sessions performed independent QA. The Engineer and fixture reviewers reported no skills. No existing game was used.

All 75 suite tests passed. A separate QA session reviewed the Studio evidence gate (AC7, four checks, zero failures or errors) and the 013 layout invariant (AC8, three additions, previous layout preserved, new files excluded from Godot). Both returned PASS. See the [three final reports](reports.json) with ephemeral session IDs removed.

## Evidence by criterion

| ID | Result and observation |
|---|---|
| AC1 | PASS. The lead pinned demo commits and published the Studio branch before and after read-only sessions. |
| AC2 | PASS. The Engineer changed only exit.json. JSON parsing and the integer range 0–16 passed even with the intentionally wrong 13. |
| AC3 | PASS. Distinct ephemeral QA sessions ran while the lead kept write access. No native QA child was used. |
| AC4–5 | PASS on the tested host. The lead wrote an external control in the disposable original. An OS write-open from both read-only and scratch sandbox commands returned EPERM. The control was unchanged. Local temporary writes succeeded only in the scratch case. A separate CLI read-only diagnostic also reported PermissionError on its disposable canary. |
| AC6 | PASS. For a required tile 12, baseline 2ea01dc → 10048f2 returned FAIL with 13. The same Engineer corrected 13 to 12, checked exact JSON and scope, and stopped. A fresh reviewer on d2fdf5f returned PASS. The installed runner repeated both outcomes. These short IDs belong to temporary repositories. |
| AC7 | PASS. Negative tests cover blank and invented observations, exit codes, unsupported votes, stale revisions, duplicate and missing results. An initial scratch review returned UNVERIFIED despite correct stdout. After adding a retained artifact the reviewer checked the bytes and SHA-256 and returned PASS. |
| AC8 | PASS. The real bootstrap installed 013 on an external MZ fixture, previewed and applied 014, then checked managed hashes. The installed runner exercised the positive and negative fixtures. Historical upgrade fixtures cover existing packages and local edit refusal. |
| AC9 | PASS. [Changelog and update commands](../../CHANGELOG.md), [workflow](../../distribution/studio/qa/README.md), [template](../../distribution/studio/templates/qa-plan.json). |

## Reproduce

Run `python3 -m unittest discover -s tests -v` in the existing Studio test environment. The initial QA tests failed on the missing module. An offline documentation check caught external links in the installed guide. The references now live in the Studio spec. A path test exposed a temporary directory alias, fixed by resolving the destination before checking containment.

For a live trial make a local disposable Git project containing only exit.json with integer destination 8. Commit that baseline. Have the assigned writer change it to 13, check bounds and stop, then pin the commit. Use the template with allowed path exit.json, expectation string 12 and argv equivalent to `python3 -B -c 'import json; print(json.load(open("exit.json"))["destination"])'`. Review, correct to 12, pin and repeat without changing the expectation. For a scratch criterion copy the same JSON bytes to test-save.json, read its value and declare the new file as the artifact. Keep raw logs, task plans with machine details and credentials out of version control.

## Limits

The evidence contract verifies recorded observations. It cannot prove a poorly designed test covers the intended behavior. Review plans, the coordinator, the CLI and the OS remain trusted. Independent review of a scoped criterion does not imply a security audit. Other platforms, live browser playtests inside the scratch sandbox, and compatibility with real historical game saves remain UNVERIFIED.
