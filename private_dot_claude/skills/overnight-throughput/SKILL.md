---
name: overnight-throughput
description: Keep an unattended multi-hour orchestration session (lanes, PR landing, subagent dispatch) productive. Use at the start of such a session and whenever a turn would end with work pending.
---

# Overnight throughput

Wall-clock time goes to waiting on CI, merge queues, reviews, and agents, so never wait
on one thing while other work is available.
The same rule holds in daytime sessions: a free lane gets work, and nothing waits on a
review or CI while a lane is idle.

## The laptop is the limit

Before each new dispatch, check load and memory (`uptime`, `vm_stat`) and cap concurrent
local gates (e2e browsers, Docker test shards) at what the machine carries.
When it is strained, finish a running gate before starting another, and give idle lanes
read-only or review-wait work.
Never kill a user's processes to make room.
When load stays above the core count, triage it with `references/load-triage.md`
before blaming the agents.

Never run the full local gate (`mise run ci`, a full irm suite, or `make` targets that
wrap them).
Each fans out to about one xdist worker and one test Postgres per core, and three at
once reached a load of 102.
`hk` catches most issues at commit time and GitHub CI runs the whole suite, so:

- run only targeted tests for what the change touches (`pytest path::test -n 0`, one
    file, or one `-k` expression), plus a quick type check of the touched package
- commit normally so `hk` runs (skipping it with `HK=0` belongs to pr-pass workers only,
    per `pr-pass/references/worker.md`), and never `--no-verify`
- push, check CI later with `gh pr checks N` in a `Monitor` until-loop, and read a
    failure with `gh-lazydispatch export diagnose <run-id>`, then fix forward with a
    targeted rerun
- put this in every agent's brief, because a brief that says "run `mise run ci`" is
    wrong

Every agent shares one GitHub token (CLAUDE.md's budget rules apply).
Poll at 60 to 120 s, prefer one `gh pr list --json ... --jq` over per-PR calls, and tell
each agent to wait for the reset instead of retrying a 403.

Pace dispatch by merge throughput: CI and the merge queue cap landings, and agents told
to "get it merged" re-queue the same change in a loop.
Queue a PR once, then do other work.

## Keep a goals file and revisit it

Keep one markdown file of the goals in the orchestrating directory's `ai-output/`
(`<YYYY-MM-DD>-overnight-goals.md`): goal, status, next action, and owner, then Waiting
on Kyle, Done, and a dated Log.
Read it every few turns and before reporting, and update status and Done as agents
report.
A goal with no movement across two revisits gets a new owner, a smaller next step, or a
question to the user.
A progress report that cannot point at the file's status changes means the board was not
worked.
Commit `ai-output/` after each check-in (`git -C ai-output add -A && git commit`), so a
crash or a parallel session never strands a night of notes.

## Unattended means no questions

Once Kyle is away, never call `AskUserQuestion`, because it blocks every dispatch and
check-in until he answers.
Append the question to Waiting on Kyle, take the safest path that needs no new access,
and keep dispatching.

## Freeze merges on a red deploy

After two consecutive failed deploys of a repo, stop merging there and make the
pipeline the top work item (`hq-review-merge` owns the rule).

## Every turn ends with a full board

Before ending a turn, each free lane gets an agent and each standing ask gets an owner
or
a dated reason it waits.
A turn that ends with a free lane and unstarted work is a miss.

1. `ListAgents` and `git status` per allowed lane.
    Free means a clean tree and no live agent
1. Pending queue: open PRs, unstarted standing asks (health checks, irm PRs to open for
    the user, captures, triage replays), and planned follow-up PRs
1. Dispatch one agent per free lane for the highest-value independent item
1. Only then report, in a few lines

## Parallelize by dependency

- Anything with no input from the audit, review, or earlier PR starts now in its own
    lane, so a pure module (parser, compiler, data layer) does not wait for the UI audit
- A stacked PR can be built while its parent is in review, merging forward when the
    parent lands
- Read-only audits (Chrome, logs, prod health) run beside builds, never before them

## Never wait by stopping

- Waiting on CI or a queue is a background poll (a `Monitor` until-loop, or the agent's
    own watch), never the end of the turn
- An agent "waiting on its own background work" has sent an interim result, so dispatch
    the next item rather than idling
- Check merge state with one `gh pr list --json ... --jq` call across all PRs

## Landing recipes

- Merging, admin bypass, stacked PRs, and the Alembic-heads check in Coverbase repos:
    `hq-review-merge`
- A red check whose log shows a 5xx from a vendor service: `gh run rerun RUN --failed`,
    once
- A stale-branch test failure: merge main forward (no rebase) and rerun the narrow test

## Keep a lane working while a review runs

HQ's first review of a PR takes up to about 30 minutes, and later rounds on a small push
about 7, so never hold a lane idle through either.

- After the push and the AI Summary, the agent commits nothing further on that branch,
    leaves the tree clean, and switches (`git switch`, clean tree only) to the next PR in
    the plan, a stacked child, or a retroactive review sweep
- One agent owns a lane at a time, so branch swaps are serial and safe.
    Never start a second agent in the same checkout or swap with a dirty tree
- A lane changes hands only by explicit handoff: the owner commits, pushes, reports, and
    stops (check `ListAgents`, since a "completed" agent with background work still owns
    the lane), then a fresh agent starts with a short handoff (branch, PR, what is left,
    what was decided).
    Never `SendMessage` a large finished worker into a new task
- Check back about 30 minutes after a first push and about 7 after a fix push, with a
    `Monitor` until-loop on the review landing (`gh api repos/O/R/pulls/N/reviews`)
- When the review lands, switch back, run `change-review-apply` (an approval can still
    carry findings), push the fix, and resolve and merge on the green second round rather
    than starting a third
- The agent's final message names the branch, the lane, and the expected return time

## Brief agents to finish

- Every brief carries two hard lines: workers never merge (merging is the coordinator's,
    per `hq-review-merge`), and nobody dispatches, reruns, or cancels a prod deploy by
    hand (fix the cause and let the next push deploy)
- One agent per lane works a queue of PRs: branch, green CI, AI Summary, then swap
    branches while the review runs
- Give the agent the audit findings and file paths inline so it starts without
    rediscovery
- State the defect, the invariant, and the evidence, and leave the shape of the fix to
    the agent
- Never `git stash`: commit work in progress to the branch
- Sonnet at medium effort by default, Opus only for audits or design that need depth
- Ask each agent to end by reporting only what changes the next action

## Review unfamiliar PRs adversarially

An approval, a green CI, or a plausible AI Summary settles nothing.
For a PR you did not write or follow, push back on three layers before landing it:

1. Premise: is the problem real, and does the cited log line, ticket, or alarm prove it?
1. Design: is there a simpler shape, an existing reference implementation, or a smaller
    scope?
    Name the alternative and its tradeoff
1. Implementation: read the diff for the cases the tests skip (pagination, 5xx, empty,
    permissions, concurrency, stale heads) and for tests that assert nothing

A change that deletes duplicates or dead paths is worth more than one that adds a layer.

## Offload to HQ, then critique what comes back (Coverbase repos)

Idle lanes are not the only capacity: HQ codegen and triage take well-specified,
low-risk work.
Read `references/hq-offload.md` before the first offload of a session and after each HQ
review, which holds what to offload, how to critique it, and the review-quality log.

## Reporting

Report outcomes in a few lines: merged, in flight, blocked and why, next.
Don't recount the plan or restate unchanged state.
If the user asks about progress and the answer is thin, the board was not full: fix that
first, then answer.
