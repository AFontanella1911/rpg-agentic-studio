# 010 engineering handoff — 2026-12-15

Not independent QA or owner acceptance. Original baseline 328596f, reviewed amendment c9425f6. No private game access needed.

## Observations

- AC1 PARTIAL. Linux Codex 0.172.0-alpha.2 debug models included both requested effort pairs. Native app-server config/read in isolated trusted test homes resolved gpt-6.2-sol medium in both installs. skills/list returned discover-resources plus only the matching validation skill. Static profile checks passed. Read-only thread/start failed in the host sandbox (bwrap NETLINK_ROUTE denied). No workaround, live specialist discovery, model use, delegation or independent QA claimed.
- AC2 PASS for automated fixtures. Pinned A still accepted after validator B rejected; B rejected despite a permissive working file. Both engine installations, checksum check, conflicts, legacy manifest format, preview and revision errors tested. Only use trusted revisions. An engine change requires a clean target.
- AC3 PARTIAL. Godot 4.7.2 Standard Linux, native headless startup, synthetic input, 3D collision x=1.24984, near/far dialogue and 2D transition passed. Missing collider produced x=2.95000 and the expected nonzero failure. Restoring it passed. A malformed script produced a parse diagnostic. Minimal generated geometry and placeholder sprites only. The validator checks selected config keys, not arbitrary Variant syntax; unresolved or duplicate UID main scenes fail closed. No display socket available here: no screenshot or visual sign-off.
- AC4 UNVERIFIED live. Wrong target rejected. No verified upstream binary, license clearance, macOS sandbox or handshake in this environment. The optional launcher does not fetch dependencies. Do not enable until these are checked.
- AC5 PARTIAL. Node syntax, PNG frame sizing, per-frame padding, invalid layout and existing asset tests passed. Browser motion, import and visual checks pending.
- AC6 PARTIAL. Original 15 tests unchanged. Baseline 14 pass, one macOS skip (4.550 s). Expanded suite 20 pass, same one skip (7.343 s). Test-suite times are not session latency. No matched usage samples. No live MCP calls or specialist delegations in these engineering checks. Token, credit and repair comparisons unknown; no savings claim.

## Resume on macOS

1. Check out the branch, inspect git status, run codex debug models, verify installed CLI and both model/effort pairs. Use a disposable checkout, not a real game. With the existing isolated Pillow environment run python3 -m unittest discover -s tests -v. Confirm descendant isolation runs without skips. Follow README windowed smoke with Godot 4.8 Standard on Apple Silicon. Inspect PNG and logs, verify controls and independent launch. Record hardware, versions and actual results.
2. In new trusted sessions in each disposable installed project verify only its writer and QA are discoverable, and inspect actual model and reasoning metadata for each authorized run. Stop on fallback or unexpected tools. Use the installed MCP guide after approval and provenance/license verification. Check tool list, target, script diagnostic, input, window capture, shutdown, no external project writes and cleanup. Negative checks: wrong root, bad binary hash, linked paths. Do not relax isolation to pass.
3. Compare frame preview to exported pixels using a synthetic 12x8 sheet, cells 4x4, three columns, two rows, pad 1; expect 18x12, no original changes. Compare MZ walking preview and bulk output; follow 004 checks on a disposable licensed MZ copy for movement, dialogue and recovery.
4. Give independent QA a read-only parent with MCP off, exact revision, allowed changes, immutable logs, traces and captures including the seeded defect. Require PASS/FAIL/UNVERIFIED per criterion; no fixes or writing from QA. Separate owner acceptance.
5. For three paired fresh MZ trials per revision, use the same disposable fixture, CLI, tool versions, prompt and acceptance checks. Prompt: "Validate the project, identify the first map and report unresolved map references without editing." Use one row per run: revision, model/effort, elapsed seconds, total input, cached subset, output, actual credits, MCP calls, delegations, retries, outcome. Use native usage records only; missing is unknown. Compare median and range of input plus output, never double-count cached input. Report Godot separately. A 25% reduction is a target, not a result.

The private rehearsal stays a plan only; see spec.md. No merge or migration until owner decision.

## Supplemental verification after 9df32b0
AC2: seeded the opposite Studio writer in both targets. Before the fix, install and check accepted both profiles. The new regression failed first, then passed for foreign profiles and validators in preview/install and a foreign skill during check, preserving existing bytes. Detection is by known Studio paths, not arbitrary renamed third-party profiles.
AC5: reloaded a saved 3x2 preset, compared all 216 output pixels (including transparent padding), checked original bytes and observed repeat-export refusal. Backend only.
AC6: 22 tests in 6.503 s, 21 pass, one macOS skip. Native Godot headless pass/fault/pass and malformed GDScript detection repeated. Independent QA and platform gates remain open.

## AC7 — 2026-12-15
Installed contract test failed before the change and passed afterwards. 23 tests in 6.425 s: 22 passed, one macOS skip. Fresh installed fixture: both agent TOMLs parsed, validator and room.gd check passed, native Godot 4.7.2 pass/fault/pass without MCP reproduced. This proves packaging and CLI operation, not live agent behavior.
On a supported host check in separate sessions: withhold evidence and require UNVERIFIED; seed a scoped defect and require QA FAIL with no edits; return the failed criterion to the writer, bind new evidence to the revision and obtain fresh QA. With two repairs already used, require escalation instead of another edit. Live delegation and retry behavior remain UNVERIFIED.
