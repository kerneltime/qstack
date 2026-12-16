#!/usr/bin/env python3
"""Exercise qstack_cli.py: gates pass their arguments and exit code through, and doctor reports the toolchain."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLI = HERE.parents[1] / "qstack_cli.py"
checks = 0


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def invoke(*args, code, contains=(), label="", env=None):
    global checks
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), *map(str, args)],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )
    output = result.stdout + result.stderr
    require(result.returncode == code, f"{label}: expected exit {code}, got {result.returncode}: {output}")
    for fragment in contains:
        require(fragment in output, f"{label}: missing {fragment!r} in {output}")
    checks += 1
    return output


def main():
    with tempfile.TemporaryDirectory(prefix="qstack-cli-") as directory:
        scratch = Path(directory)
        # quint_gate refuses the flag before it reads pins or runs quint, so no quint is needed here.
        invoke(
            "gate",
            "quint-gate",
            "--pins",
            "PINS",
            "--timeout",
            "5",
            "run",
            "spec.qnt",
            "--trust-smt",
            code=1,
            contains=("VERDICT REFUSED --trust-smt",),
            label="quint-gate-refused",
        )
        invoke("gate", "quint-gate", "run", code=2, contains=("ERROR arguments",), label="quint-gate-usage")
        invoke("gate", "trace-coverage", code=2, contains=("Usage: trace_coverage.sh",), label="shell-gate-usage")
        # doctor: a quint older than 0.35.0 and a Veil that was never built are reported missing.
        bin_dir = scratch / "bin"
        bin_dir.mkdir()
        (bin_dir / "quint").write_text("#!/usr/bin/env bash\necho 0.34.2\n")
        (bin_dir / "quint").chmod(0o755)
        quint_home = scratch / "quint-home"
        env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", QUINT_HOME=str(quint_home))
        invoke(
            "doctor",
            code=0,
            env=env,
            label="doctor-old-quint-no-veil",
            contains=(
                "[missing] Quint 0.35.0 or later (found 0.34.2)",
                f"[missing] Veil and Lean: not built under {quint_home / 'veil'}",
            ),
        )
        (bin_dir / "quint").write_text("#!/usr/bin/env bash\necho 0.35.0\n")
        (quint_home / "veil" / "workspace-0").mkdir(parents=True)
        (quint_home / "veil" / "workspace-0" / ".quint-built").write_text("digest")
        output = invoke("doctor", code=0, env=env, label="doctor-ok", contains=("[ok]      Veil and Lean",))
        require("[missing] Quint" not in output, f"doctor-ok: quint 0.35.0 reported missing: {output}")
    print(f"PASS qstack_cli: {checks} CLI checks")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"ERROR self-test: {exc}", file=sys.stderr)
        raise SystemExit(1)
