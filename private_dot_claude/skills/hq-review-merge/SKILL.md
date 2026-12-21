---
name: hq-review-merge
description: Take a PR through HQ review (Coverbase's review and codegen bot, the coverbase-hq-bot app, formerly Watch Doggo) to a merge under a named policy profile, "involved" (never merge, ask Kyle) or "light" (merge on green after one HQ round). Use when asked to get a PR reviewed by HQ, to hand fixes to HQ, or to merge a PR in irm, hq, account-manager, or heyavocado; change-review-apply defers here for HQ interaction and merge policy, and a set or stack of PRs worked to green in repeated passes follows `references/pass.md`.
argument-hint: <pr> [involved|light], e.g. '2821 light'
---

# HQ review and merge

Target: `$ARGUMENTS`, a PR (number or URL) and an optional profile.
With no profile, irm is `involved` and hq, account-manager, and heyavocado are `light`.
A profile Kyle names wins over the repo default.
Merge on green applies to hq, account-manager, and heyavocado.
An irm PR merges on Kyle's OK, and his approval review counts as that OK: queue it the
moment it is green with no open threads.

## Get an HQ round

Every PR gets at least one HQ review of its current diff before it can merge.
A push to a ready (non-draft) PR starts one: mark a draft ready, push, then wait.
Never add or re-apply the `hq-bot-review` label to get a round, because the label forces
a deep review, which costs far more than the push-triggered round (Kyle, 2026-12-14).
A PR with no HQ review 30 minutes after its last push is an HQ bug: record it under
`hq_findings` and report it instead of relabeling.
When HQ is down and no review will come (no round 30 minutes after the push, its service
or
alarms show it broken), say so in the report and apply the profile without the round.

A push that only merges the base gets an HQ comment that its earlier review still
stands, and no new round.
That earlier review counts when `compare/<base>...<reviewed sha>` and
`compare/<base>...<head>` show identical files and patches.
Do not re-merge the base only because it moved: re-merge on a conflict, or when either
side adds a migration (two Alembic files off one parent do not conflict in git but
break Deploy).
On a `hq-bot-merge` PR, HQ does the re-merge (below).
In hq, a merge-only push keeps its approval (`dismiss_stale_reviews_on_push` and
`require_extra_approval_for_unattributed_changes` are both off).

Record what HQ raised wrongly or missed as `hq_findings`
(`change-review-apply/references/challenging-bot-findings.md` has the bar).

## Before any merge or enqueue

Every profile, admin merges included:

1. CI is green and HQ reviewed the current diff
1. `ai-cr-review.py status --pr <n>` shows no open thread, because an approval can still
    carry one.
    Action each with `change-review-apply`.
    Only after three HQ rounds do open findings become fix-forward items
1. No question to Kyle about the PR is open (`tk next`, a pending ask, an answer such as
    "fix the host" that the PR does not yet reflect): hq#5658 merged before his answer
1. The PR's test plan has no unrun gate (a stage check after deploy, a preview check, or
    the previous batch's post-deploy check in a sequence of dependency batches): run it or
    ask, since irm#22190 merged before its stage check
1. Never `gh pr merge --auto`, because it fires on approval before HQ's threads land
    (hq#5775 and #5776)

## Fix in the cloud or locally

HQ fixes by default: add the `hq-bot-fix` label.
When HQ's review did not say what to change, post a review that does first (request
changes, or a comment on Kyle's own PR, where GitHub refuses one).
Fix locally only when the fix spans a stack, needs a reproduction or local Docker, or
turns on product intent, or when a local session already holds the branch.

A PR has one owner at a time.
Never push while an HQ fix round is in flight, because HQ's push is then rejected
(hq#2754): wait for its round reply before taking the PR back.
Before the first local push to a PR HQ opened, remove `hq-bot-maintained` so HQ's next
round does not race that push.

## Hand conflicts and the merge to HQ

The `hq-bot-merge` label hands HQ the rest of the merge.
HQ merges the base when the PR
conflicts, waits for green, and enqueues the PR.
Apply the label once a `light` PR is
approved with no open threads, and stop syncing it yourself.
Don't apply it to irm
without Kyle's OK.

- HQ settles a conflict with the repo's `mise run conflict:resolve` task when the
    default branch's root `mise.toml` declares one (hq#5078).
    In hq it re-locks
    `uv.lock` and `web/pnpm-lock.yaml`, and regenerates generated files.
    irm has no task yet (one would run
    `alembic_rebase.py --base-ref MERGE_HEAD`).
    When the command clears every conflicted path, the round is
    mechanical: no model session runs and earlier approvals stand.
    Any marker left over
    falls back to a session
- To give HQ a conflict it can settle, add a case to the repo's `conflict:resolve`
    task.
    Don't resolve that conflict class by hand in each PR
- Leave a PR that waits behind others DIRTY until the one ahead merges, then resolve it.
    Resolving one at the back of the line costs
    a CI run that the next merge wastes.
    HQ's merge planner (hq#5081) resolves and
    enqueues only the next group of PRs whose files don't overlap.
    Until it ships, order
    by hand the same way: stack bottoms first, PRs with no shared files together, and
    PRs sharing a hot file (nav, `kit.css`, lockfiles, migrations) one group apart
- Before landing a fleet of PRs that will conflict, remove the shared file.
    For example,
    hq#5077 stopped committing the OpenAPI client and split routers per area
- After any enqueue, confirm the PR joined with GraphQL
    `pullRequest { isInMergeQueue }`.
    `merge-async` can say "enqueued" without the PR
    joining, a DIRTY PR never joins, and `gh pr view` has no such field.
    An enqueue sent while required checks are still running returns `pending` and never
    joins (hq#5617, #5618, #5620 on Dec 18), so enqueue again once they are green

## Profiles

### involved

Never merge.
Once the PR is green, reviewed, and its threads are answered, open it in Chrome
(`open -a "Google Chrome" <url>`) and ask Kyle with AskUserQuestion; he merges or
queues it.
Batch these asks with any other open questions.
Unattended (`references/unattended.md`), never call it.

### light

Merge without asking once the checklist above passes, with
`gh pr merge --squash --match-head-commit <full sha>`.
Workers never merge; the coordinating session does.

- When HQ's review blocks, read its findings: admin-merge (`--admin`) when they are
    wrong, minor, or better fixed forward, and report which findings were bypassed and
    why.
    Ask first only for a real security or data-loss finding, or a scope call
    that is Kyle's
- After round 3 with approval still missing, admin-merge and report why (threads still
    follow the checklist)
- HQ never approves a PR it opened (author `app/coverbase-hq-bot`), so Kyle's review
    stands
    in: question the premise and the implementation, run the change yourself, post findings
    with `change-review` (or fix locally with `change-review-apply` and push), iterate until
    HQ and you have nothing open, then `gh pr review N --approve` as Kyle and queue it.
    No other approver is needed
- After round 3, open blocking findings become fix-forward items on a follow-up PR
- Never propose a merge gate, a required override reason, or a ruleset change in
    response to a block.
    The person who merges owns the outcome, so improve HQ instead

## Repo exceptions

- irm and hq have a merge queue on main, and `--admin` skips it, so the PR is never
    tested on the latest main.
    Before an admin merge of a PR with a migration, compare
    its `down_revision` with origin/main's `alembic heads`.
    If main ends up with two
    heads, look for another session's head-merge PR before opening one
- An unstacked PR that needs a bypass takes `gh pr merge N --admin --squash`.
- A PR that ever had a child PR counts as stacked, and `gh pr merge` refuses it.
    Use
    `gh api -X PUT repos/coverbasedev/<repo>/pulls/<n>/merge-async -H "X-GitHub-Api-Version: 2026-03-10" -f merge_action=merge_queue -f sha=<full sha>`
    (no `merge_method`, which returns 422 with the queue), then poll
    `.../merge-async/<uuid>` for `merged`.
    The admin bypass is the same endpoint with
    `-f merge_action=direct_merge -F bypass_rules=true`.
    If it answers "Pull request head branch was modified" on an unchanged head, queue
    with `gh pr merge <n> --merge --match-head-commit <full sha>` (queued hq, Dec 20).
    If it sits enqueued after one retry (the merge box says "Rebase stack"), merge in
    Chrome with "Merge without waiting for requirements (bypass rules)", after checking
    the commit message carries no attribution
- hq deploys itself: after a merge, check that the deploy and its alarms stay green.
    After two consecutive failed deploys, merge nothing more to hq until a deploy is
    green; the next work item is the pipeline, and merges resume one at a time.
    When a breakage gets no auto-fix PR, the work item is the auto-fix loop (trigger,
    dispatch, auto-merge, deploy), not the symptom

## Pass runs

To work a set or stack of PRs to green in repeated passes (merge ready ones, merge the
latest base, action reviews, fix CI, cascade up the stack), follow
[references/pass.md](references/pass.md).
Workers follow [references/worker.md](references/worker.md), and `scripts/` holds
`status.py`, `sync.sh`, and the other pass tools.

## Report

The PR link, the profile applied, the HQ rounds seen, the merge (or the question asked),
each bypassed finding with its reason, fix-forward items, and `hq_findings`.
