# RepoGuide

RepoGuide helps developers find the implementation and test behind a change
using citations pinned to a Git commit. The first milestone provides a
two-commit payments fixture and 20 labeled onboarding questions.

## Run the tests

Use Python 3.10+ and Git 2.29+. The fixture and tests use standard-library
Python and work offline.

```sh
python -m unittest discover -s tests
```

## Build the payments fixture

```sh
python fixtures/build_payments.py .local/payments
```

Use a new or empty directory. The command prints a JSON map of A and B to
full SHAs and leaves B checked out on `main`. The retry limit moves from
`payments/settings.py` at A to `payments/retry.py` at B. Both commits contain
the test that checks how many times the worker calls the gateway.

The labels in [eval/questions.json](eval/questions.json) use A/B and one-based,
inclusive line spans. Use the development split for retrieval tuning and
reserve the held-out split for evaluation.

## GitHub

Push the project files to the RepoGuide repository. Keep generated fixture
repositories under the ignored `.local/` directory. GitHub Actions runs the
fixture suite on Ubuntu and Windows for pushes and pull requests.

See the [engineering contracts](docs/CONTRACTS.md), [tickets](docs/TASKS.md),
and [current handoff](docs/STATUS.md) for the remaining implementation.
