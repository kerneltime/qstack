#!/usr/bin/env python3
"""hazards.py on real quint runs: a variant that does not break the property it names fails the gate."""

import hashlib
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
from expect import SCRIPTS, Cases

HAZARDS = SCRIPTS / "hazards.py"
MODEL = """module model {
  var n: int
  action init = n' = 0
  action step = all { GUARD, n' = n + 1 }
}
"""
# The properties live in their own pinned file; every hazard run uses it unchanged.
PROPS = """module props {
  import model.* from "./model"
  val nonneg = n >= 0
  val below3 = n < 3
  val reachedTwo = n == 2
}
"""


def model(guard):
    return MODEL.replace("GUARD", guard)


FILES = {
    "model.qnt": model("n < 2"),
    "props.qnt": PROPS,
    # Hazards: the guard dropped, so below3 breaks; the guard tightened, so reachedTwo is lost.
    "hazards/bug.qnt": model("true"),
    "hazards/restricted.qnt": model("n < 1"),
    # A hazard that changes nothing breaks nothing.
    "hazards/inert.qnt": model("n < 2"),
    "hazards/noinit.qnt": model("true").replace("action init = n' = 0", "action init = all { false, n' = 0 }"),
    "hazards/broken.qnt": "module model {\n  var n: int\n  action init = n' =\n}\n",
    "good.tsv": "# variant\treplaces\texpect\tname\n"
    "hazards/bug.qnt\tmodel.qnt\tviolates\tbelow3\n"
    "hazards/restricted.qnt\tmodel.qnt\tloses\treachedTwo\n",
    "inert-violates.tsv": "hazards/inert.qnt\tmodel.qnt\tviolates\tbelow3\n",
    "inert-loses.tsv": "hazards/inert.qnt\tmodel.qnt\tloses\treachedTwo\n",
    # bug.qnt breaks below3 only; naming nonneg, which it keeps, must fail.
    "wrong-invariant.tsv": "hazards/bug.qnt\tmodel.qnt\tviolates\tnonneg\n",
    "noinit.tsv": "hazards/noinit.qnt\tmodel.qnt\tviolates\tbelow3\n",
    "broken.tsv": "hazards/broken.qnt\tmodel.qnt\tviolates\tbelow3\n",
    "unpinned-replaces.tsv": "hazards/bug.qnt\tother.qnt\tviolates\tbelow3\n",
    "empty.tsv": "# nothing\n",
    "malformed.tsv": "hazards/bug.qnt\tbreaks\tbelow3\n",
}
BOUNDS = ("--max-steps=5", "--max-samples=20", "--seed=1")


def main():
    cases = Cases(HERE.name)
    with tempfile.TemporaryDirectory(prefix=HERE.name + "-") as directory:
        d = Path(directory)
        for name, text in FILES.items():
            (d / name).parent.mkdir(parents=True, exist_ok=True)
            (d / name).write_text(text)
        (d / "PINS").write_text(
            "".join(f"{hashlib.sha256(text.encode()).hexdigest()}  {name}\n" for name, text in FILES.items())
        )
        (d / "other.qnt").write_text(model("n < 2"))
        (d / "unpinned.tsv").write_text("hazards/bug.qnt\tmodel.qnt\tviolates\tbelow3\n")

        def hazards(code, label, tsv, *args, contains=()):
            cmd = ("python3", "-B", HAZARDS, "--pins", "PINS", "--spec", "props.qnt", "--timeout", "60", tsv, *args)
            return cases.expect(code, label, *cmd, cwd=d, contains=contains)

        hazards(0, "each hazard breaks its property", "good.tsv", *BOUNDS, contains=("hazards OK (2 variants)",))
        hazards(1, "an inert variant violates nothing", "inert-violates.tsv", *BOUNDS, contains=("got PASS",))
        hazards(1, "an inert variant keeps the witness", "inert-loses.tsv", *BOUNDS, contains=("got OBSERVED",))
        hazards(
            1,
            "the variant breaks another invariant than it names",
            "wrong-invariant.tsv",
            *BOUNDS,
            contains=("violates nonneg: got PASS",),
        )
        hazards(1, "an unsatisfiable init is not a violation", "noinit.tsv", *BOUNDS, contains=("got ERROR",))
        hazards(1, "a parse error is not a violation", "broken.tsv", *BOUNDS, contains=("got ERROR",))
        hazards(1, "the hazard list is not pinned", "unpinned.tsv", *BOUNDS, contains=("SPEC PIN MISSING",))
        hazards(1, "the replaced file is not pinned", "unpinned-replaces.tsv", *BOUNDS, contains=("SPEC PIN MISSING",))
        hazards(1, "a refused flag", "good.tsv", "--witnesses", "reachedTwo", contains=("HAZARDS REFUSED",))
        hazards(2, "no hazards listed", "empty.tsv", *BOUNDS, contains=("no hazards listed",))
        hazards(2, "an unknown expectation", "malformed.tsv", *BOUNDS, contains=("expected VARIANT<TAB>",))
    return cases.report()


if __name__ == "__main__":
    raise SystemExit(main())
