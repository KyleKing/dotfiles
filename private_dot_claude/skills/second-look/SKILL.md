---
name: second-look
description: Stage pull request review comments through the second-look CLI, where they are anchored to the diff and held for the user to proofread before anything is posted. Use when drafting review comments, replying to a review thread, preparing a review for the user to post, or working through the queue of pull requests waiting on their review.
---

# second-look

Never run `second-look <pr>` or `second-look` with no argument.
Both open the review screen, which belongs to the person at the keyboard.
Use only commands that read stdin and write stdout.

Run `second-look --help` before the first batch of a session.
It is the contract: every field, which of them post, what stays local, and what is
refused.
Do not work from a remembered shape of the schema.

## The shape of the work

```sh
second-look get <pr>                       # check out the head, cache the diff
second-look show <pr>                      # what is already staged
second-look show <pr> --diff               # the diff, with every comment marked on it
second-look todo <pr>                      # what the author handed back for work
second-look context <pr> <id>              # one comment with its hunk, note, and thread
second-look comment add <pr> < batch.json  # stage a batch
second-look show <pr> --payload            # exactly what would leave the laptop
```

Then the user reads the prepared review and posts it.
Do not post on their behalf unless they said so in this session.

`get` refuses to move a dirty working tree, so commit or stash when it says so.
Already being on the pull request head never blocks.

## Working a queue

`second-look inbox --json` is every pull request waiting on the user, in the order to
work it.
Take that order as given.
Each row carries `reviewed`, `cost`, `rated`, `added`, and `removed`, which is what this
laptop knows without asking GitHub, so a row with no `rated` is unrated, not cheap.

Run from any directory.
Name the pull request as `owner/repo#42` and every row is reachable from one directory,
including repositories with no clone.

Stage the whole batch before reviewing any of it, then read the order back:

```sh
second-look get <owner/repo#n>             # once per row, no checkout needed
second-look reviews --json                 # every staged review, stacks bottom first
```

Read the bottom of a stack before what sits on top of it, since the upper diff excludes
the lower one.
Stage a finding against the pull request that introduces the code, and note the
dependency in the upper review rather than staging the same comment twice.

## When to take a checkout

Most of a review needs none: the diff, the open threads, and the comment id a reply
carries all come off the API, and `get` outside a clone moves no working copy.

Take one only to check a finding that cites code the diff does not carry, or to run the
tests or the app for a claim about behavior.
A clone can be on one branch, so those reviews go one at a time in whichever clone is
free, and the rest are read from the API.
Say in the review's `note` which of the two a review got.

## Finding nothing

Write the review's `note` either way: what you read, what you ran, what it printed, and
that nothing came of it.

## Anchors

Staging quotes the diff line each comment points at, and a comment on a line the diff
does not carry is refused with nothing written.
Posting compares those quotes against the live diff again and refuses if any moved.
Check anything a finding cites outside the diff against the checked-out code.

## Every comment gets a note

`note` is local and never posted.
Put the evidence there: the command that proved the finding and what it printed, the
file
that contradicts the claim, the reason for the doubt.
`body` carries only what the author reads.
The user appends their own transcripts to the note with `!` in the review screen, so say
what you ran rather than writing a finished argument.

The review's own `note` is the run log: what was run and what it returned, suites that
could not run and why, whether a bot already reviewed the pull request.

## Everything you stage is a draft

Write `"status": "draft"` on every comment.
A comment staged as `ready` is written as a draft and the run says how many it held.
Nothing posts until the author marks it ready in the review screen, and `post` refuses
while any draft remains.

`skip` with a `skip_reason` is left as written, which records a finding you considered
and declined.

`severity` is blocker, major, minor, nit, or question, and orders what the user reads
first.

## Work handed back to you

A comment whose status is `todo` is one the author has handed back for work.
`second-look todo <pr>` prints each with the hunk, the note, and the exchange so far.

Answer with a turn.
Stage the comment again carrying
`"turn": [{"author": "<you>", "body": "<what you did and what changed>"}]`.
Turns append to what is on disk, so send only what is new.
The comment is held as a draft, which puts it back in front of the author.

## Record your session, once

In a run started from the review screen, first record your own session:

```sh
second-look session <pr> "$CLAUDE_CODE_SESSION_ID" claude-code
```

Pass whatever resumable id your tool has, with the tool's name after it (a Claude Code
session id, a wavez thread id).
`second-look session <pr>` with no id prints what is recorded, which tells a follow-up
from a first pass.

## The reading plan

Read a large change in chapters.
Each verb takes one JSON object on stdin, anchored to the diff like a comment, and none
of it posts.
`second-look plan` prints the shapes.

```sh
second-look plan claim <pr> <<< '{"claim": "what the change does, in a sentence"}'
second-look plan stop <pr> < stops.json      # where the tour pauses: what, and then what
second-look plan chapter <pr> < chapters.json  # rename, explain, or move hunks between chapters
second-look plan mode <pr> <<< '{"chapter": "internal/tui", "mode": "skim"}'
second-look plan ask <pr> < asks.json        # answer a question the user asked about a range
```

Name the stops a reader needs to understand the change, in reading order, and say what
each one does and what follows from it.
Leave the chapters alone unless the commits and directories put something where it does
not belong.

## Suggestions

A body fenced with \`\`\`suggestion posts as a GitHub suggestion the author can commit
in
one click.
Write the replacement exactly, leading whitespace included: it replaces the lines the
comment covers.
A suggestion must hang from the RIGHT side and cover only lines the resulting file has.
A range crossing a removed line is refused at staging.

## Replies

`second-look get <pr>` caches the unresolved review threads, and
`second-look show <pr> --threads` prints them with the comment id each one answers.
Set `in_reply_to` to that id.

Before replying to a bot thread, check whether a later commit already resolved it, and
close a stale thread with a one-line pointer to the fixing commit.

## Saying one thing now

`second-look post <pr> --only <id>` posts a single staged comment outside any review and
takes it out of the file.
Use it only for a finding that cannot wait (a build broken for everyone, a secret in a
diff).
The anchor guard runs first and the rest of the review stays staged.
Ask before using it, the same as posting.

## Editing on a later pass

Reuse a comment's `id` to replace it (a new id appends a duplicate).
Once the user has hand-edited a comment it is settled: fix an anchor or a fact, never
rewrite their sentence.
