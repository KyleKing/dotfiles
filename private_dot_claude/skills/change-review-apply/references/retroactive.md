# Retroactive review sweep

A review that arrives at merge time or after it blocks nothing, so nobody reads it.
The sweep finds those, decides which findings are still real against current `main`, and
lands them as one PR that links back to every thread it answers.
An open PR stays with SKILL.md's steps, where fixes land on the branch the reviewer
reviewed.
Bring a PR here only once it is merged.

## Step 1: sweep the window

From inside a checkout of the repo (the script reads `gh`'s repo context and `git`):

```sh
~/.config/my_config/ai-cr-review.py sweep --since 7d      # --author, --repo, --limit
```

It reads the PRs the author merged since that date and applies `status`'s rule to each:
a review with no rocket that still carries an unresolved thread or a
`CHANGES_REQUESTED` verdict.
A PR with nothing pending is left out, and `scanned` says how many were read, so an
empty
result is an answer.
It costs one GraphQL read per PR and stops with the reset time when fewer than 500
points remain.
Run it once per window and keep the JSON, widening `--since` in one call rather than
looping per PR or author.

Fetch every `review_id` `sweep` listed, once each, and work from the saved file:

```sh
~/.config/my_config/ai-cr-review.py fetch --pr 14793 --review-id 5107979864 > cr-14793.json
```

`fetch` and `apply` read every comment on every thread (about 100 points a page), so
check `gh api rate_limit --jq .resources.graphql` before a large batch and never refetch
what the file holds.
`fetch` with no `--review-id` returns every pending bot review on the PR, which covers
`sweep`'s list only when none of its entries is a human review.

A review the user wrote on their own PR is self-notes: report those rows and leave them.

## Settling open checkboxes

`status` and `sweep` list `open_checkboxes`: every unchecked `- [ ]` in a PR's
description, its `AI Summary:` comment, and each review's body (HQ's non-blocking
"Ticket
progress" checklist, for one).
Each is a judgment the user still owes, so a PR with only open boxes is in scope, before
a merge or after one.
`description` and `summary` boxes settle with `tick`, one TOML file per PR:

```toml
[[boxes]]
text = "Sign off on the `ALLOWED_DOMAINS` widening (security decision per AGENTS.md)"
how = "asked"                                                                          # auto | asked | open
note = "Kyle confirmed the widening on 2026-09-27; the domain is still in network.ts."
```

```sh
~/.config/my_config/ai-cr-review.py tick --pr 688 --file pr-688-boxes.toml
```

- `auto` is a box whose claim you proved from current `main` or the live system, with the
    note naming the evidence
- `asked` is a box the user settled through the question tool.
    Research it first (what the change widened or decided, what the live system says
    now, what is still unproven), then ask one question per sign-off with that evidence
    and your recommendation in each option, batching boxes into as few rounds as that
    allows, and quote the answer in the note
- `open` is a box still waiting on a judgment nobody has made, left unchecked with the
    note saying why

Security sign-offs are never `auto`: they go to the user or stay `open`.
`tick` checks the boxes in place and appends one `[AI Bot]: ` comment on that PR
grouping
every box by how it settled.
A `review` box gets the same research and question but never `tick`, because a bot
regenerates its review body and there is nothing to check off.
Record how it settled in the report.
Carry every `open` box and every unsettled `review` box into the new PR's summary as its
own `- [ ]` linking back to the source.

## Step 2: verify against current `main`

SKILL.md's Step 2 verdicts apply, and `stale` carries most of the weight: a later PR may
already have fixed the finding, moved the symbol, or deleted the file.
Read the file on `main` and cite the commit that beat you to it.
The reviewer's line numbers point into a diff that is now history, so find the symbol by
name (a thread with `is_outdated: true` is twice removed).

`outside_diff`, `unmatched_findings`, and `other_open_threads` are in scope here,
because
the sweep already writes a separate PR, so a real one becomes another commit in it.
Escalate to a ticket only what wants its own review: a redesign, a migration, or a
change
with a wider blast radius than the batch.

## Step 3: one branch off `main`, one commit per source PR

Branch under the requesting human's handle off current `main`, never off a merged head.
Keep one commit per source PR even when its findings touch unrelated files, since that
is
the unit a reviewer checks against a review they can open.
The commit body carries one line per review the commit answers:

```
fix(dashboard): Hold the pending lock until the contract update lands

Answers https://github.com/org/repo/pull/14793#pullrequestreview-5107979864
Answers https://github.com/org/repo/pull/14793#pullrequestreview-5108041223
```

Fix the class (SKILL.md Step 4) and stay inside what the source PR touched.
Run the repo's gates once over the combined diff.

## Step 4: open the PR before answering anything

The replies carry its URL, so open it first with the repo's PR tooling (`ai-gh-pr` or
the repo's own PR-writeup skill).
Its summary covers what the sweep scanned, one row per source PR, and which findings
were
declined.

## Step 5: answer each thread where it was left

One actions file per pending review, each applied against its source PR:

```sh
~/.config/my_config/ai-cr-review.py apply --pr 14793 --file pr-14793-5107979864-actions.toml
```

Replies, resolves, and the rocket all work on a merged PR, so the thread records where
the fix went.
Every reply links forward, because the fix lives in another PR's diff:

```toml
[[actions]]
thread_id = "PRRT_kwDOKbit4c6fHy7N"
verdict = "fixed"
reply = "[AI Bot]: Fixed in https://github.com/org/repo/pull/14930 (commit abc1234), where the upload task awaits the contract update so the lock outlives it."
```

A `stale` reply names the PR or commit that already fixed it, since the reader's next
question is why a real finding closed with no change.
Bot reviews post without asking.
For human reviews, put every drafted reply in front of the user once for the whole batch
before setting `replies_approved = true`.

## Report

Lead with the window, how many PRs were scanned, and how many carried unactioned reviews
or open checkboxes.
Then one row per source PR (findings, verdicts, where each fix landed, and how its boxes
settled), the new PR's URL, what went to a ticket, and the gate results.
