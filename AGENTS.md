# Working on RepoGuide

RepoGuide helps a new teammate find the implementation and test behind a change. An answer must cite lines in a specific Git commit. After a merge, new questions can use the new code while old links still work.

## Start every coding session

1. Read this file, `docs/CONTRACTS.md`, and `docs/STATUS.md`. Open the active ticket in `docs/TASKS.md` and inspect the existing files and tests it mentions. The repository is the source of truth for implemented behavior.
2. Work on the first unfinished ticket whose dependencies are complete. If a test from an earlier ticket is red, reproduce it first and determine whether it blocks this ticket.
3. Add the ticket's acceptance test, observe the relevant failure, implement the smallest working slice, then run the acceptance check and existing suite. Use local fixtures and fake network/model adapters for automated tests.
4. Keep public interfaces compatible with the contracts. When evidence requires a change, update the contract, its callers and tests together. Record the reason in the handoff.
5. Update STATUS with the files changed, exact commands and outcomes, remaining risks, and the next concrete action. Mark a ticket done only when its acceptance checks passed. Record blocked or unrun checks explicitly.

Suggested first-session prompt:

> Read AGENTS.md, docs/CONTRACTS.md, docs/STATUS.md and the active ticket in docs/TASKS.md. Implement that ticket, run its acceptance checks, and update STATUS with evidence and the next action. Stop at the ticket boundary. If the session ends early, leave the exact failing command and what remains.

Start each new session with the same prompt. A fresh session should be able to resume even if the previous chat is unavailable.
