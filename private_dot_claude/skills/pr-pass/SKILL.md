---
name: pr-pass
description: Work a set of PRs, stacked or not, to green in up to four passes that merge base, action reviews, fix CI, and push, using Sonnet workers. Invoke explicitly.
argument-hint: <me|peeps|"query"> <yes|no drafts> [dir globs], e.g. 'peeps no irm-1-* irm-2-*'
disable-model-invocation: true
---

# PR pass

Target: `$ARGUMENTS`, three positional parts and nothing else.

1. Authors: `me` is every open PR the user authored, `peeps` adds those by
    `app/coverbase-hq-bot`, `app/dependabot`, and `app/github-actions`, and anything else in
    quotes is a `gh pr list --search` query (`"label:deps"`).
    `status.py --authors <value>` resolves it per repo and pulls in each match's whole
    stack.
    A query that matches nothing in a repo fails, so fix the query or narrow the globs
1. Drafts: `yes` keeps drafts, `no` drops units with no ready PR (`status.py --draft`)
1. Directory globs to use, where none means every candidate directory

From inside a checkout with no directory named, the pool is that checkout alone.
From a parent of several checkouts, group the child checkouts by `origin`, and each repo
with matching open PRs becomes its own pool, narrowed by the globs.
Repos run in the same passes, each directory staying inside its own repo.

Bot PRs are worked like any other, Dependabot's included.
Before the first push to a bot PR, remove the label that tells the bot it still
maintains the branch (HQ's is in `hq-review-merge`), so its next round doesn't race the
push.

The main thread coordinates and never edits code.
Sonnet workers do the per-PR work, one PR per checkout at a time.
Reviews follow `change-review-apply`, merge-forward rules follow `pr-stacking`, and HQ
interaction and merging follow `hq-review-merge`.

## Authority granted by invocation

Invocation covers, on the branches in scope:

- committing and pushing, including sync merge commits, which overrides the push limits
    in the global rules and `change-review-apply`
- removing a bot's maintenance label, adding `hq-bot-fix`, and posting the review that
    names the fix for HQ (a plain comment on the user's own PR, where GitHub refuses one)
- retitling a PR, rewriting its AI Summary through the profile's PR-writeup path, writing
    the challenge comment, and the blockers block (Unattended runs)
- flipping a PR to ready once its challenge is validated and CI is green
- opening a follow-up PR for salvaged commits (worker step 6), unless the user excludes
    it at approval

It does not cover force-pushing, rebasing a branch an open PR depends on, or touching
any branch outside the approved set.

## Merge policy

The coordinator merges per `hq-review-merge`, with each repo's default profile unless
the user named one.
Before every merge, queued or `--admin`, run `ai-cr-review.py status --pr <n>`.
A pending review means the PR is not ready: action it, or bypass a finding only under
the light profile's rules and name it in the report.
When a PR is blocked on Kyle (a peer gate, a security or scope call), open it in Chrome
and ask in the same pause rather than listing it as waiting.
In Coverbase repos HQ owns a PR's fixes by default: add `hq-bot-fix`, first posting a
review that names the fix when HQ's own review did not, and fix locally only in the
cases `hq-review-merge` lists.

## Pass 0: settle scope (once)

1. Check each directory: same `origin` as its pool, `git status --porcelain` empty, and
    no `MERGE_HEAD`, `rebase-merge`, or `CHERRY_PICK_HEAD`.
    A dirty or mid-operation directory is probably the user or another agent: report it
    and drop it, never clean, stash, or reset it.
    If `.jj/` exists, stop and ask, because the worker playbook assumes plain git.
    Refresh each clean directory one at a time, so hooks never run in parallel:
    `git checkout <trunk> && git fetch --prune origin && git pull --prune`.
    Then prune its stale local branches (upstream `[gone]`, or every PR for the head
    `MERGED` or `CLOSED`) with `references/worker.md` step 6.
    Record each directory's branch in `pr-pass.json`, and list commits from the last 20
    minutes on any local branch
    (`git log --all --since=20.minutes.ago --format='%h %cr %an %s'`), since a recent
    commit means someone may still be working there
1. Run `${CLAUDE_SKILL_DIR}/scripts/status.py --authors <a> --draft <d>` from one checkout
    per repo.
    It prints each unit (a stack bottom-up, or a single PR) and what every PR still needs:
    conflicts, commits behind base, failed or pending checks, warning annotations, and
    reviews with open threads.
    Never re-derive any of this with ad-hoc `gh` calls
1. Build the repo profile and assign each unit to a directory and lane, following
    `references/profile-and-lanes.md`
1. Challenge every PR (below) and add each verdict to the table.
    Dispatch a PR's worker as soon as its own challenge is validated rather than waiting
    for every verdict
1. Show one table (unit, directory, needs, verdict) and the repo profile, and get a single
    approval with AskUserQuestion that also asks whether the run is unattended.
    Lead that question with a warning for every directory with commits in the last 20
    minutes, naming them, so the user can drop it

Write the profile, assignments, Docker lanes, and pass counter to
`$(git rev-parse --git-common-dir)/pr-pass.json` in the first checkout of each repo, and
re-read it at the start of every pass rather than relying on memory.
Beside it, write `pr-pass-rules.md`: the authority list, the `HK=0` and heavy-job rules,
the Docker lanes, the unattended rule when it applies, known CI noise, and the repo
profile.
Every worker prompt points at that file rather than restating it.
A directory added mid-run is laned the same way.

## Challenge every PR

Argue against each PR with `change-review`'s "Challenge the premise" questions, and
check
whether it fights the repo's conventions and whether its scope matches its title.
In irm, judge a user-visible PR's scope on its cloud preview (`pr-previews`).
Bot PRs get the same bar: a Dependabot bump that breaks an API, or an HQ fix for the
wrong cause, is a finding.
Judge review findings by `change-review-apply/references/challenging-bot-findings.md`.

An objection to the premise or design is a question for the user (a blocker when
unattended), and no worker polishes that PR until it is answered.
A sound PR with a wrong or stale title or summary gets both rewritten through the
PR-writeup path, as does any PR whose scope changes or context grows during the run.
A valid premise with a change that misses the cause (a no-op fix for a real flake) gets
the cause investigated in the run: fix it on that PR, or open a new PR and close the old
one with a comment linking it.

`${CLAUDE_SKILL_DIR}/scripts/challenge.py <pr> <validated|objection> "<note>"` keeps
each
verdict in one PR comment, edited in place, which HQ's description rewrites can't erase.
Record `objection` with its evidence, and `validated` once the PR is sound and green
with
nothing left to action, with a note of at most two sentences (what was checked, what was
deliberately left).
Read that comment first every pass.
Rerun a validated PR's challenge only when commits after its timestamp change scope or
implementation: scan the messages, then the diff, and revalidate only on a real change.

## Machine load

Before dispatching each pass, check `uptime` against `sysctl -n hw.ncpu` and free memory
(`vm_stat` or `memory_pressure -Q`).
Load past about 1.5x the core count, or swapping, means the machine is saturated: run
only one Docker lane this pass, still dispatch every Docker-free directory, and resume
two Docker lanes once load settles.
Look for the cause in `lockq.sh` (a holder past 20 minutes of wall-clock time, whatever
its CPU) and `docker stats --no-stream`.
Never start a stack to keep it warm under load, and treat an idle stack as one to stop.

## Each pass

1. Re-run `status.py --json` for the approved PRs.
    A PR behind trunk with nothing else open counts as done, and a test annotation on a
    file outside the PR's diff is not the PR's.
    An author-scoped run re-lists each pass and adds PRs opened mid-run, and a
    query-scoped run keeps its pass 0 list.
    A PR with open review threads gets a worker this pass whatever its `review_decision`,
    and is never reported as waiting on review while `needs` holds anything but the
    approval.
    Use `draft`, `review_decision`, and `merge_state` to merge or flip ready without
    extra `gh` calls.
    Stop when `done` is true or four passes have completed
1. Before dispatching to a directory, compare its branch with the one `pr-pass.json` says
    the last worker left.
    A change with no worker there means someone else took the checkout: drop it for the
    rest of the run, requeue its PRs, report it, and never switch it back
1. Dispatch per directory, bottom of each stack first, one worker per directory at a time.
    Launch every directory's first worker in one message, and start a directory's next PR
    as soon as its worker returns.
    A stacked PR is ready only once the PR below it has pushed
1. Worker prompt: `Agent` with `model: "sonnet"`, pointing at
    `${CLAUDE_SKILL_DIR}/references/worker.md`, plus only that PR's status entry, its
    directory, `pr-pass-rules.md`, the pass number, and what the PR below just pushed.
    Skip a `done` PR whose base did not move.
    Never drop the `HK=0` and heavy-job rules from the rules file, because they stop
    parallel typecheckers from exhausting the laptop's memory.
    Every agent the coordinator starts, in a pass or outside one, pushes, reports, and
    stops, and never takes a PR through review to a merge
1. When a PR in the run merges or closes, its next worker (same directory, briefed with
    the previous worker's report so it knows why each commit exists) runs only
    `references/worker.md` step 6, which cleans up its local branch
1. While workers run, `${CLAUDE_SKILL_DIR}/scripts/lockq.sh` shows the heavy-job lock.
    Inspect a holder past about 20 minutes (container CPU and memory, database activity),
    kill a thrashing run, and send its worker narrower targets
1. Keep `~/.config/my_config/ai-pr-wait.py owner/repo#N ...` running in the background on
    every PR in the pass, restarting it on each exit (first review, push, CI result,
    comment, or merge), and open the review and CI yourself on each event
1. Collect reports.
    Questions come to you, never to the user directly: batch them into one
    AskUserQuestion per pause, keep working whatever they don't block, and never hold one
    longer than two passes.
    Act on answers by posting approved replies with `ai-cr-review.py apply`, or by starting
    a fresh Sonnet agent with a short handoff, never `SendMessage` into a large worker.
    A wrong conflict resolution costs far more than a question, so ask liberally
1. Errands with no checkout work (an approved reply, flipping ready, a merge) go to a
    Haiku agent or the coordinator, not a lane worker
1. Append the pass's outcome per PR to `pr-pass.json`: merged, fixed, pushed, left open,
    branch deleted, follow-up opened

## Unattended runs

When the user answers in pass 0 that the run is unattended, never pause on
AskUserQuestion afterward, and read `references/unattended.md` for where blocking
questions go instead.

## Between passes

Report the pass in a few lines (what moved, what is red, what waits on the user), then
say
this is a safe point for the user to type `/compact`, since the state file makes it
lossless.
Wait at least 10 minutes before the next pass: start `sleep 600` with
`run_in_background` and end the turn.
Never watch CI, arm a Monitor on checks, or poll `gh pr checks`, because the next
`status.py` run finds what CI and the bots turned up.

## Cleanup

Once the loop ends, refresh each directory still in the pool one at a time, as in pass
0,
and prune its stale branches with `references/worker.md` step 6.
Skip a directory that was dropped, is dirty, or has commits from the last 20 minutes,
and say which.

## Final report

The pass 0 table beside the final one, then what is still open and why, what waits on a
decision, each escalation and where it landed, every local branch deleted, and every
follow-up PR opened (or salvaged commit list reported).
Lead with the lines that change the user's next action.
Delete `pr-pass.json` once every PR is done, and keep it when something is open, saying
which.

## Improve HQ while running (Coverbase repos)

Use idle time between passes to audit HQ and land fixes.
Read `references/hq-audit.md` before starting the first audit.
