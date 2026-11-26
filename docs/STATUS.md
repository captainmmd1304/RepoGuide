# Current handoff

**T01 — Passed. T02 — Ready.**

The fixture builder in `fixtures/build_payments.py` creates an offline demo
repository from `fixtures/payments_demo/`. Commit B moves the retry limit out
of `payments/settings.py` and updates the worker's import. The 20 labels in
`eval/questions.json` include 12 development and 8 held-out examples.
`tests/test_payments_fixture.py` checks both commits and their labeled evidence.

`README.md`, `.gitignore`, and `.github/workflows/tests.yml` prepare the project
for GitHub. The workflow runs fixture tests on Ubuntu and Windows.

## Verification

- `python -m unittest discover -s tests` initially failed because
  `fixtures/build_payments.py` did not exist. After implementation, all four
  acceptance tests passed locally and from a clean copy without credentials.
  The acceptance suite runs the three payments tests at both commits.
- `python fixtures/build_payments.py .local/payments` succeeded. Use a new or
  empty destination for each build. A clean copy with CRLF fixture templates
  produced the same commits.
  - A is `c106045a6bdbcfcf64444436352cc6c21019f58c`.
  - B is `cc4661471962bc2b65a47e4271b6b7baa532c2a7`.
- `git -C .local/payments log --format='%H %s' -2` confirmed the expected two
  commits and their order. The project workspace has no Git remote or Git
  metadata. GitHub upload and hosted CI results are pending.

## Next action

Start T02 with the acceptance test for indexing commit A into PostgreSQL with
pgvector. Use the A SHA from the fixture command above. Verify that a repeat
index leaves visible row counts unchanged and that every chunk matches the
original committed lines.

## Handoff format

Replace the current handoff after each session. Preserve significant design decisions in CONTRACTS.

- Ticket and state (ready, in progress, blocked or passed)
- Behavior delivered and files changed
- Exact verification commands, pass/fail results, and checks still unrun
- Any decision affecting the next ticket
- Next ticket or first unfinished step, including a reproduction command for an outstanding failure
