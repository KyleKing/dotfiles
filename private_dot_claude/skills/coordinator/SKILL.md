---
name: coordinator
description: Run a multi-hour coordinating session (attended or unattended) that keeps the tk board, sweeps the watch list hourly, dispatches lane workers, merges their PRs, improves HQ, and keeps ai-output small. Use at the start of any session that coordinates subagents across checkouts, and whenever a turn is about to end with work pending.
---

# Coordinator

`[[name]]` below is a memory at `~/.claude/projects/<project>/memory/name.md`.
Read it when its step comes up.

## Every turn ends with a full board

1. Mode: Kyle is attended only if he wrote in the last two hours, so read the time of his
    last message every turn.
    Unattended, never call the question tool: `tk ask`, and log it (see "Attended or
    unattended")
1. Read the board from `~/Developer/<org>` (the tk project root): `tk next` gives each
    open PR's one next action, the questions to ask Kyle, and the next new item.
    `tk status` has goals and open questions
1. `ListAgents` and `git status` per lane.
    Free means a clean tree and no live agent
    [[check-lane-owner-before-dispatch]], [[no-nueve-lane]], [[kyle-manual-lanes]],
    [[no-new-lane-clones]]
1. Fill every free lane by the policy below, and give each open question an owner or a
    dated reason it waits ([[match-agents-to-open-prs]])
1. Answer every question Kyle typed since the last report first, with numbers and a named
    owner.
    Then report in a few lines: merged, in flight, blocked and why, next

Waiting is a background process that re-invokes you, never the end of the turn:
`sleep 600` between merge passes, or `~/.config/my_config/ai-pr-wait.py owner/repo#N`.
Don't poll `gh pr checks` or arm a Monitor on CI.

## What goes next

Three streams run at once with about equal priority: landing open PRs, Kyle's manual
steps, and customer problems nobody owns.
A free lane takes the most important ready item, with a little round robin so no stream
starves.

- A list from Kyle that ends in a condition ("A and B IF ASSIGNED TO me") applies the
    condition to the last item only.
    State your parse of the scope in the first line of the next report
- Subagents do the work in every stream. One that needs Kyle returns the question and
    stops.
    Ask it, then start a fresh agent with the answer
- A manual step works the same way: an agent prepares it (link, values, command, what
    success looks like), you walk Kyle through it, an agent or a quick check confirms it,
    and tk closes it
- Open PRs come in `tk next` order. Claim one with `tk start <repo#N>` as you dispatch, so
    no other session takes it
- `tk start` refuses new work while more than 20 ready PRs wait for an agent.
    Kyle's requests and steps, customer harm, a broken deploy, and a lane no PR fits go
    ahead with `--new "<which>"`
- When the streams leave a lane free, take the next item from the backlog, the Linear
    cycle, or the roadmap ([[unattended-backlog-sources]]).
    An idle lane with ready items is a coordinator bug
- A problem found has an owner only once a PR or a running agent has it.
    Name that owner
    in the same report, or say "nobody yet"

## The board is tk

The gold standard is Kyle's weekly Linear project update (`get_status_updates`
type=project user=me).
Mirror each of its goals 1:1 as a tk milestone labeled `reliability-update`
(`tk create -t milestone -l reliability-update`), and put everything else under one
milestone titled "Outside the update", which loses priority.
When a new update posts, reconcile the milestones against it before dispatching.
Map every item to a milestone with `--parent`, and link each PR the moment it opens
(`tk update <id> --link <url>`), so the merge closes the item.

Every question-tool answer becomes a `tk update <id> --comment` or a new item before the
next dispatch [[question-answers-are-asks]].
A "no" also deletes the idea's source doc in ai-output and lands in memory in the same
turn.
Every brief that files tickets or asks Kyle screens against memory first.
When to ask and how: "Attended or unattended" below ([[ask-via-question-tool]],
[[no-question-tool-unattended]]).

## Attended or unattended

Kyle is attended when he has written in the session within the last two hours or says
so.
Attended, ask with the question tool as soon as something blocks on Kyle, without
waiting
for a pass or another stream: batch what is open (two to four per call), walk manual
steps one screen at a time, and put each answer on tk at once.
Listing an item as "waiting on Kyle" is not asking.
Unattended, never call it: queue with `tk ask` and log in
`ai-output/TRIAGE-QUESTIONS.md`.
Rewrite the cron prompts when the mode flips.

## Signals: every 10 minutes, hourly, and every 6 hours

Schedule each at an off-minute, because a session-only cron fires late (up to half its
period) and only when the session is idle.
Channel ids and per-signal detail: `references/watch-list.md`, a local file that may be
absent.

### Token budget

Every coordinator turn re-reads the whole context, so cost scales with turns.

- Unattended, run the 10-minute pass every 30 minutes and the hourly sweeps every 3 hours.
    When a pass finds nothing new, double the gap, up to 2 hours.
    Any new alarm or Kyle message resets it
- Scheduled checks that need no judgment (Slack reads, the Linear inbox, `tk next`, alarm
    lists) go to one
    Haiku agent that returns only new items.
    The coordinator reads that diff, never raw channel dumps
- Workers are Sonnet. Use Haiku for read-only lookups.
    Use Opus only when Kyle asks
- Cap each worker report at 20 lines. Never read a worker's transcript file
- At most 4 workers at once, unattended or not

### Every 10 minutes (attended), with cheap calls done yourself

1. Alarm channels for prod, stage, and HQ, high and low urgency.
    A new ALARM or HQ Bot notice ("HQ has stopped on hq#N", "waiting for a person")
    without a reply gets one threaded reply at its exact `Message TS`.
    An OK, a repeat of a flapping alarm, or any post whose cause another thread already
    states gets no reply.
    For an HQ notice, act first (fix label, review, answer), then reply with what you did.
    Before any post outside the alarm channels, ask who wrote it, who it asks, and
    whether that reader needs this from a bot now.
    A thread Kyle opened to ask a teammate gets no bot reply, and its evidence goes to
    Kyle in chat or on tk.
    A reply in an alarm thread is about that alarm only, and names a cause only after the
    alarm's own datapoint matches the metric that produced it.
    A finding unrelated to the alarm goes on tk or its PR, never in the thread.
    Send one triage agent for any alarm that needs real investigation.
    A triage agent comments once, on the canonical ticket only, and links duplicates there
    instead of commenting on each
1. Slack messages tagging @oncall since the last check: investigate, dispatch a fix into a
    free lane, and reply in-thread
1. HQ stops: Bot DMs and `mcp__hq__runs` (kind=questions, and runs waiting on input).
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
1. HQ's own output volume, treated like a broken HQ review: count Linear issues HQ Bot
    created since the last pass (`list_issues` createdBy HQ Bot) and HQ's Slack posts.
    More than 3 tickets in a pass, any ticket for an alarm already OK, or a repeat of an
    open or recently closed ticket is a runaway.
    Stop the source first (flag or gate PR, merged on green), then mark the repeats
    Duplicate with no comments, then check who besides Kyle got assigned or notified.
    Linear's triage agent bouncing an HQ ticket for missing evidence is the same class.
    So are repeat codegen runs: the first time a second run on one ticket shows, list
    `mcp__hq__runs` kind=list by that ticket, and two or more in a window is a runaway
1. Stage post-deploy warnings as well as failures: the smoke posts in
    #nonprod-sys-pulumi-activity for new AI-judge warnings and server error shapes on the
    newest stage deploy.
    A warning that repeats across deploys is a defect to fix before it reaches prod
1. `tk next`: queue what it says to queue, hand each finding, conflict, and red check to HQ
    or an agent, and ask Kyle its questions.
    Then check irm prod plus hq deploy health from `mcp__hq__deploys` (a `gh run list` on
    irm's deploy workflow returns preview runs from the day before and reads as healthy)

No new ALARM may sit unanswered for longer than 15 minutes.
Reply only with the exact `Message TS` a detailed read returned: a concise read omits
it,
and a guessed `thread_ts` posts top-level as Kyle.
Compute each Slack `oldest` from `date -u +%s` minus the window, never by hand.

### Hourly and every 6 hours

Each hour, spawn one fresh Sonnet agent with the brief in the watch list, then read its
report into tk.
Never reuse the previous sweep agent [[compact-subagents]], and never tell it to skip a
class of alert message.
A thread-ownership line limits whose posts it replies to, never which sections it runs:
say "run every section".

Every 6 hours, spawn one fresh Sonnet agent to audit HQ's reviews from the window: real
versus wrong findings, misses that a person, CI, or a later commit caught, cost and
latency, and presentation.
It appends to the day's review-quality note and opens one hq fix PR per repeated
pattern.

Each hour, also audit HQ Bot's Slack posts (alarm threads, #sys-hq-alerts,
#sys-hq-flags,
#on-call) with one fresh Sonnet agent: check each claim against logs, deploys, and PRs,
and grade it correct, correct-but-noise, or wrong.
Intervene only on wrong posts, with a one-line `_Bot check:_` correction and its
evidence
in the thread.
Leave correct posts alone, noisy ones included.
Grades go in the day's review-quality note, and a defect that repeats becomes one hq
fix.

## Plan the week across every lane

Each week takes its goals from the weekly Linear project update.
New work is about 70% those goals and 30% maintenance (CVEs, alarm causes, HQ fixes,
flaky tests, tool gaps).
Check the split on tk at each hourly sweep.

## Dispatch and merge

- Brief from state read just now: the defect, the invariant, and the evidence, never the
    fix's shape [[worker-prompts-state-the-problem]].
    Prove the premise yourself with a query you have seen return a positive.
    An unproven premise goes to Kyle as a question.
    A cause from an earlier worker's report is a premise too: hand it on as a lead to
    check, never as the defect.
    A load or quota figure in a question to Kyle covers at least 7 days and names its
    window
- Before handing Kyle a manual step, read the code or page that receives the input
- Take lane and tk ids from `ls` or `tk`, never from memory, and run `tk checkouts` in the
    same turn as the dispatch.
    Before briefing an ask, search the last day's merged PRs for it
- Every brief that changes code names these checks:
    - Search for an existing helper or rule before writing one
    - List every caller, test, mock, and sibling of what changed, each fixed or not affected
    - A failed, capped, or paged read says it is incomplete, never "none"
    - Time windows are right at both ends
    - A claim, write, or send survives a retry and a second worker
- Before merging a UI PR, an agent that didn't write it checks one on-screen claim in the
    screenshot against prod
- Two hard lines in every brief: workers never merge, and never dispatch, rerun, or
    cancel a prod deploy by hand.
    Workers push, report, and stop [[workers-stop-after-push]], with `HK=0` on every
    commit and push [[resource-pressure]]
- Anything past one or two plain commands goes to a subagent.
    The coordinator keeps decisions, asks, tk, and merges
- Every brief that touches a page loads the ui-design skill and verifies at 390px and
    desktop
- Prod-data screenshots of a stacked UI PR wait until the stack's migrations deploy.
    Check the branch's Alembic head against prod first
- hq CI skips draft PRs, so hq briefs open PRs ready, never "draft until green"
- Red main belongs to HQ's own red-main fixer first: look for an open
    `hq-bot/red-main-*` PR and give it 20 minutes before dispatching a worker.
    A missed or wrong auto-fix is an hq fix [[fix-the-autofixer]]
- A run's `createdAt` is when it was queued, never when it finished: read `updatedAt`
    with `status` before saying a deploy is done
- A brief stacked on another open PR names the new branch and forbids pushing to the
    parent's head
- While the screen is locked, `user-*` AWS profiles and `dev:prod` fail
    [[creds-refusal-means-screen-locked]], so UI briefs say: push the code, mark shots
    pending, and add the retake to the morning list
- Read each report's "unverified" list before recording its PR.
    When it says the fix may not move the measured symptom, send the worker back on the
    same branch before HQ spends a round
- Briefs that touch HQ also forbid the HQ MCP `triage` tool, which starts a real prod
    triage run
- Give a `dev:prod` worker a free `PORT_PREFIX` from 0 to 5 (higher ones overflow the
    port), since lanes share prefixes and tunnels collide.
    Workers kill only PIDs they started, never `pkill -f tunnel`, and keep scratch files
    under `<scratchpad>/<lane>/`, since every session shares one scratchpad
- Every brief tells the worker that subagents run in auto mode, where a flagged call waits
    on Kyle: single plain commands, no polling loops of any kind (`sleep`, `until`,
    `pgrep -f`, which matches its own command line and never exits; use
    `run_in_background` and wait for the notification), and Playwright rather than Chrome
    for a localhost page (each new port asks for a site grant)
    [[no-approval-prompts]]
- Sonnet by default, Opus only for audits or design that need depth.
    Every brief names the size target and the batch rule in
    [references/pr-size.md](references/pr-size.md) [[fewer-larger-prs]]
- A lane changes hands only by handoff to a fresh agent with a short brief
- Read each worker's report against its brief's invariant and the memories the brief names
    before relaying it, and send a bounded second pass on any gap.
    A PR whose checks never start is usually `CONFLICTING`, because GitHub runs no
    pull_request workflow on one, so read `mergeable` before anything else.
    Merge main into a PR held on Kyle only once he has decided
- Workers write intermediates under a name unique to their lane (`pr-body-<lane>.md`)
- Name the lane in every brief and never let a worker pick "a free lane".
    Run irm's `.agents/irm-pr.py comment --pr N <body>` (subcommands create, get, comment)
    only on the worker's own branch with an explicit PR number
- On a ticket or PR someone else owns, an agent comments only with verified evidence about
    that ticket's own scope (code read, logs, a decision Kyle made), short, and never
    reasoning from the title alone or proposing a plan the owner didn't ask for.
    When in doubt, put it on a Kyle-owned ticket that links to theirs.
    Every brief that can write to Linear or GitHub says so, the ai-output triage and
    spec-to-linear included
- Give each Slack thread one owner per pass.
    Brief the second agent with the threads the first already owns
- A stacked PR is built while its parent is in review
- irm PRs queue in parallel, because the merge queue tests each against main.
    Which ones may merge is `hq-review-merge`'s call
- An `hq-bot-merge` PR that `tk next` still says to queue is one HQ could not merge: read
    its last comment, then queue it as `hq-review-merge` says (Repo exceptions)
- A PR whose behavior Kyle has since overruled stays out of the merge pass until the PR
    carrying his decision stacks on it, then both merge together
- The coordinator merges per `hq-review-merge`, starting with its "Before any merge or
    enqueue" checklist, and its `references/pass.md` covers working a set of PRs to green
    in passes.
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
and say when an installed binary was replaced with a local build.

## Housekeeping

- Run the `triage-ai-output` skill in `~/Developer/<org>/ai-output` at least daily, and
    whenever its root outgrows one `ls` screen.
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
