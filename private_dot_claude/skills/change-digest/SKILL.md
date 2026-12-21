---
name: change-digest
description: Compile many PRs across repos into one review digest for the user, grouped by premise and goal, with the decisions they owe on top and guessed "worth a look" pointers into the code. Use when asked for a weekly review page, a "what did we ship" summary, a review dashboard, or to group related PRs across the work org's repos. Pairs with ui-design for the page shape and slop-strata for process findings.
---

# change-digest: a week of PRs, read in ten minutes

The digest answers three questions in order, one per section:

1. What do I have to decide? (Needs the user)
1. What changed, and why, grouped the way the work was planned?
    (Groups)
1. What does the process keep getting wrong?
    (Process and skills)

Everything finished recedes.
Nothing restates a diff: link to it.

## 1. Gather (read-only, mind the REST budget)

- PRs:
    `gh pr list -R <org>/<repo> --author <login> --state merged --search "merged:>=<date>" --json number,title,mergedAt,mergeCommit,isDraft,additions,deletions,url`
    and the same with `--state open`, for the user and the HQ bot (`app/<hq-bot>`).
    That is GraphQL, not REST
- Code anchors: local `git show -U0 <merge-sha>` in a checkout of the repo.
    A merge newer than the checkout gets a PR files link instead of a guessed line
- Evidence already on disk: post-deploy verdicts (`ai-output/post-deploy-verify/<date>/`),
    the week audit (`ai-output/week-audit/audit.json`), and today's
    `ai-output/*-next-steps.md` checklists
- Process: `slop-strata history --rev origin/main --since "7 days ago" --json` per repo.
    Read `virality`, `oscillation.top`, and `lineage.deaths_30d`, not per-PR scores

## 2. Group by premise, not by repo or scope

A group is one planned piece of work: the problem that started it (premise) and the end
state it is driving to (goal).
Write both as one sentence each before assigning PRs, and put PRs from every repo that
serve that goal in the same group.
Scope prefixes (`fix(review)`) are a first pass only.
Keep the grouping rules in a file next to the builder
(`<work-checkout>/ai-output/review-dashboard/groups.py`) so next week reuses them.

Each group carries: premise, goal, three to five major changes in plain words, state
(active, landed, blocked), its PRs with state and verdict, code links, and worth-a-look
pointers.

## 3. Code links and worth-a-look pointers

- Code links are blob URLs at the merge SHA with `#Lstart-Lend`, labeled `path:lines` and
    one clause on what the lines do.
    Prefer the line that decides behavior (a threshold, a policy statement, a guard) over
    the biggest new file
- Worth-a-look pointers are guesses and say so.
    Each names a target and a one-line reason from evidence: a post-deploy `partial`, a
    follow-up fix within days, a security or privilege change, a change to what HQ approves,
    or an approval given before the final diff.
    Three per group at most
- Never present a pointer as a finding

## 4. Needs the user

One decision per row, phrased as a question with its options, and one link to the exact
place to act (the PR, the ticket, the doc checklist line).
Leave out anything that is not a decision (waiting on CI, an agent investigating).
Order by what blocks other work.

## 5. Process and skills (slop-strata and post-deploy learnings)

Group findings by the habit that produced them (a skill gap, a review blind spot, a
missing counter), not by PR.
Each row: the pattern, two or three pieces of evidence with links, and the skill or tool
that would change it.

## 6. Page

Follow ui-design: the Needs section carries the color and the primary weight, groups
share one surface split by dividers, finished groups and merged-and-verified PRs are
muted, no boxed-card walls or left-border accents.
On the review artifact (a Data-type dashboard) the rows live in its store under
`data/digest/` and the page reads them, so next week is a data refresh.
