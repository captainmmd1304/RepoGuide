# Implementation tickets

Execute in order. Each ticket builds on the previous one. File locations below are intended module boundaries. Reuse an existing equivalent if the implementation has evolved.

## T01 — Reproducible demo and labels

**Build** in `fixtures/`, `eval/` and `tests/`. Write a script that builds a temporary Git repo with a worker, retry setting, unrelated setting, and a test covering the retry limit. Commit A contains the original setting. Commit B moves it and updates the import. Use fixed metadata for reproducible SHAs. Label 20 questions with expected spans or missing evidence and a development/held-out split. Use symbolic A/B labels resolved by the fixture script.

**Pass when** a fresh checkout can run `python -m unittest discover -s tests` without credentials. Verify that every labeled span exists at the named commit, both versions of the fixture pass their own tests, and the centerpiece question points to a setting and a test. Leave the build command in STATUS.

## T02 — Index and read one local commit

**Build** in `backend/ingest/`, `backend/db/` and `compose.yaml`. Add a migration, a local Git adapter, Python/Markdown chunkers, and a CLI to index a fixture SHA. Add the database integration test command to the project README. Leave GitHub transport for T03.

**Pass when** the CLI indexes A into a fresh database, a second run leaves visible row counts unchanged, and every stored chunk equals the corresponding source lines. Handle Unicode, a decorated Python function, and an empty file. Verify against real PostgreSQL with pgvector.

## T03 — Import and job status through HTTP

**Build** the GitHub adapter, worker, and repository and job routes from CONTRACTS. Fetch content by SHA. Set bounded fetch sizes and network timeouts. Record unsupported or unparseable files so operators can inspect omissions.

**Pass when** a route-level test with a fake GitHub transport takes an import from 202 through a completed job to an active commit. Cover failed fetch, duplicate import, concurrent claim and recovery of an abandoned claim. Verify the API and worker against the same test database.

## T04 — Ask one question through the API

**Build** in `backend/retrieval/` and the questions route. Combine lexical and vector rankings using reciprocal rank fusion. Supply source text and evidence IDs to the generator. Keep provider settings configurable and document how to run one real query.

**Pass when** identifier and paraphrased development questions retrieve the expected fixture evidence. Verify the commit and line ranges in the API response. Exercise missing-test, unknown evidence ID, provider failure, and no-active-snapshot cases. Log real-provider and fake-provider results separately.

## T05 — Update safely after a push

**Build** the signed webhook handler and incremental snapshot update. Reuse unchanged files, handle renamed and deleted paths, and publish the new snapshot atomically. Compare full file manifests when an incremental change list is incomplete.

**Pass when** A stays queryable during a failed or interrupted B build, B becomes active after retry, unchanged files avoid re-embedding, and the saved A link still identifies A. Test duplicate deliveries, wrong signatures, ignored branches, deleted files, and a late worker attempting to promote an obsolete commit.

## T06 — Recruiter-facing demo UI

**Build** in `frontend/`. Show the indexed repo and active commit, a suggested demo question, a question form, answer and clickable citations. Include indexing, partial-answer, empty and failure states. Expose import to the local operator and restrict hosted writes at the API boundary.

**Pass when** a browser smoke test submits the demo question, opens the setting and test citations at the returned SHA, and exercises a visible error state. Verify a visitor cannot invoke hosted import directly. Add the frontend test and build commands to STATUS.

## T07 — Evaluation and release

**Build** a repeatable evaluation runner, CI workflow, README, architecture notes and demo walkthrough. Compare plain code search and RepoGuide. Run the file-upload comparison on the same snapshot and questions, manually if necessary. Record tool settings, inputs and raw outcomes. Provide a one-command local startup path. Use an authorized hosting account and public demo repository when available.

**Pass when** a clean environment can start the app, CI runs backend and frontend checks, and the evaluation report states actual sample sizes, scores, latency and failures. Walk through the two-commit demo, verify public links, and record the short video once hosted. Track missing credentials, unavailable baselines or deployment checks as pending. Write the resume bullet from measured results.
