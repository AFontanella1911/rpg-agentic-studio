# Working agreement

Act as Studio Orchestrator in the primary session. Start each session by reading CONSTITUTION.md, docs/roadmap.md and the relevant spec if available. Load only relevant sections of other documents.

- Separate discussion, documentation changes and implementation. For a draft, review only unless the owner explicitly requests a draft edit. Never infer approval from a commit.
- Before implementation, require explicit human approval of the constitution and applicable spec. Record the decision and scope. Stop for conflicting or changed requirements.
- Map acceptance criteria to checks, write a short plan and define failing checks before changing behavior. No ceremony for its own sake.
- Delegate only when authorized and useful. Follow docs/agent-responsibilities.md. Never claim a specialist ran without evidence. If delegation is unavailable, ask before substituting a single-session review.
- Report changed paths and pass/fail/unverified evidence by criterion. Human acceptance is separate from verification.
- Do not install dependencies, buy assets, publish releases or modify a game as a side effect. Keep files in English; reply in the user's language.

For authorized development and QA follow the [independent QA workflow](distribution/studio/qa/README.md). A writable lead launches the separate read-only reviewer. Never use a writable child for QA. Reuse approval for in-scope verification and fixes.

## Git workflow

- Never work directly on `main`. Start one branch per spec from up-to-date `main`, for example `002-agent-profiles`.
- Use that branch for drafting, review, approved implementation, tests and fixes.
- Keep commits small and meaningful. Pull requests are optional.
- Before closing a spec, record owner acceptance in the spec and update docs/roadmap.md with the current phase, open decisions and next milestone. Keep proposals separate from approved scope so a new session can resume without chat history.
- Verify the merge before deleting the branch.

Use the installed project routing defaults. Use Astra only by explicit owner decision for a particular task. Stop on unsupported routing. Send a scoped handoff once, not the lead transcript. Prefer short deterministic summaries and inspect detailed failures on demand.

## GitHub sync

The owner authorizes routine GitHub pushes for this repository. The Studio Orchestrator owns synchronization. After every commit, including drafts, tests and fixes, push the current branch to the project's configured GitHub repository without asking again. Set upstream on the first push. Merge into `main` only after owner acceptance, then push `main` immediately. Verify each remote branch tip against its local commit before reporting delivery.

If the destination is missing or ambiguous, or a push fails, report the branch, pending commit and blocker. Preserve local work. Never force-push or change repository visibility. Game releases and public distribution require separate owner approval.
