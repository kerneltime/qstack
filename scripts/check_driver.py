#!/usr/bin/env python3
"""Fail a quint-connect driver that can pass without comparing state or handling every action."""

import re
import sys
from pathlib import Path

from quint_gate import Parser

# Comments, strings and char literals are blanked first; newlines are kept for line numbers.
NOISE = re.compile(
    r"//[^\n]*|/\*.*?\*/|r(#*)\".*?\"\1|b?\"(?:\\.|[^\"\\])*\"|b?'(?:\\.|[^\\'\n])'",
    re.DOTALL,
)
UNIT_STATE = re.compile(r"\btype\s+State\s*=\s*\(\s*\)\s*;")
SWITCH = re.compile(r"\bswitch!\s*\(\s*[A-Za-z_][A-Za-z_0-9]*\s*\{")
STRUCT = re.compile(r"((?:#\s*\[[^\]]*\]\s*)+)(?:pub(?:\s*\([^)]*\))?\s+)?struct\s+([A-Za-z_][A-Za-z_0-9]*)[^;{(]*\{")


def blank(text):
    return NOISE.sub(lambda m: "\n" * m.group().count("\n"), text)


def catch_all_arms(code):
    """Yield the offset of each `_` case at the top level of a switch! body."""
    for match in SWITCH.finditer(code):
        depth, i = 1, match.end()
        while depth and i < len(code):
            char = code[i]
            if char in "{([":
                depth += 1
            elif char in "})]":
                depth -= 1
            # Inside the case list a bare `_` can only start the catch-all case.
            elif (
                char == "_"
                and depth == 1
                and not re.match(r"\w", code[i - 1])
                and not re.match(r"\w", code[i + 1 : i + 2])
            ):
                yield i
            i += 1


def problems(code):
    def line(offset):
        return code.count("\n", 0, offset) + 1

    for match in UNIT_STATE.finditer(code):
        yield line(match.start()), "type State = () compares no state"
    for offset in catch_all_arms(code):
        yield line(offset), "a _ case in switch! accepts unmapped actions"
    for match in STRUCT.finditer(code):
        attributes, name = match.groups()
        if "Deserialize" in attributes and "deny_unknown_fields" not in attributes:
            yield line(match.start(2)), f"struct {name} derives Deserialize without #[serde(deny_unknown_fields)]"


def main():
    parser = Parser(
        description=__doc__,
        epilog=(
            "Scans Rust files for `type State = ()`, a `_` case in a switch! body, and a struct with named "
            "fields that derives Deserialize without #[serde(deny_unknown_fields)], so a state struct must "
            "cover every spec variable it is given. Lexical scan, not a Rust parser: a catch-all in a "
            "hand-written match and enum variants are not checked. Exit 0: no problem; 1: a problem; "
            "2: usage or unreadable file."
        ),
    )
    parser.add_argument("files", nargs="+", type=Path, metavar="FILE.rs")
    args = parser.parse_args()
    found = 0
    for path in args.files:
        try:
            code = blank(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
        for no, message in sorted(problems(code)):
            found += 1
            print(f"FAIL  {path}:{no}: {message}", file=sys.stderr)
    if found:
        print(f"DRIVER RULES FAIL: {found} problem(s)")
        return 1
    print(f"driver rules OK ({len(args.files)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
