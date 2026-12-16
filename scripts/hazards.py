#!/usr/bin/env python3
"""Run each hazard variant through the quint gate and fail unless it breaks the property it names."""

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

from quint_gate import Parser, check_pins, classify, pinned_files, refusal, run_quint

# violates: a weakened variant must violate the invariant. loses: an over-restricted variant must lose the witness.
EXPECT = {"violates": ("--invariant", "VIOLATION"), "loses": ("--observation", "NOT_OBSERVED")}
NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
ROW = "VARIANT<TAB>REPLACES<TAB>violates|loses<TAB>NAME"


def read_hazards(path):
    rows = []
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != 4 or fields[2] not in EXPECT or not NAME.fullmatch(fields[3]):
            raise ValueError(f"{path}:{no}: expected {ROW}")
        rows.append(fields)
    if not rows:
        raise ValueError(f"{path}: no hazards listed")
    return rows


def staged(root, pinned, variant, replaces, scratch):
    """Copy the pinned files into SCRATCH, with VARIANT's bytes in place of REPLACES."""
    for name in pinned:
        (scratch / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / (variant if name == replaces else name), scratch / name)
    return scratch


def main():
    parser = Parser(
        description=__doc__,
        epilog=(
            f"HAZARDS is a TSV, relative to ROOT, of {ROW} rows; blank and # lines are ignored. VARIANT is a "
            "copy of the pinned file REPLACES with one hazard in it. The hazard list, every variant, every "
            "replaced file and SPEC must be listed in PINS. Each row runs in a scratch copy of the pinned files "
            "with VARIANT in place of REPLACES, so every other file, the properties included, is the pinned one: "
            "`quint run SPEC --invariant=NAME` or `--observation=NAME` with the QUINT_ARGs, under --timeout. A "
            "row passes only on VIOLATION naming its invariant, or NOT_OBSERVED; a pass, timeout or error "
            "fails it. A lost witness is a bounded result: name the bounds in QUINT_ARGs. Exit 0: every row "
            "passes; 1: a row fails, a pin check fails or a flag is refused; 2: usage."
        ),
    )
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--pins", required=True, help="pin file, relative to ROOT or absolute")
    parser.add_argument("--spec", required=True, metavar="SPEC.qnt", help="the module file quint runs")
    parser.add_argument("--timeout", required=True, type=float, metavar="SECONDS", help="per variant")
    parser.add_argument("hazards", metavar="HAZARDS")
    parser.add_argument("quint_args", nargs=argparse.REMAINDER, metavar="QUINT_ARG")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    flag = refusal(args.quint_args)
    if flag:
        print(f"HAZARDS REFUSED {flag}")
        return 1
    try:
        rows = read_hazards(args.root / args.hazards)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))
    status = check_pins(args.root, args.pins, [args.hazards, args.spec, *(name for row in rows for name in row[:2])])
    if status:
        return status
    pinned = pinned_files(args.root, args.pins)
    failed = 0
    for variant, replaces, expect, name in rows:
        flag, want = EXPECT[expect]
        try:
            with tempfile.TemporaryDirectory(prefix="hazard-") as directory:
                scratch = staged(args.root, pinned, variant, replaces, Path(directory))
                argv = ["run", args.spec, f"{flag}={name}", *args.quint_args]
                output, code = run_quint(scratch, argv, args.timeout)
        except OSError as exc:
            print(f"ERROR hazard {variant}: {exc}", file=sys.stderr)
            return 2
        verdict, names = classify("run", output, code)
        if verdict == want and (want != "VIOLATION" or name in names):
            print(f"ok    {variant}  {expect} {name}")
        else:
            failed += 1
            print(f"{output}FAIL  {variant}  {expect} {name}: got {verdict} {','.join(names)}".rstrip())
    if failed:
        print(f"HAZARDS FAIL: {failed}/{len(rows)} variants did not break their property")
        return 1
    print(f"hazards OK ({len(rows)} variants)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
