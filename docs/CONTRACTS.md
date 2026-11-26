# Product and engineering contracts

## Scope and demo

Support public GitHub repositories, the default branch, Python source and Markdown. Use an original small payments service as a controlled fixture. Prepare two commits on the same branch. At A, ask where to change the retry limit and which test covers it. At B, move the setting and update its use. New answers cite B after indexing succeeds. Saved links to A still resolve. Public hosting should allow visitors to query the seeded demo repository. Repository import and webhook setup are operator actions in the hosted demo.

## Components

- Python, FastAPI, PostgreSQL with pgvector, and a separate worker process. Use PostgreSQL as the durable job queue for the MVP. Keep fetching, parsing, retrieval, and answer generation callable independently of HTTP.
- The GitHub source adapter reads files at an immutable SHA. Python parsing uses the standard AST and preserves original line numbers. Markdown chunks retain the heading and original line span.
- Provide embedding and answer-generation adapters. Index and query with the same embedding model and dimension. Run CI with deterministic fakes. A real-provider smoke check exercises the generation path before the demo. Credentials belong in environment variables.
- React with TypeScript consumes the HTTP API. Docker Compose runs the local application and database. GitHub Actions runs the automated checks.

## Persistence and consistency

- A repository has a default branch, desired commit and active snapshot. A snapshot belongs to one repository and commit. Chunk data includes source text, symbol or heading, line span and a searchable representation.
- A snapshot maps paths to immutable indexed file versions. Reuse an unchanged file version across commits. A rename changes the path mapping. A deletion omits the mapping from the next snapshot. Always build citation URLs using the queried snapshot's commit and path, including when reusing chunks.
- Jobs are unique per repository and target commit. Claims must be atomic and recoverable after a worker exits. Retrying a job must not duplicate visible data. Store an outcome and diagnostic message for failed jobs.
- A query captures the active snapshot once and uses it throughout retrieval and generation. Only a complete snapshot may become active. Promotion must check that the target is still desired inside the transaction. An older worker finishing late cannot replace a newer snapshot. Treat webhooks as wake-ups to reconcile the current default-branch head. Serialize reconciliation per repository so late events cannot regress the desired commit.

## HTTP surface

| Route | Contract |
|---|---|
| POST /api/repos | Accept an owner and repository name. Resolve its public default-branch head and queue ingestion. Return 202 with repo_id and job_id. |
| GET /api/repos/{id} | Return the repo name, active_commit, desired_commit and most recent job status. active_commit can be null. |
| GET /api/jobs/{id} | Return queued, running, succeeded or failed plus an actionable message on failure. |
| POST /api/repos/{id}/questions | Accept a nonempty question. Return commit, answer, evidence_status and citations. Return 409 if there is no complete snapshot. |
| POST /api/webhooks/github | Verify the GitHub signature on the raw request body before queuing work. Ignore irrelevant branches and events. Replayed deliveries are harmless. |

Each citation contains path, start_line, end_line and a GitHub blob URL pinned to the full SHA. Lines are one-based and inclusive. The generator can select only from retrieved evidence IDs. The server resolves and validates citations. Use evidence_status values supported, partial and insufficient. Describe missing evidence in the answer. Do not equate failure to retrieve a test with proof that none exists.

## Evaluation

Store each labeled question with its commit, split, evidence status and expected path/line spans. Include implementation-plus-test pairs, identifier queries, natural language, and missing evidence. Keep held-out labels out of retrieval tuning. Report top-five retrieval hit rate on answerable questions, full coverage of required spans for multi-part questions, verified citations divided by citations returned, and latency with sample count and model configuration. A returned span counts as a retrieval hit if it overlaps a required span in the correct path and commit. Score required spans individually for full coverage. Compare the same code, questions and commit across methods. Record unavailable comparison runs as unrun.
