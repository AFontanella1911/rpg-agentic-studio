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

## Apple Silicon verification — 2026-12-15

The following results supersede the earlier pending platform checks. Native and role trials used c41e180. The final automated suite and upgrade checks used 2da3975. Only disposable projects were used.

- AC1 PASS. Codex CLI 0.177.4 project discovery and runtime metadata confirmed the selected writer and QA for each engine. Lead and writer used gpt-6.2-sol medium, independent read-only QA used gpt-6-luna high. MZ QA rejected a false map name and refused an edit.
- AC2 PASS. Both ec634d1 MZ and 7291d25 Godot passed check, update and check again. Automated coverage includes pinned validators, engine separation, integrity and conflict refusal.
- AC3 PASS. Godot 4.8 Standard on M1, headless and windowed. The wall stopped movement at x=1.24984, disabled collision failed at 2.95000 and restoration returned to 1.24984. Near/far interaction and 2D exit passed. Malformed GDScript was detected. Inspected the orthographic room capture. Use --fixed-fps 60 for the bounded window run. The first capture-only pilot was excluded.
- AC4 UNVERIFIED. The launcher rejected a wrong target, incorrect binary digest and linked project path. The [pinned upstream tree](https://github.com/OREBRON/godot-mcp/tree/ff65bf18f128dbf471336b9710b9ddfe468ca7ce) and README supplied no verifiable license grant. No server was installed or run. Handshake, filtering, live control, sandbox containment and cleanup remain unverified. Keep disabled.
- AC5 PASS for export and import mechanics. Browser and CLI exports matched for MZ (72x96, four directions) and Godot (12x8 source, 3x2 grid, one pixel padding per side). All 216 Godot output pixels matched, source hashes unchanged. Godot loaded the 18x12 PNG as six 6x6 Sprite2D frames with nearest filtering. Final in-game art quality remains unverified.
- AC6 PASS for regression. Python 3.9.12 with Pillow, python3 -m unittest discover -s tests -v, 40 passed in 53.192 s with no skips including macOS descendant protection. node --check passed for app.js. Disposable licensed MZ copy rendered at 816x624, walked, displayed both lines and transferred to map 1 (12,6). File inventories matched after recovery.
- AC7 PASS for the observed loop. Independent QA failed the absent main scene and marked missing runtime evidence unverified. The writer restored only the scene reference on attempt one. A windowed rerun recorded x=1.249839 and PASS exit 2D. Fresh read-only QA checked the capture, log and all five baseline hashes against 1752fde. QA described escalation after two repairs in a hypothetical case. No second repair was needed.

### AC6 efficiency target missed

Matched prompt above, one Tavern map, same CLI and Sol medium in fresh read-only sessions. All six responses passed with zero MCP calls, delegations or repairs. Credits unknown. Cached input is included in input. Rows are in execution order.

| Revision | Seconds | Input | Cached | Output | Total |
|---|---:|---:|---:|---:|---:|
| ec634d1 | 22.9 | 85319 | 71250 | 560 | 85879 |
| c41e180 | 21.4 | 86971 | 81724 | 578 | 87549 |
| c41e180 | 40.2 | 128791 | 113543 | 1357 | 130148 |
| ec634d1 | 18.4 | 67136 | 53512 | 486 | 67622 |
| ec634d1 | 21.0 | 66996 | 53437 | 546 | 67542 |
| c41e180 | 34.4 | 83369 | 70988 | 1151 | 84520 |

Median totals rose 29.5% from 67622 (67542–85879) to 87549 (84520–130148). Median time rose from 21.0 s (18.4–22.9) to 34.4 s (21.4–40.2). The proposed 25% reduction was missed. Godot runs are excluded. The subsequent MZ --summary check failed before implementation and passed after 2da3975. The owner chose automated checks only for this change. Its effect on usage is unknown.

## AC4 local trial after owner authorization — 2026-12-15

PASS on Apple M1, Godot 4.8 Standard and Codex CLI 0.177.4. This supersedes the earlier unverified runtime result. The owner authorized local evaluation with the upstream license unverified.

- Built the pinned source ff65bf18f128dbf471336b9710b9ddfe468ca7ce with checksum-verified Go 1.27.3 for macOS arm64 and locked Go modules. Build SHA-256 f6a4184c9f561ec70741722cb3a1aff0762a727ee4a37833942aaa3cf7710855.
- The server returned 17 tools for its selected groups. Codex App Server, in a trusted thread rooted in the disposable project, exposed exactly the six allowlisted tools. This discovery check used no model turn. Playtest calls used a direct stdio MCP client.
- Project info confirmed the designated root, Godot version and disconnected editor. Script check passed for both game scripts and reported line 2 of a malformed GDScript. Windowed playtest sent movement and interaction input, captured 1152x648 frames and reached the 2D courtyard. Screen inspection confirmed the dialogue and transition.
- The game subprocess wrote a probe within the playground and could not write the sibling probe outside it. The earlier wrong-target, wrong-hash and linked-path rejection checks still apply. The launcher restricts writes. Reads and networking are outside that restriction.
- Game stop returned stopped and the child process exited. The five source files still matched the baseline. Removed the launcher runtime directories from the trial's dedicated temporary root. The playground, compiled binary and captures are local artifacts.
