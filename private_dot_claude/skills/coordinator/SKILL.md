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
When to ask and how: "Attended or unattended" below ([[ask-via-question-tool]],
[[no-question-tool-unattended]]).

## Attended or unattended

Kyle is attended when he has written in the session within the last two hours or says
so.
Attended, ask with the question tool: batch open decisions (two to four per call), walk
manual steps one screen at a time, and put each answer on tk at once.
Unattended, never call it: queue with `tk ask` and log in
`ai-output/TRIAGE-QUESTIONS.md`.
Rewrite the cron prompts when the mode flips, because a prompt that says "Kyle is AFK"
keeps the session silent while he is present.

## Signals: every 10 minutes, hourly, and every 6 hours

Schedule each at an off-minute, because a session-only cron fires late, up to half its
period, and only when the session is idle.
Channel ids and per-signal detail: [references/watch-list.md](references/watch-list.md).

Every 10 minutes, with cheap calls done yourself:

1. Alarm channels for prod, stage, and HQ, high and low urgency.
    Every top-level message without a reply from Kyle's account gets a threaded reply at
    its exact `Message TS`, HQ Bot notices included ("HQ has stopped on hq#N", "waiting
    for a person").
    For an HQ notice, act first (fix label, review, answer), then reply with what you did.
    Send one triage agent for any alarm that needs real investigation
1. Slack messages tagging @oncall since the last check: investigate, dispatch a fix into a
    free lane, and reply in-thread
1. HQ stops: Bot DMs, `list_questions`, and `list_runs` waiting on input.
    Answer what the evidence settles and bring the rest to Kyle
1. Linear inbox (`get_notifications` unreadOnly): act on each HQ notice (review its PR,
    answer its question, critique its finding), mark it read, and bring Kyle the ones
    only he can settle.
    A ticket HQ filed (post-deploy QA, alarm triage, CVE) gets an independent
    investigation in a free lane: prove or refute it from logs, traces, and code, then
    implement the fix, close it as a duplicate or false positive with the evidence, or
    push back on the ticket.
    Each verdict also feeds HQ: a false positive, an imprecise or unreadable ticket, or a
    wrong owner becomes an hq fix for the whole class
    ([references/improving-hq.md](references/improving-hq.md))
1. Stage post-deploy warnings as well as failures: `smoke_findings` for new AI-judge
    warnings and server error shapes on the newest stage deploy.
    A warning that repeats across deploys is a defect to fix before it reaches prod
1. `land.sh` on approved PRs, `change-review-apply` on PRs with open threads, and irm prod
    plus hq deploy health

No alert may sit unanswered for longer than 15 minutes.

Each hour, spawn one fresh Sonnet agent with the brief in the watch list, then read its
report into tk.
Never reuse the previous sweep agent [[compact-subagents]], and never tell it to skip a
class of alert message.

Every 6 hours, spawn one fresh Sonnet agent to audit HQ's reviews from the window: real
versus wrong findings, misses that a person, CI, or a later commit caught, cost and
latency, and presentation.
It appends to the day's review-quality note and opens one hq fix PR per repeated
pattern.

## Plan the week across every lane

Each week takes its goals from Pulse (the weekly Linear project update).
Spend about 70% of lane time on those goals and about 30% on maintenance (CVEs, alarm
causes, HQ fixes, flaky tests, tool gaps), and check the split on tk at each hourly
sweep.
Every lane in `~/Developer/coverbasedev` that is not reserved holds a live worker or a
reviewed PR waiting to merge.
An idle lane with ready tk items is a coordinator bug.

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
- irm PRs queue in parallel: the merge queue tests each against main, so queue every
    approved, green PR with no open threads at once (Kyle, 2026-12-17).
    Find them with one `gh search prs --owner coverbasedev --state open --review approved`
    each pass, never from the PRs this session happens to track: irm#21880 sat approved
    for five hours because it was off the tracked list
- The coordinator merges per `hq-review-merge`, and its `references/pass.md` covers
    working a set of PRs to green in passes.
    After two consecutive failed deploys of a repo, stop merging there and make the
    pipeline the top item

## Improve HQ, by class

Every HQ miss, wrong finding, or blocker becomes an hq fix or an HQ finding that fixes
the whole class.
Group blockers that share a root: "needs a grant" blockers and HQ builds that fail prod
DB logins are one class (HQ's access), so one fix closes both.
Detail, offload critique, and review-quality notes:
[references/improving-hq.md](references/improving-hq.md).

## Use and fix Kyle's tools

Reach for `tk`, `gh-lazydispatch`, `tail-cw`, `second-look`, and the other tools in
`~/Developer/kyleking/` before raw `gh` or `aws`.
When one is wrong or missing a case, fix it in its own checkout, run its check ladder,
and
say when an installed binary was replaced with a local build.

## Housekeeping

- Run the `triage-ai-output` skill in `~/Developer/coverbasedev/ai-output` at least daily,
    and whenever its root outgrows one `ls` screen.
    It prunes, deletes, and turns docs into Linear tickets through `spec-to-linear`
- Session notes go to one file per day, `ai-output/<YYYY-MM-DD>-attended-run.md`, never a
    new file per topic
- Check machine load before each dispatch and watch the shared GitHub budget:
    [references/load.md](references/load.md)

## Phased plans

Working a plan document phase by phase, with checkpoint commits and mid-run questions:
[references/phased-plans.md](references/phased-plans.md).

## Reporting

Lead with what changes Kyle's next action.
Don't recount the plan or restate unchanged state.
A thin answer to "how's it going" means the board was not full, so fix that first.
