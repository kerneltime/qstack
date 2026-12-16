#!/usr/bin/env python3
"""Run `quint run` or `quint verify` after the pin check, under a timeout, and decide by exit code and leading tag."""

import argparse
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

PIN_CHECK = Path(__file__).resolve().parent / "check_spec_pins.sh"
REFUSED = ("--trust-smt", "--state-constraints", "--inductive-invariant", "--witnesses")
TAG = re.compile(r"^\[(ok|observed|not observed|violation|warning|error)\] ", re.MULTILINE)
VIOLATED = re.compile(r"^\s*❌ (\S+)\s*$", re.MULTILINE)
LENGTH = re.compile(r"^Trace length statistics: max=([0-9]+),", re.MULTILINE)
PASSING = ("PASS", "OBSERVED")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, f"ERROR arguments: {message}\n")


def refusal(argv):
    """Name the first flag the gate refuses in quint arguments, or return None."""
    observations = 0
    for arg in argv:
        flag = arg.split("=", 1)[0]
        if flag in REFUSED:
            return flag
        observations += flag == "--observation"
    # quint stops at the first observation reached and exits 0, so a second one is never checked.
    return "a second --observation" if observations > 1 else None


def pinned_inputs(argv):
    """Spec and proof files named in quint arguments; each must be pinned."""
    values = (arg.split("=", 1)[-1] for arg in argv)
    return [value for value in values if value.endswith((".qnt", ".lean"))]


def check_pins(root, pins, files):
    """Exit status of check_spec_pins.sh: 0 match, 1 mismatch or unpinned file, 2 usage."""
    return subprocess.run(["bash", str(PIN_CHECK), str(root), str(pins), *files], check=False).returncode


def pinned_files(root, pins):
    """Names listed in the pin file. A pin line is 64 hex digits, two separator characters, then the name."""
    return [line[66:] for line in (Path(root) / pins).read_text(encoding="utf-8").splitlines()]


def run_quint(root, argv, timeout):
    """Run quint in ROOT. Return (exit code, or None after the timeout killed it, and combined output)."""
    with subprocess.Popen(
        ["quint", *argv],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    ) as proc:
        try:
            return proc.communicate(timeout=timeout)[0], proc.returncode
        except subprocess.TimeoutExpired:
            # quint runs its evaluator or Lean as children; kill the whole group.
            os.killpg(proc.pid, signal.SIGKILL)
            return proc.communicate()[0], None


def classify(command, output, code):
    """Return (verdict, violated invariant names). Exit 0 alone never passes."""
    if code is None:
        return "TIMEOUT", []
    tags = TAG.findall(output)
    names = VIOLATED.findall(output)
    # An unsatisfiable init prints [violation] and then crashes; a real violation names its invariant.
    violated = re.search(r"^error: Invariant violated$", output, re.MULTILINE)
    if tags == ["violation"] and code == 1 and names and violated:
        return "VIOLATION", names
    if "warning" in tags:
        return "WARNING", []
    if "not observed" in tags:
        return "NOT_OBSERVED", []
    if code != 0 or len(tags) != 1 or re.search(r"^(?:error:|✗ )", output, re.MULTILINE):
        return "ERROR", []
    if command == "run" and tags[0] == "observed":
        return "OBSERVED", []
    if tags[0] != "ok":
        return "ERROR", []
    if command == "run":
        lengths = LENGTH.findall(output)
        if not lengths:
            return "ERROR", []
        if int(lengths[-1]) < 2:
            return "EMPTY", []
    return "PASS", []


def main():
    parser = Parser(
        description=__doc__,
        epilog=(
            "Order: refused flag, pin check, quint run. Refused: --trust-smt, --state-constraints, "
            "--inductive-invariant, --witnesses and more than one --observation. Every .qnt and .lean file in "
            "the quint arguments and every --require FILE must be listed in PINS. quint runs in ROOT and is "
            "killed with its children after --timeout seconds. Verdicts: PASS ([ok], and for run a trace "
            "longer than its initial state), OBSERVED (run, [observed]), VIOLATION ([violation] naming an "
            "invariant), WARNING, NOT_OBSERVED, EMPTY, TIMEOUT, ERROR, REFUSED, PIN_MISMATCH. Prints quint's "
            "output, then one VERDICT line. Exit 0: PASS or OBSERVED; 1: any other verdict; 2: usage."
        ),
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="directory the pin file names files from")
    parser.add_argument("--pins", required=True, help="pin file, relative to ROOT or absolute")
    parser.add_argument("--require", action="append", default=[], metavar="FILE", help="another file to require pinned")
    parser.add_argument("--timeout", required=True, type=float, metavar="SECONDS")
    parser.add_argument("command", choices=("run", "verify"))
    parser.add_argument("quint_args", nargs=argparse.REMAINDER, metavar="QUINT_ARG")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    flag = refusal(args.quint_args)
    if flag:
        print(f"VERDICT REFUSED {flag}")
        return 1
    status = check_pins(args.root, args.pins, [*pinned_inputs(args.quint_args), *args.require])
    if status:
        if status == 2:
            return 2
        print("VERDICT PIN_MISMATCH")
        return 1
    try:
        output, code = run_quint(args.root, [args.command, *args.quint_args], args.timeout)
    except OSError as exc:
        print(f"ERROR quint: {exc}", file=sys.stderr)
        return 2
    verdict, names = classify(args.command, output, code)
    print(output, end="" if output.endswith("\n") or not output else "\n")
    print(f"VERDICT {verdict}" + (f" {','.join(names)}" if names else ""))
    return 0 if verdict in PASSING else 1


if __name__ == "__main__":
    raise SystemExit(main())
