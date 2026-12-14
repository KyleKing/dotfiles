#!/usr/bin/env python3
"""Flag the hard-ban tells in a draft: one line per hit, exit 1 when any is found.

Usage: tells.py [FILE ...]   (reads stdin when no file is given)
"""

import re
import sys
from pathlib import Path

RULES: list[tuple[str, re.Pattern[str]]] = [
    ('dash', re.compile(r'\s[—–]\s|\w—\w')),
    ('corrective juxtaposition', re.compile(
        r"\b(?:not|isn't|wasn't|aren't|didn't)\s+(?:just|only|merely|about)\b"
        r"|\bit'?s not\b[^.]{1,60}\bit'?s\b",
        re.IGNORECASE,
    )),
    ('semicolon joining clauses', re.compile(r';\s+[a-z]')),
    ('bold lead-in bullet', re.compile(r'^\s*(?:[-*]|\d+\.)\s+\*\*[^*]+[:.]\*\*')),
    ('achievement word', re.compile(
        r'\b(?:comprehensive|robust|seamless(?:ly)?|leverag(?:e|es|ing)|ensur(?:e|es|ing)'
        r'|successfully|delve|streamline|utiliz(?:e|es|ing)|facilitat(?:e|es|ing)|unlock)\b',
        re.IGNORECASE,
    )),
    ('throat-clearing', re.compile(
        r"\b(?:it'?s worth noting|it should be noted|at its core|simply put"
        r"|here'?s the thing)\b",
        re.IGNORECASE,
    )),
    ('hedge stack', re.compile(
        r'\b(?:may|might|could) (?:potentially|possibly)\b', re.IGNORECASE,
    )),
    ('fancy is', re.compile(r'\b(?:serves|stands) as\b', re.IGNORECASE)),
    ('trailing -ing clause', re.compile(
        r',\s+(?:ensuring|allowing|enabling|making sure)\b',
    )),
]

BULLET = re.compile(r'^(\s*)(?:[-*]|\d+\.)\s+')
FENCE = re.compile(r'^\s*(```|~~~)')
INLINE_CODE = re.compile(r'`[^`]*`')


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _bullet_ends(lines: list[str]) -> set[int]:
    ends: set[int] = set()
    current: int | None = None
    indent = 0
    for index, line in enumerate(lines):
        if match := BULLET.match(line):
            if current is not None:
                ends.add(current)
            current, indent = index, len(match.group(1))
        elif current is not None and line.strip() and _indent(line) > indent:
            current = index
        elif current is not None:
            ends.add(current)
            current = None
    if current is not None:
        ends.add(current)
    return ends


def scan(name: str, text: str) -> int:
    hits = 0
    in_fence = False
    lines = text.splitlines()
    bullet_ends = _bullet_ends(lines)
    for number, line in enumerate(lines, start=1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        prose = INLINE_CODE.sub('``', line)
        labels = [label for label, pattern in RULES if pattern.search(prose)]
        if number - 1 in bullet_ends and re.search(r'[^.]\.$', prose):
            labels.append('trailing period on bullet')
        for label in labels:
            hits += 1
            print(f"{name}:{number}: {label}: {line.strip()}")
    return hits


def main() -> int:
    sources = [(path, Path(path).read_text(encoding='utf-8')) for path in sys.argv[1:]]
    if not sources:
        sources = [('<stdin>', sys.stdin.read())]
    return 1 if sum(scan(name, text) for name, text in sources) else 0


if __name__ == '__main__':
    sys.exit(main())
