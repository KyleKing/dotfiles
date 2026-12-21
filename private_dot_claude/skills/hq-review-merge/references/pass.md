# Pass runs

Loaded when `hq-review-merge` is asked to work a set or stack of PRs to green in
repeated passes (stops after four passes or once every PR is green with nothing left to
action).
Invoke explicitly with `<me|peeps|"query"> <yes|no drafts> [dir globs]`.

Target: `$ARGUMENTS`, three positional parts.

1. Authors. `me` is the user's open PRs. `peeps` adds `app/coverbase-hq-bot`,
    `app/dependabot`, and `app/github-actions`.
    A quoted value is a `gh pr list --search`
    query.
    `status.py --authors <value>` resolves it per repo and pulls in whole stacks;
    a query that matches nothing in a repo fails, so fix the query or narrow the globs
1. Drafts. `yes` keeps them, `no` drops units with no ready PR (`--draft`)
1. Directory globs. None means the current checkout, or every child checkout when run
    from a parent, grouped by `origin` into one pool per repo

The main thread coordinates and never edits code.
Sonnet workers do per-PR work, one PR per checkout at a time, following
`references/worker.md`.
Review work is `change-review-apply`, stacks are `pr-stacking`, and HQ interaction and
merge policy are the rest of `hq-review-merge`; read those instead of restating them.

## Authority granted by invocation

Commit and push on in-scope branches (merge commits included), remove a bot's
maintenance label before the first push to its PR, add `hq-bot-fix` and post the review
that names the fix, retitle a PR and rewrite its AI Summary through the repo's writeup
path, write the challenge comment, prepend a blockers block (unattended runs), and flip
a
validated green PR to ready.
Never force-push, rebase a branch an open PR depends on, or touch a branch outside the
set.

## State lives on disk

`$(git rev-parse --git-common-dir)/pr-pass.json` in the first checkout of each repo
holds the profile, lane assignments, each directory's last branch, the pass counter,
and per-pass outcomes.
`pr-pass-rules.md` beside it holds what every worker prompt points at: the authority
line, the `HK=0` and heavy-job rules, Docker lanes, the unattended rule, known CI noise,
and the repo profile.
Re-read both at the start of every pass so a compaction loses nothing.

## Pass 0: settle scope (once)

1. Each directory must share its pool's `origin`, have a clean `git status --porcelain`,
    and no `MERGE_HEAD`, `rebase-merge`, or `CHERRY_PICK_HEAD`.
    A dirty or mid-operation directory belongs to someone else: report and drop it, never
    clean it.
    `.jj/` present means stop and ask.
    Refresh clean ones one at a time (`git checkout <trunk> && git pull --prune`), prune
    stale branches (Cleanup), and list commits from the last 20 minutes on any branch,
    since a recent commit means someone may still be working there
1. Run `scripts/status.py --authors <a> --draft <d>` from one checkout per repo.
    It is the one read of what each PR needs (conflicts, behind-base, failed and pending
    checks, warnings, open threads, draft, review decision, merge state).
    Don't re-derive it with ad-hoc `gh` loops
1. Build the repo profile from `AGENTS.md`/`CLAUDE.md` and project skills: the PR-writeup
    path (repo script, else `~/.config/my_config/ai-gh-pr.py`), skills for ordered
    artifacts (migrations, changelog fragments), the targeted-test command, forbidden
    commands, which tests need Docker, running stacks (`docker ps`), and per-checkout env
    a non-interactive shell lacks (`COMPOSE_ID` via `mise exec --`)
1. Assign each unit to one directory for the whole run so it stays warm.
    Docker PRs queue in at most two Docker directories, hot stacks first; every other
    directory is Docker-free.
    A stack stays in one directory, and its next PR starts only after the one below pushed
1. Challenge every PR (below) and dispatch each one's worker as soon as its verdict is
    sound, without waiting for the whole table
1. Ask for one approval with AskUserQuestion: the table (unit, directory, needs,
    verdict), the profile, a warning naming any directory with recent commits, and
    whether the run is unattended

## Challenge every PR

Argue against each PR with `change-review`'s "Challenge the premise": is the problem
real and proven, does it fight repo conventions, does the scope match the title.
In irm, judge user-visible scope on its preview (`pr-previews`).
Bot PRs get the same bar.
Judge review findings by `change-review-apply/references/challenging-bot-findings.md`.

`scripts/challenge.py <pr> <validated|objection> "<note>"` keeps one verdict comment per
PR and edits it in place.
`objection` carries the evidence; `validated` carries at most two sentences a future
session needs.
Read it first on every pass, and rerun the challenge only when commits since its
timestamp change scope or implementation.
An objection to premise or design is a question for the user (a blocker when
unattended), and no worker polishes that PR until it is answered.
A sound PR with a stale title or summary gets both rewritten.

**Prove a premise before briefing a fix for it.**
Check the authoritative source (PR body and comments, the log line, the run page) with a
query you have seen return a positive.
On 2026-12-13 a grep that never matched reported "no screenshots" on two PRs carrying
22, and the worker built an approval gate for a case that did not exist.

## Each pass

1. Re-read `pr-pass.json`, re-run `status.py --json`, and re-list author-scoped PRs so
    ones opened mid-run join.
    A PR behind trunk with nothing else open is done (squash needs no sync).
    A test annotation on a file outside the PR's diff is not the PR's.
    Stop when `done` is true or after four passes
1. Check machine health (Resource pressure)
1. A directory whose branch changed with no worker there was taken by someone else:
    drop it for the run, requeue its PRs, report it, never switch it back
1. Merge first (Merge pass), because each merge can make other PRs conflict
1. Dispatch per directory, bottom of each stack first, all directories in one message.
    Brief from the state `status.py` just printed, never from memory: on 2026-12-13 a
    brief said a PR "merged main earlier" after main had moved twice
1. Keep `~/.config/my_config/ai-pr-wait.py owner/repo#N ...` in the background on the
    pass's PRs and restart it on each exit.
    A worker's report says what it did, not what the PR's CI or review now says
1. Collect reports, settle questions (Questions), append outcomes to `pr-pass.json`,
    start `sleep 600` in the background, and end the turn.
    Never watch CI, arm a Monitor on checks, or poll `gh pr checks`

### Worker prompt

`Agent`, `model: "sonnet"`, pointing at `references/worker.md` and `pr-pass-rules.md`,
plus the directory, the pass number, the PR's status entry, and what the PR below just
pushed.
State the defect and the invariant, never the fix's shape.
Every agent the coordinator starts, in or outside a pass, pushes, reports, and stops: it
never waits on HQ rounds or merges.
A fix the user marked priority ships as a draft on its first working commit; a test or
preview check is a second agent's job after the push.

### Merge pass

1. Candidates are `status.py` entries with merge state CLEAN (or UNSTABLE with only known
    noise), review decision APPROVED, and no open threads or checkboxes.
    Confirm with `~/.config/my_config/ai-cr-review.py status --pr <n>` from a checkout of
    that repo, always with `--pr`, and confirm the `SKILL.md` checklist "Before any merge or
    enqueue"
1. Merge per the profile in `SKILL.md`, then confirm the PR joined with GraphQL
    `isInMergeQueue`.
    A stack merges as one unit: once every PR in it is ready, enqueue its top PR, never
    bottom-up one at a time, which restacks and re-runs CI and review on each child
    (Kyle, 2026-12-18)
1. After merges land, give every PR that went DIRTY a sync worker in the same pass,
    because the queue drops a conflicting PR without saying so.
    Leave a PR at the back of the line DIRTY when the ordering in `SKILL.md` says so
1. An HQ-authored PR escalated only for author identity (`own_identity`,
    `author_not_listed`) with a validated challenge gets the coordinator's
    `gh pr review --approve`, then merges.
    A peer gate on the user's own PR goes to the user

### Recurring failures are one fix

When one CI failure class shows up on a second PR in a run, stop fixing it per PR: open
one PR that makes it fail loudly at its source and fixes the existing instances.
On 2026-12-13 duplicate OpenAPI model names silently broke generated TypeScript on seven
PRs before hq#5159 made the schema export reject them.

### Slop-strata and detest

Once per PR, on the head that will merge, never per pass.
The worker runs both on its last code-changing push and records each finding's
resolution in the AI Summary.
Workers skipped this on most PRs on 2026-12-13, so before merging, a PR whose reports
lack `slop_detest` for a code-changing head gets a short errand agent to run them.
Neither blocks the merge.

## Questions

Workers' questions come to the coordinator, never straight to the user.

- Decide it yourself when the repo, memory, a stated preference, or a safe default
    answers it, and record the decision in the report.
    A worker's "you may want a cap" tradeoff is the coordinator's call unless it touches
    security, data loss, or scope
- Verify every fact a question rests on before asking; a question about an unchecked
    premise wastes the user's answer
- Ask only what changes your next action, batched into one AskUserQuestion per pause,
    recommended option first, each question standing alone.
    Never fold a direction change (a new repo config key, a gate, whether to persist
    something) into a list of tradeoffs to accept; ask it alone.
    For a metric or category definition, offer the competing definitions, not a threshold
- When the recommended option would settle it and the deciding fact is checkable (the
    alarm exists, the PR is superseded, a memory states the priority), decide, and list
    it in the next report under "Decided for you" so a reversal is one reply
- When a PR blocks on the user, open it in Chrome in the same pause
- Every answer is a tracked ask: write it to the board or state file at once, because
    free-text answers often add scope that otherwise lives only in the transcript
- Unattended (Kyle silent for two hours, even when pass 0 was attended): never
    AskUserQuestion.
    `scripts/blockers.py set <pr> --file <md>` puts the question at the top of the PR body
    in the user's voice (the one sanctioned body edit).
    Keep working everything it does not block, read replies next pass, `clear` once
    answered, and never hold a question longer than two passes

## Resource pressure

Before each dispatch: `uptime` against `sysctl -n hw.ncpu`, `memory_pressure -Q`, and
`scripts/lockq.sh`.
Load past about 1.5x cores, or swapping, means one Docker lane this pass and every
Docker-free lane as normal.
A lock holder past about 20 minutes is suspect: inspect it, kill a thrashing run, and
give its worker narrower targets.
Never start a stack only to keep it warm.

Postgres `initdb` failing with "No space left on device" while disk is free means the
SysV shared-memory slots (`kern.sysv.shmmni`, often 32) are full of segments from dead
test servers.
`ipcs -m -o -p` lists them; remove only those with zero attaches whose creator PID is
gone (`kill -0` fails), with `ipcrm -m <id>`.

## Stalls

"Waiting on its own background work" is a stall.
On the first notice for a priority item, and the second for any other, message the agent
to push what it has and report, then hand the rest to a fresh agent.
Check a priority agent after 15 minutes without a push (`git log origin/<branch>`).
A lane changes hands only after its owner reports; check `ListAgents` first.

## Judgment

- Before opening a fix PR, list open PRs by every `peeps` author for the same file or
    symptom
- An approval covers the diff the user saw; a later commit that widens it (named reads
    to a wildcard) goes back to the user, admin merges included
- Do what the instruction names. "Revert" is a full revert; keeping part is a question
- Prove an infra precondition on the authoritative source (the writer, not a replica)
- A broad delegation is not approval for a specific merge: name the PR, or record the
    merge as made on delegation
- On a direct squash merge, pass `--subject` and `--body` so HQ's co-author trailer
    stays out
- Size the bot label to the post: short replies open with
    `_Bot investigation, validate before acting._`, and the full banner is for long posts.
    Every link points at the exact message or line holding the context (Slack:
    `/p<ts>?thread_ts=<parent>&cid=<channel>`, built from ids you read)
- HQ owns a PR's fixes by default (`hq-bot-fix`); a local worker takes one only in the
    cases "Fix in the cloud or locally" in `SKILL.md` lists.
    Errands with no checkout work go to Haiku or the coordinator

## Improve HQ while running (Coverbase repos)

Use idle time between passes to audit HQ read-only into `ai-output/hq-audit/<date>/`,
then turn ranked findings into PRs through the same lanes.
Haiku for lookups, Sonnet for lanes and ops audits, Opus for judging review quality and
design.
Benchmark HQ Review against human reviews of the same PRs (what people caught that HQ
missed, what authors acted on), fold in workers' `hq_findings`, and treat a PR closed
for
an unproven premise as an eval case.

## Between passes and cleanup

Report each pass in a few lines (moved, still red, waiting on the user) and say it is a
safe point to `/compact`.

When the loop ends, refresh each pooled directory one at a time, skipping and naming
dropped, dirty, or recently-committed ones.
Then prune local branches: `[gone]` upstreams and branches whose PRs are all MERGED or
CLOSED.
Salvage work a squash merge never got (compare `git cherry -v` with `gh pr diff`) onto a
fresh branch from trunk by cherry-pick, report it, and `git branch -D` the old one.
Never delete an open PR's remote branch or a branch with a commit from the last 20
minutes.

## Final report

The pass 0 table beside the final one, then what is open and why, decisions waiting on
the user, and each escalation with its ticket or branch.
Lead with what changes the user's next action.
Delete `pr-pass.json` only when every PR is done.
After a long run, `decision-retro` over its merged PRs and transcript turns what got
redone into skill and memory edits.
