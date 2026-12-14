# Architecture

Owner → primary Codex session → scoped specialist tasks → one integrated change → independent review → owner decision.

## Boundaries
- Public studio: specifications, future profiles in .codex/agents/, reusable procedures in .agents/skills/, MZ adapter instructions and checks.
- Separate game: project files, world state, art bible, licensed dependencies, tests and a record of the studio revision. Do not assume sibling repositories share instructions.
- Planned bootstrap: preview selected files from a pinned studio revision, detect local edits, require confirmation before overwriting and record what was installed. No automatic synchronization.

## Execution
Use a small board: Ready → In progress → Verification → Owner review → Accepted. Blocked work records a reason and next decision. Keep state in the relevant spec and versioned evidence, not chat alone.

Parallelize independent design and art work only. The engineer serializes MZ writes, including maps, event IDs and shared indexes. Review the diff against the starting revision. On failure, isolate the offending change and retest; never reset unrelated edits. No daemon, scheduler or vector database is required.
