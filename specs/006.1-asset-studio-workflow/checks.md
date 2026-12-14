# 006.1 verification — 2026-12-14

The initial tests failed on missing grid suggestions, edge removal and preset transfer. All 18 tests passed at e2978a3 using the isolated 006 Python environment and python -m unittest discover -s tests -v. No new dependencies.

## AC1 — Project boundaries

The official bootstrap installed into two independent roots. The licensed test copy contained one People1 source. A separate demo reopened a copy of the previous catalog, retained its metadata and identified the local library. A concurrent CLI scan of the open demo exited with a lock error on macOS. In the first-session walkthrough, an unchanged stock NPC uses its existing sheet and index directly. No art edit is required. This last branch was checked by inspection.

## AC2 — Layout selection

Tests cover single, eight-character and ambiguous layouts. The browser displayed all eight People1 thumbnails and selected the fifth, at crop [0,192,144,192]. On a separate 24-pixel fixture the fifth thumbnail selected [0,96,72,96]. Swapping the first and last column produced [2,1,0]. Undo returned the original mapping. Suggestions remain optional. Numeric grid inputs handle different frame sizes.

## AC3 — Reversible edits

A synthetic enclosed-color test retained the center while clearing border pixels within tolerance. Operator input sampled four brown colors in Chrome and replaced them with teal shades. A pencil mark and erasure at (4,4) followed by undo, redo and undo twice removed only the test strokes. The saved export retained four color replacements.

## AC4 — Batch replay

The previous catalog opened without conversion. A CLI export in a separate staging directory matched the browser PNG byte for byte (SHA-256 3f6726d8ff03897a93700f70833e74de05fc03bdd1e8bc353b72937e096071f0). Automated checks cover stale review invalidation, stroke isolation, unknown rights and collisions.

## AC5 — Temporary playground

The owner authorized only a disposable trial. The Engineer used local file tools in a separate session with MCP disabled. Against the clean licensed copy at abc47c4 the only changes were the staged PNG copied to img/characters and event 1 on Map001 at (8,4). The event uses character index 0 and in-place step animation. A loopback Chrome session started a new game. Independent read-only QA compared the editor preview, parsed diff, hashes and 30 captures. The teal coat and all three front-facing poses were visible without clipping. Four captures differed from the immediately preceding sampled pose. Exact timing and travel in other directions were outside this check. Later lock and thumbnail corrections were checked separately on the demo. Captures remain private outside Git.

The Engineer restored the verified original map and removed the matching imported copy. All 1,341 file hashes matched the baseline. QA did not modify any project file.
