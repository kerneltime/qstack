"""Run a command and record whether its exit code and output are what a case expects."""

import subprocess
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


class Cases:
    def __init__(self, name):
        self.name = name
        self.count = 0
        self.failed = []

    def expect(self, code, label, *cmd, cwd, contains=(), absent=()):
        """Run CMD in CWD; it must exit CODE and its output must contain each of CONTAINS and none of ABSENT."""
        self.count += 1
        result = subprocess.run(
            [str(arg) for arg in cmd], cwd=cwd, check=False, capture_output=True, text=True, timeout=300
        )
        output = result.stdout + result.stderr
        problems = [f"exit {result.returncode}, expected {code}"] if result.returncode != code else []
        problems += [f"missing {fragment!r}" for fragment in contains if fragment not in output]
        problems += [f"unexpected {fragment!r}" for fragment in absent if fragment in output]
        if problems:
            self.failed.append(label)
            print(f"FAIL {label}: {'; '.join(problems)}\n{output}")
        return output

    def report(self):
        if self.failed:
            print(f"FAIL {self.name}: {len(self.failed)}/{self.count} cases")
            return 1
        print(f"PASS {self.name}: {self.count} cases")
        return 0
