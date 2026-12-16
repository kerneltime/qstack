#!/usr/bin/env python3
"""check_spec_pins.sh fails on every edit, removal or unpinned file it was written for."""

import hashlib
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
from expect import SCRIPTS, Cases

PINS = SCRIPTS / "check_spec_pins.sh"


def pin(directory, out, *names):
    lines = (f"{hashlib.sha256((directory / n).read_bytes()).hexdigest()}  {n}\n" for n in names)
    (directory / out).write_text("".join(lines))


def main():
    cases = Cases(HERE.name)
    with tempfile.TemporaryDirectory(prefix=HERE.name + "-") as directory:
        d = Path(directory)
        (d / "lease.qnt").write_text("module lease {}\n")
        (d / "lease props.qnt").write_text("module props {}\n")
        pin(d, "PINS", "lease.qnt", "lease props.qnt")
        (d / "EMPTY").write_text("")
        run = lambda code, label, *args, **kw: cases.expect(code, label, "bash", PINS, *args, cwd=d, **kw)
        run(0, "pins match", ".", "PINS", contains=("spec pins OK (2 files)",))
        run(0, "required files are pinned", ".", "PINS", "lease.qnt", "lease props.qnt")
        run(1, "required file is not pinned", ".", "PINS", "proofs.lean", contains=("SPEC PIN MISSING",))
        run(1, "empty pin file", ".", "EMPTY")
        run(1, "pin file is absent", ".", "NOPE", "lease.qnt")
        run(2, "too few arguments", ".")
        (d / "lease.qnt").write_text("module lease {}\n// weakened\n")
        run(1, "pinned file was edited", ".", "PINS", contains=("SPEC PIN MISMATCH",))
        pin(d, "PINS2", "lease props.qnt")
        (d / "lease props.qnt").rename(d / "gone.qnt")
        run(1, "pinned file was removed", ".", "PINS2")
    return cases.report()


if __name__ == "__main__":
    raise SystemExit(main())
