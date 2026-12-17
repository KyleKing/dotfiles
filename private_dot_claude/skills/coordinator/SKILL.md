---
name: coordinator
description: Run a multi-hour coordinating session (attended or unattended) that keeps the tk board, sweeps the watch list hourly, dispatches lane workers, merges their PRs, improves HQ, and keeps ai-output small. Use at the start of any session that coordinates subagents across checkouts, and every time a turn is about to end while work is still pending.
---

# Coordinator

Wall-clock time goes to waiting on CI, merge queues, reviews, and agents.
Never wait on one thing while other work is available.
`[[name]]` below is a memory in
`~/.claude/projects/-Users-kyleking-Developer-coverbasedev/memory/name.md`.
Read it when the step it sits on comes up.

## Every turn ends with a full board

1. Read the board: `tk status`, `tk list --ready`, `tk questions`, run from
    `~/Developer/coverbasedev` (project prefix `cove`)
1. `ListAgents` and `git status` per lane.
    Free means a clean tree and no live agent
    [[check-lane-owner-before-dispatch]], [[no-nueve-lane]], [[no-new-lane-clones]]
1. Give each free lane the highest-value ready item, and each open question an owner or
    a dated reason it waits ([[unattended-backlog-sources]], [[match-agents-to-open-prs]])
1. Report in a few lines: merged, in flight, blocked and why, next

Waiting is a background process that re-invokes you, never the end of the turn:
`sleep 600` between merge passes, or `~/.config/my_config/ai-pr-wait.py owner/repo#N`.
Don't poll `gh pr checks` or arm a Monitor on CI.

## The board is tk

Kyle's gold standard is his weekly Linear project update on Product Reliability 2026
(`get_status_updates` type=project user=me).
Mirror each of its goals 1:1 as a tk milestone labeled `reliability-update`
(`tk create -t milestone -l reliability-update`), and put everything else under one
milestone titled "Outside the update", which loses priority.
When a new update posts, reconcile the milestones against it before dispatching.
Map every PR and worker to a milestone with `tk link` and `-parent`.

Every question-tool answer becomes a `tk comment` or a new item before the next dispatch
[[question-answers-are-asks]].
Use the question tool only when attended ([[ask-via-question-tool]]).
Unattended, queue it with `tk ask`, take the safest path that needs no new access, and
keep dispatching [[no-question-tool-unattended]].

## Check alerts every 10 minutes, sweep the rest hourly

Alerts run on their own clock. Schedule a recurring check at an off-minute every 10
minutes (`4,14,24,...`), because a session-only cron fires late, up to half its period,
and only when the session is idle.
Do the check yourself with cheap calls:

1. Read the three alert channels in detailed format.
    Every top-level message without a
    reply from Kyle's account gets a threaded reply at its exact `Message TS`.
    That covers
    ALARMs, ECS stops, and HQ Bot notices ("HQ has stopped on hq#N", "waiting for a
    person").
    For an HQ notice, act first (fix label, review, answer), then reply with
    what you did.
    Acting without replying still counts as missed.
    Send one triage agent
    for any alarm that needs real investigation
1. Read HQ Bot DMs and `list_questions`, and answer what the evidence settles
1. Run `land.sh` on Kyle's approved PRs, and send `change-review-apply` to any PR with
    open threads
1. Check irm prod and hq deploy health

No alert may sit unanswered for longer than 15 minutes.

Each hour, spawn one fresh Sonnet agent with the brief in
[references/watch-list.md](references/watch-list.md), then read its report into tk.
Never reuse the previous sweep agent [[compact-subagents]].
Never tell a sweep agent to skip a class of alert message.

## Dispatch and merge

- Brief from state read just now: the defect, the invariant, and the evidence, never the
    fix's shape [[worker-prompts-state-the-problem]].
    Prove the premise yourself with a query you have seen return a positive.
    An unproven premise goes to Kyle as a question
- Two hard lines in every brief: workers never merge, and never dispatch, rerun, or
    cancel a prod deploy by hand.
    Workers push, report, and stop [[workers-stop-after-push]], with `HK=0` on every
    commit and push [[resource-pressure]]
- Sonnet by default, Opus only for audits or design that need depth.
    One or two medium-to-large PRs per lane [[fewer-larger-prs]]
- A lane changes hands only by handoff to a fresh agent with a short brief
- Work with no input from another item starts now in its own lane.
    A stacked PR is built while its parent is in review
- The coordinator merges per `hq-review-merge`; PR landing mechanics are `pr-pass`.
    After two consecutive failed deploys of a repo, stop merging there and make the
    pipeline the top item

## Improve HQ, by class

Every HQ miss, wrong finding, or blocker becomes an hq fix or an HQ finding that fixes
the whole class.
Group blockers that share a root: "needs a grant" blockers and HQ builds that fail prod
DB logins are one class (HQ's access), so one fix closes both.
Detail, offload critique, and review-quality notes:
[references/improving-hq.md](references/improving-hq.md).

## Housekeeping

- Run the `triage-ai-output` skill in `~/Developer/coverbasedev/ai-output` at least daily,
    and whenever its root outgrows one `ls` screen.
    It prunes, deletes, and turns docs into Linear tickets through `spec-to-linear`
- Session notes go to one file per day, `ai-output/<YYYY-MM-DD>-attended-run.md`, never a
    new file per topic
- Check machine load before each dispatch and watch the shared GitHub budget:
    [references/load.md](references/load.md)

## Reporting

Lead with what changes Kyle's next action.
Don't recount the plan or restate unchanged state.
A thin answer to "how's it going" means the board was not full, so fix that first.
