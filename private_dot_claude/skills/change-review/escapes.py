#!/usr/bin/env python3
"""List later fix or revert commits that touch the same source files as a PR the user reviewed.

Run from a checkout: escapes.py [--days 45] [PR ...]. With no PR, every PR in second-look's
posted/ directory for this repo. A hit is a lead to read, never proof the review missed it.
"""

import argparse
import re
import subprocess
from collections import defaultdict
from pathlib import Path

NOISE = re.compile(r'locale|/messages/|\.schemas\.ts|\.lock$|snapshot|\.md$|openapi|/tests?/|test_|\.test\.|stories|CURRENT_HEAD|migrations/versions')
FIX = re.compile(r'^(fix|revert)', re.IGNORECASE)


def _git(*args: str) -> str:
    return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout


def _posted_prs() -> list[int]:
    remote = _git('remote', 'get-url', 'origin').strip()
    repo = re.sub(r'(\.git)?$', '', remote.split('github.com')[-1].lstrip(':/'))
    root = Path.home() / 'Library/Application Support/second-look/github.com' / repo / '.second-look/posted'
    return sorted({int(m.group(1)) for p in root.glob('pr-*.toml') if (m := re.match(r'pr-(\d+)-', p.name))})


def _commits(since: str) -> list[tuple[str, str, str, set[str]]]:
    out = _git('log', 'origin/main', f"--since={since}", '--name-only', '--format=@@%H|%cs|%s')
    commits = []
    for block in out.split('@@')[1:]:
        head, *files = block.splitlines()
        sha, day, subject = head.split('|', 2)
        commits.append((sha, day, subject, {f for f in files if f and not NOISE.search(f)}))
    return commits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('prs', nargs='*', type=int)
    parser.add_argument('--days', type=int, default=45)
    args = parser.parse_args()
    commits = _commits('1 year ago')
    by_pr = {int(m.group(1)): c for c in commits if (m := re.search(r'\(#(\d+)\)$', c[2]))}
    hits: dict[int, list[str]] = defaultdict(list)
    for pr in args.prs or _posted_prs():
        base = by_pr.get(pr)
        if not base or len(base[3]) == 0:
            continue
        for sha, day, subject, files in commits:
            gap = (_days(day) - _days(base[1]))
            if sha == base[0] or not FIX.match(subject) or not 0 <= gap <= args.days:
                continue
            shared = base[3] & files
            if len(shared) >= 2:
                hits[pr].append(f"  {sha[:9]} {day} {subject[:90]} [{len(shared)} shared: {sorted(shared)[0]}]")
    for pr, lines in sorted(hits.items()):
        print(f"#{pr} {by_pr[pr][2][:80]}")
        print('\n'.join(lines[:6]))


def _days(day: str) -> int:
    y, m, d = map(int, day.split('-'))
    return y * 372 + m * 31 + d


if __name__ == '__main__':
    main()
