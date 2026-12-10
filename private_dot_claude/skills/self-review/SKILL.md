---
name: self-review
description: Annotate the user's own pull request with a self-review (a short review body plus inline comments) that tells a reviewer where to look and why each non-obvious change is there, staged through the second-look CLI. Use when asked to self-review a PR, leave self-notes or inline comments on their own changes, annotate a diff for reviewers, or make a PR easier to review.
argument-hint: "[PR number or URL; defaults to the current branch's PR]"
---

# Self-review

Inline notes from the author that give a reviewer what the diff cannot show.
They are commentary that makes a big change easier to step through, in the GitHub UI or
in `second-look`.
Reviewing and challenging the change belongs to `change-review`.
The `second-look` skill owns the mechanics, `change-review` the comment voice, and
`ai-gh-pr` (or the repo's own PR skill) the description.

## Gather

- `second-look get <pr>`, then read every source hunk in `second-look show <pr> --diff`
- The description, linked tickets and threads, commit messages, and existing review
    threads (`second-look show <pr> --threads`)
- Evidence already produced: failing output, measurements, screenshots, from this
    session, the commits, or the PR

If reading turns up a bug, a stale claim in the description, or a comment that breaks
the repo's rules, tell the user and fix it first.
A note never excuses a defect.

## Pick what to annotate

Comment where a reviewer would otherwise stop and ask:

- Why this change exists, when the cause is elsewhere (a bug, an earlier PR, a thread)
- Why this approach beat the obvious one
- Behavior that changes outside the hunk: callers, data, permissions, queries, rollout
- A call the author is unsure of and wants decided
- Code moved or generated, where only a few lines differ and need reading
- A fix for an earlier finding, linked to that finding

Skip anything the code, the description, or a neighboring comment already says, and
skip tests, renames, and mechanical edits unless one hides a real change.
A fact a future reader of the file needs is a code comment, not a review comment.

One idea gets one comment, on the hunk that best shows it.
Where the same fix repeats, explain it there and name the other symbols it covers,
without a "same as above" comment on each.
Most PRs need 3 to 8 comments, and zero is a valid answer for a small one.

## Write each comment

Start with what to check or what the reviewer might doubt, then why, in one to three
sentences.
Write in the user's voice, first person, with no banner and no praise.

- Link the earlier PR, thread, or ticket and state its conclusion in one clause
- Put output in `<details><summary>failed before the fix</summary>`, trimmed to the
    assertion or error line
- Quote only output that was captured. Say "not run" or "not covered here" where that is
    true, and never rebuild a log from memory
- Show UI changes with `![before: …](attach:path)` beside the hunk that causes them
- Mark an open question with `**Question:**` and propose an answer

## Write the review body

The body is the map, at most six lines:

- The order to read in, as two or three links to files at the head SHA, riskiest first
- What is safe to skim, and why
- Decisions the reviewer has to make, pointing at the `**Question:**` comments

Leave out whatever the `AI Summary:` description already says.

## Stage

Stage one batch with `"event": "COMMENT"` through `second-look comment add <pr>`.
Each comment's `note` records the source of its claim, and `severity` is `question` for
an open question and `nit` otherwise.
Check `second-look show <pr> --payload`, then hand the user the command
`second-look <pr>` to proofread and post.
Post yourself only when they said to in this session.

On a later pass, reply in the existing thread when a push changes an answer, and
annotate only new hunks.
