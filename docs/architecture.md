# Architecture

Owner → primary Codex session → scoped specialist tasks → one integrated change → independent review → owner decision.

## Boundaries
- Public studio: specifications, future profiles in .codex/agents/, reusable procedures in .agents/skills/, engine-specific instructions and checks.
- Separate game: project files, world state, art bible, licensed dependencies, tests and a record of the studio revision. Do not assume sibling repositories share instructions.
- Selective bootstrap: preview selected files from a pinned studio revision, detect local edits, reject overwrites and record what was installed. No automatic synchronization.

## Execution
Use a small board: Ready → In progress → Verification → Owner review → Accepted. Blocked work records a reason and next decision. Keep state in the relevant spec and versioned evidence, not chat alone.

Parallelize independent design and art work only. The selected engineer serializes native scene or MZ writes, including maps, event IDs and shared indexes. Review the diff against the starting revision. On failure, isolate the offending change and retest; never reset unrelated edits. No daemon, scheduler or vector database is required.

## Decisions and evidence
The approved constitution governs the approved spec. Architecture, procedures and tools support that spec. The lead resolves technical choices within scope. If requirements conflict or change, stop affected work and ask the owner to resolve the conflict and approve any amendments before resuming.

Record the owner's explicit decision, date, scope and approved revisions of both documents in the relevant versioned spec or decision record. A commit alone does not grant approval. Ask before incurring costs, including paid service calls.

Keep studio decisions and checks in the studio repository. Keep game evidence, licensed materials and the studio revision used in the game workspace. The lead summarizes changed paths, evidence and verdict per criterion. Record review independence separately from the owner's acceptance decision.

## Agents, skills and tools
An agent exercises judgment within an assignment. A skill describes a repeatable procedure. A tool performs a concrete operation. Prefer deterministic tools for mechanical steps. Give each specialist only the relevant instructions, criteria, inputs and dependencies.

## Baseline and recovery
Before writes, record the starting revision or snapshot, existing local changes, allowed paths and recovery steps. If existing edits cannot be distinguished from planned work, block before writing. Compare the result with that baseline, including untracked files.

On unexpected changes, stop integration. Record the blocker, responsible role and evidence needed to resume. The writer isolates the cause and corrects only their own changes. Resume verification once the blocker is resolved and rerun affected checks. Only the owner can mark work Accepted.
