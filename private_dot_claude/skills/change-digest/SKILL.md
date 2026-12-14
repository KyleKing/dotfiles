---
name: change-digest
description: Compile many PRs across repos into one review digest for Kyle, grouped by premise and goal, with the decisions he owes on top and guessed "worth a look" pointers into the code. Use when asked for a weekly review page, a "what did we ship" summary, a review dashboard, or to group related PRs across hq, irm, account-manager, trustmcp, and heyavocado. Pairs with ui-design for the page shape and slop-strata for process findings.
---

# change-digest: a week of PRs, read in ten minutes

The reader decides, then chooses what code to open.
The digest answers three questions in order, and each section answers one:

1. What do I have to decide? (Needs Kyle)
1. What changed, and why, grouped the way the work was planned?
    (Groups)
1. What does the process keep getting wrong?
    (Process and skills)

Everything finished recedes.
Nothing restates a diff: link to it.

## 1. Gather (read-only, mind the REST budget)

- PRs:
    `gh pr list -R coverbasedev/<repo> --author <login> --state merged --search "merged:>=<date>" --json number,title,mergedAt,mergeCommit,isDraft,additions,deletions,url`
    and the same with `--state open`, for `KyleKing` and `app/coverbase-hq-bot`.
    That is GraphQL, not REST
- Code anchors: local `git show -U0 <merge-sha>` in a checkout (`hq-0-cero`, `irm-0-null`,
    ...).
    A merge newer than the checkout gets a PR files link instead of a guessed line
- Evidence already on disk: post-deploy verdicts (`ai-output/post-deploy-verify/<date>/`),
    the week audit (`ai-output/week-audit/audit.json`), and today's
    `ai-output/*-next-steps.md` checklists
- Process: `slop-strata history --rev origin/main --since "7 days ago" --json` per repo
    (about a minute warm).
    Read `virality`, `oscillation.top`, and `lineage.deaths_30d`, not per-PR scores

## 2. Group by premise, not by repo or scope

A group is one planned piece of work: the problem that started it (premise) and the end
state it is driving to (goal).
Write both as one sentence each before assigning PRs, and put PRs from every repo that
serve that goal in the same group.
Scope prefixes (`fix(review)`) are a first pass only.
Keep the rules in a file next to the builder so next week reuses them
(`~/Developer/coverbasedev/ai-output/review-dashboard/groups.py`).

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
- Never present a pointer as a finding. Kyle reads the code, and the digest only points

## 4. Needs Kyle

One decision per row, phrased as a question with its options, and one link to the exact
place to act (the PR, the ticket, the doc checklist line).
If it is not a decision (waiting on CI, an agent investigating), it is not here.
Order by what blocks other work.

## 5. Process and skills (slop-strata and post-deploy learnings)

Group findings by the habit that produced them (a skill gap, a review blind spot, a
missing counter), not by PR.
Each row: the pattern, two or three pieces of evidence with links, and the skill or tool
that would change it.
These are for grouping and deciding, not diffing.

## 6. Page

Follow ui-design: Needs Kyle carries the color and the primary weight, groups share one
surface split by dividers, finished groups and merged-and-verified PRs are muted, no
boxed-card walls or left-border accents.
On the Coverbase review artifact (a Data-type dashboard) the rows live in its store
under `data/digest/` and the page reads them, so next week is a data refresh, not a
rewrite.

## Sources

- Risk-based review tiers by blast radius:
    [Cortex](https://www.cortex.io/post/risk-based-code-review),
    [dev.to](https://dev.to/pyor/risk-based-code-review-tier-rigor-by-blast-radius-352j)
- Grouping a change into cohorts rather than files:
    [CodeRabbit walkthroughs](https://docs.coderabbit.ai/pr-reviews/walkthroughs)
- Reading a stack bottom-up for the narrative:
    [Mergify](https://docs.mergify.com/stacks/reviewing)
- Splitting user-facing changes from the engineering log:
    [Basedash](https://www.basedash.com/automation-templates/weekly-changelog)
