#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# ///
"""Per-person GitHub activity for a goals week, compressed to the fields the retro needs.

Uses one GraphQL search per person and query (the GraphQL budget sits idle; REST does not).
"""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
from datetime import UTC, datetime

PR_FIELDS = """
... on PullRequest {
  number title url isDraft state createdAt mergedAt additions deletions
  repository { name }
  author { login }
  reviews(first: 20) { nodes { author { login } createdAt state } }
}
"""

QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 100, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes { %s }
  }
}
""" % PR_FIELDS


def search(q: str) -> list[dict]:
    nodes: list[dict] = []
    cursor: str | None = None
    while True:
        args = ['gh', 'api', 'graphql', '-f', f'query={QUERY}', '-f', f'q={q}']
        if cursor:
            args += ['-f', f'cursor={cursor}']
        out = subprocess.run(args, capture_output=True, text=True, check=True)
        data = json.loads(out.stdout)['data']['search']
        nodes += [n for n in data['nodes'] if n]
        if not data['pageInfo']['hasNextPage']:
            return nodes
        cursor = data['pageInfo']['endCursor']


def ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def slim(pr: dict) -> dict:
    return {
        'repo': pr['repository']['name'],
        'number': pr['number'],
        'title': pr['title'][:120],
        'url': pr['url'],
        'state': 'draft' if pr['isDraft'] else pr['state'].lower(),
        'merged_at': pr['mergedAt'],
        'size': pr['additions'] + pr['deletions'],
    }


def person_activity(org: str, login: str, since: str, now: datetime) -> dict:
    merged = search(f'org:{org} is:pr author:{login} merged:>={since}')
    still_open = search(f'org:{org} is:pr is:open author:{login}')
    reviewed = search(f'org:{org} is:pr reviewed-by:{login} -author:{login} updated:>={since}')
    owed = search(f'org:{org} is:pr is:open review-requested:{login} -is:draft')

    hours_to_review: list[float] = []
    reviews_in_window = 0
    for pr in reviewed:
        mine = sorted(
            ts(r['createdAt']) for r in pr['reviews']['nodes']
            if r['author'] and r['author']['login'] == login and r['createdAt'] >= since
        )
        if not mine:
            continue
        reviews_in_window += 1
        hours_to_review.append((mine[0] - max(ts(pr['createdAt']), ts(since + 'T00:00:00Z'))).total_seconds() / 3600)

    return {
        'login': login,
        'merged': [slim(p) for p in merged],
        'open': [
            {**slim(p), 'age_days': (now - ts(p['createdAt'])).days}
            for p in still_open
        ],
        'reviews_given': reviews_in_window,
        'median_hours_to_first_review': round(statistics.median(hours_to_review), 1) if hours_to_review else None,
        'reviews_owed': [
            {**slim(p), 'author': (p['author'] or {}).get('login'), 'age_days': (now - ts(p['createdAt'])).days}
            for p in owed
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--org', default='coverbasedev')
    parser.add_argument('--since', required=True, help='YYYY-MM-DD, the Monday goals were set')
    parser.add_argument('--out', required=True, help='path for github.json')
    parser.add_argument('logins', nargs='+')
    args = parser.parse_args()

    now = datetime.now(UTC)
    result = {'since': args.since, 'generated_at': now.isoformat(), 'people': {}}
    for login in args.logins:
        try:
            result['people'][login] = person_activity(args.org, login, args.since, now)
        except subprocess.CalledProcessError as err:
            print(f'gh failed for {login}: {err.stderr.strip()}', file=sys.stderr)
            return 1
    with open(args.out, 'w') as fh:
        json.dump(result, fh, indent=1)
    for login, p in result['people'].items():
        print(f"{login:20} merged={len(p['merged']):3} open={len(p['open']):3} "
              f"reviews={p['reviews_given']:3} med_h={p['median_hours_to_first_review']} owed={len(p['reviews_owed'])}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
