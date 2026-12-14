---
name: overnight-throughput
description: Keep an unattended orchestration session (overnight lanes, PR landing, subagent dispatch) productive. Use at the start of any multi-hour session that coordinates subagents across checkouts, and every time a turn is about to end while work is still pending.
---

# Overnight throughput

Wall-clock time goes to waiting on CI, merge queues, reviews, and agents.
Never wait on one thing while other work is available, day or night.
PR landing mechanics are `pr-pass`; merge policy is `hq-review-merge`.

## Every turn ends with a full board

Before ending a turn:

1. `ListAgents` and `git status` per allowed lane; free means a clean tree and no live
    agent (a "completed" agent with background work still owns its lane)
1. List the queue: open PRs, standing asks, planned follow-ups
1. Give each free lane the highest-value independent item, and each standing ask an
    owner or a dated reason it waits
1. Only then report, in a few lines

Waiting is a background process that re-invokes you, never the end of the turn:
`sleep 600` between merge passes, or `~/.config/my_config/ai-pr-wait.py owner/repo#N`
(exits on the first review, push, CI result, comment, or merge).
Don't poll `gh pr checks` or arm a Monitor on CI.

## Keep a goals file

One file of high-level goals: goal, status, next action, owner, then Waiting on Kyle,
Done, and a dated log (a board artifact works too).
Read it every few turns and before reporting.
A goal with no movement across two revisits gets a new owner, a smaller next step, or a
question.
Every question-tool answer goes on it as a tracked ask at once.
Commit `ai-output/` after each check-in so notes are never stranded.

## Unattended means no questions

Once Kyle is away, never call AskUserQuestion: one stalled a night for four hours.
Log the question under Waiting on Kyle, take the safest path that needs no new access,
and keep dispatching.

## Machine load

Check `uptime` against `sysctl -n hw.ncpu` and `memory_pressure -Q` before each
dispatch, and cap concurrent local gates at what the laptop carries.

- Never run a full local gate (`mise run ci`, a full irm suite); three at once reached a
    load of 102.
    Targeted tests only, and tell every agent so
- Triage high load: `ps -Ao pid,ppid,pcpu,pmem,etime,comm -r | head -25` (and `-m`).
    Test fan-out under a lane is expected; system daemons are not ours; an orphan
    (PPID 1, long `etime`, high CPU) is the suspect
- Kill an orphan only when it is provably this session's (`lsof -p` shows our task dir or
    lane) and its parent task ended: SIGTERM, then SIGKILL only if needed.
    Never touch another session's processes or the user's tools; list them for Kyle
- Postgres "No space left on device" with free disk is full SysV shared memory: remove
    zero-attach segments whose creator PID is dead (`ipcs -m -o -p`, `ipcrm -m`)
- Every background loop gets an exit condition or deadline; at session end clear the
    orphans you made

Watch the shared GitHub budget (5,000 REST calls an hour across every agent).
Prefer one `gh pr list --json` over per-PR calls, check `gh api rate_limit` before a
burst, and wait for the reset instead of retrying a 403.

Pace dispatch by merge throughput: queue a PR once, then do other work.
After two consecutive failed deploys of a repo, stop merging there and make the pipeline
the top item (`hq-review-merge`).

## Parallelize by dependency

- Work with no input from an audit, review, or earlier PR starts now in its own lane
- A stacked PR is built while its parent is in review and merged forward when it lands
- Read-only audits (Chrome, logs, prod health) run beside builds, never before them
- A lane keeps working while its PR is reviewed: the owner pushes, leaves the tree
    clean, and switches to its next branch.
    A lane changes hands only by explicit handoff to a fresh agent with a short brief,
    never by `SendMessage` into a large finished worker

## Brief agents for a finish

- Two hard lines in every brief: workers never merge, and never dispatch, rerun, or
    cancel a prod deploy by hand
- Push, report, and stop; the coordinator watches CI and review and merges
- Give findings and file paths inline, and brief from current state read just now
- State the defect, the invariant, and the evidence, never the fix's shape
- Prove the premise yourself first with a query you have seen return a positive; an
    unproven premise is a question for Kyle, not a brief
- Sonnet by default; Opus only for audits or design that need depth
- Ask for a report of only what changes the next action
- "Waiting on its own background work" is a stall: tell the agent to push and report

## Posting from a session

- Short bot replies open with `_Bot investigation, validate before acting._`; the full
    banner is for long posts
- Every link points at the exact message, comment, or line holding the context.
    A Slack reply's link is `/p<reply_ts>?thread_ts=<parent_ts>&cid=<channel>` built from
    ids you read in that channel; a recurrence links the day's first analysis
- Slack posts cannot be edited through the MCP, so get links right before sending

## Offload to HQ, then critique what comes back (Coverbase repos)

- Codegen: delegate a Linear issue naming the repo, defect, and invariant, or "Send a
    spec".
    Good fits: review follow-ups, doc drift, test gaps, a fix with a clear alarm
    behind it.
    Security, IAM, and design calls stay local or go to Kyle
- Triage: send a firing alarm to HQ triage first and compare its answer with the logs
- Before filing a gap, read the owning package's `AGENTS.md` and the ticket for a rule
    that makes it intentional.
    Slice a mined report's examples by the merge date of the
    rule it blames; a third of one report's items already existed
- Critique each offload when it lands: cause proven with evidence, simplest fix, review
    answered, time and cost, what it skipped.
    Record it with links in `ai-output/<date>-wd-offload-actions.md`, action items as
    `- [ ]` lines

## Design principles

DRY (grep before adding a constant, rule, or prompt), KISS (one decision, one path;
count
states and writers), YAGNI (no flag or fallback without the condition that retires it).
Net deleted lines are worth more than a new layer.
In a review, name a violation with the simpler alternative and its tradeoff.

## Review unfamiliar PRs adversarially, HQ's reviews too

An approval, green CI, or plausible summary settles nothing.
Push back on premise (does the evidence prove the problem), design (simpler shape,
existing reference, smaller scope), and implementation (pagination, 5xx, empty,
permissions, concurrency, stale heads, tests that assert nothing).
Hold HQ's reviews to the same bar, and benchmark them against what people later caught
on the same PRs; record misses, wrong findings, presentation problems, and a concrete
prompt or check change in `ai-output/<date>-wd-review-quality.md` with direct links.

## Reporting

Merged, in flight, blocked and why, next, in a few lines.
Don't recount the plan or restate unchanged state.
A thin answer to "how's it going" means the board was not full: fix that first.
