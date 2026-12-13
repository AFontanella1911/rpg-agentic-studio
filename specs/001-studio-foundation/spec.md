# 001 — Minimal delegation loop
Status: DRAFT
Approval: pending

## Goal
As a solo developer I want one Codex session to coordinate a bounded change
and an independent review without running a separate orchestration service.

## Requirements
- R1: The primary session owns scope and integration. It checks approval before delegating.
- R2: Define exactly two initial specialist profiles: developer and QA reviewer.
  The developer edits only assigned paths. QA reports findings without editing.
- R3: Each handoff includes spec ID, allowed paths, expected output and acceptance checks.
- R4: Report checked, failed and unverified criteria separately. If delegation is
  unavailable, report the limitation and request permission for a single-session fallback.
- R5: Keep the trial local, using a disposable fixture outside the game repository.

## Acceptance scenarios
1. Given a draft fixture spec, a request to implement produces no edits or delegation.
2. Given an approved fixture asking to change a heading in demo.md, the developer
   changes only that file. QA checks the heading and diff; the lead cites the evidence.
3. Given an extra change in unrelated.md, QA flags the path and the lead blocks acceptance.
4. With delegation unavailable, no independent review is claimed and no fallback runs
   without consent.

## Out of scope
RPG Maker, MCP, game content, CI, custom scheduling, other roles and cross-repo installation.

## Next step
Review and approve this specification and the constitution. Only then create a short
plan and checks for scenarios 1–4. This draft does not authorize implementation.
