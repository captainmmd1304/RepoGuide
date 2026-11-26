"""Create the two-commit payments example and print its A/B commit map."""

import argparse
import json
import os
from pathlib import Path
import subprocess


SOURCE = Path(__file__).with_name("payments_demo")


def build_repo(destination: Path) -> dict[str, str]:
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError(f"Destination must be empty: {destination}")

    # Isolate the fixture from caller settings such as signing, filters and hooks.
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_AUTHOR_NAME="RepoGuide Fixture",
        GIT_AUTHOR_EMAIL="fixture@example.invalid",
        GIT_COMMITTER_NAME="RepoGuide Fixture",
        GIT_COMMITTER_EMAIL="fixture@example.invalid",
    )

    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-c", "core.autocrlf=false", *args],
            cwd=destination,
            env=env,
            encoding="utf-8",
        ).strip()

    git("init", "--quiet", "--initial-branch=main", "--object-format=sha1", "--template=")
    for relative in ("README.md", "payments/settings.py", "payments/worker.py", "tests/test_worker.py"):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text((SOURCE / relative).read_text("utf-8"), encoding="utf-8", newline="\n")

    def commit(message: str, date: str) -> str:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        git("add", "--all")
        git("commit", "--quiet", "-m", message)
        return git("rev-parse", "HEAD")

    a = commit("Add payments retry worker", "2025-01-01T12:00:00+00:00")
    settings = destination / "payments/settings.py"
    retry_limit, _, currency = settings.read_text("utf-8").splitlines()
    settings.write_text(currency + "\n", encoding="utf-8", newline="\n")
    (destination / "payments/retry.py").write_text(retry_limit + "\n", encoding="utf-8", newline="\n")
    worker = destination / "payments/worker.py"
    worker.write_text(
        worker.read_text("utf-8").replace(
            "from payments.settings import RETRY_LIMIT", "from payments.retry import RETRY_LIMIT"
        ),
        encoding="utf-8",
        newline="\n",
    )
    b = commit("Move payment retry limit into retry module", "2025-01-02T12:00:00+00:00")
    return {"A": a, "B": b}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New or empty fixture repository directory")
    args = parser.parse_args()
    try:
        print(json.dumps(build_repo(args.destination)))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
