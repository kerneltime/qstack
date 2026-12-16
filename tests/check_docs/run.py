#!/usr/bin/env python3
"""Exercise check_docs.py --links-only on small git trees: paths ignored by ROOT's own repository are skipped,
and a ROOT inside another repository that ignores it is still checked in full."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parents[1] / ".mise" / "tasks" / "docs" / "check"
BROKEN = "[gone](missing.md)\n"
checks = 0


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def git_init(path):
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True, capture_output=True, timeout=20)


def invoke(root, code, contains=(), label=""):
    global checks
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), "--root", str(root), "--links-only"],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
        env=env,
    )
    output = result.stdout + result.stderr
    require(result.returncode == code, f"{label}: expected exit {code}, got {result.returncode}: {output}")
    for fragment in contains:
        require(fragment in output, f"{label}: missing {fragment!r} in {output}")
    checks += 1


def main():
    with tempfile.TemporaryDirectory(prefix="check-docs-") as directory:
        scratch = Path(directory)

        repo = scratch / "repo"
        git_init(repo)
        (repo / "README.md").write_text("# Repo\n")
        (repo / "notes").mkdir()
        (repo / "notes" / "scratch.md").write_text(BROKEN)
        invoke(repo, 1, contains=("notes/scratch.md:1",), label="broken-link-tracked")
        (repo / ".gitignore").write_text("/notes/\n")
        invoke(repo, 0, contains=("check-docs: OK (1 .md files",), label="broken-link-ignored-dir")
        (repo / ".gitignore").write_text("scratch.md\n")
        invoke(repo, 0, contains=("check-docs: OK (1 .md files",), label="broken-link-ignored-file")

        outer = scratch / "outer"
        git_init(outer)
        (outer / ".gitignore").write_text("/inner/\n")
        (outer / "inner").mkdir()
        (outer / "inner" / "README.md").write_text(BROKEN)
        invoke(outer / "inner", 1, contains=("README.md:1",), label="root-ignored-by-outer-repo")

        plain = scratch / "plain"
        plain.mkdir()
        (plain / "README.md").write_text("# Plain\n")
        invoke(plain, 0, contains=("check-docs: OK (1 .md files",), label="root-in-ignored-scratch")
    print(f"PASS check_docs: {checks} CLI checks")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, OSError, subprocess.SubprocessError) as exc:
        print(f"ERROR self-test: {exc}", file=sys.stderr)
        raise SystemExit(1)
