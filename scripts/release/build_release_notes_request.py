"""Build the typed request consumed by the #156 release-notes API."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


def load(path: Path) -> Any:
    return json.loads(path.read_text())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr", type=Path, required=True)
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--commits", type=Path, required=True)
    parser.add_argument("--checks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    pr = load(args.pr)
    files = load(args.files)
    commits = load(args.commits)
    checks = load(args.checks)
    failed = [
        check["name"]
        for check in checks
        if check.get("bucket") not in {"pass", "skipping", "cancel"}
    ]

    repository = os.environ["GITHUB_REPOSITORY"]
    run_id = os.environ["GITHUB_RUN_ID"]
    number = int(pr["number"])
    metadata = {
        "repository": repository,
        "number": number,
        "title": pr["title"],
        "description": pr.get("body") or "",
        "files_changed": [entry["filename"] for entry in files],
        "linked_issue": int(os.environ["RELEASE_ISSUE_NUMBER"]),
        "commits": [
            f"{entry['sha'][:12]} {entry['commit']['message'].splitlines()[0]}"
            for entry in commits
        ],
        "checks": [check["name"] for check in checks],
        "failed_checks": failed,
        "status": "ready",
        "trace_id": f"release-notes-{run_id}",
        "correlation_id": f"{repository}-{number}-{run_id}",
    }
    args.output.write_text(json.dumps({"metadata": metadata}))


if __name__ == "__main__":
    main()
