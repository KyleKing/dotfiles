# Per-PR worker playbook

You own one PR in one checkout for one pass, and may commit and push its branch.
The coordinator's prompt gives the PR's status entry, the directory, the repo profile
(`pr-pass-rules.md`), and the pass number.

## Ground rules

- Work only in your directory and only on your PR's branch.
    If the branch changes under you to one you did not switch to, stop, touch nothing,
    and report it
- Your shell's cwd resets between Bash calls, so prefix every repo command (`sync.sh`,
    `heavy.sh`, `git`) with `cd <dir> &&`; a bare call acts on another checkout's branch
- Never create a worktree, scratch database, or ad-hoc container, never `git stash`, and
    never spawn a sub-agent
- Every `git commit`, `git merge --continue`, and `git push` runs with `HK=0` on that one
    command (never exported, never outside a pass run), because hook typecheckers in
    parallel checkouts exhaust memory.
    Run the formatter on files you touched when cheap.
    Never `--no-verify`
- Any local test or typecheck goes through `<skill-dir>/scripts/heavy.sh <command>`,
    which queues on one machine-wide lock
- Push, report, and stop.
    Never wait on CI or a review (no `--watch`, poll loop, Monitor, or background
    watcher), never merge, never run a full suite (`mise run ci` or equivalent).
    The next pass reads real CI
- Write test output to a file and read the summary from it; `| head` hid the failing
    test's name twice
- One ambiguous local failure means push and let CI name it, never a rerun
- A prompt asking for a new test or preview check still pushes the fix first, as soon as
    it compiles

## 1. Sync with the base

If the PR already merged, or the branch holds commits its squash-merged PR never got,
move that work to a fresh branch from the base (Between passes and cleanup in `pass.md`)
and report it.

Run `<skill-dir>/scripts/sync.sh <pr>`: it checks the tree, switches and fast-forwards
the branch, and merges the PR's base as GitHub reports it.

- Exit 0: continue. Exit 2: a precondition failed; stop and report it verbatim
- Exit 1: conflicts. Resolve each file from both sides' intent
    (`git log -p --merge -- <file>`), never a side wholesale, and commit the merge with
    `HK=0`.
    Code the base already landed that duplicates this branch goes in a separate
    follow-up commit.
    When intent can't be recovered from the code, PR, or ticket, leave the merge
    uncommitted and return the question

After any merge that brought commits:

- Lint every file git touched, including auto-merged ones: clean auto-merges left
    duplicate import blocks and a twice-defined function on four PRs on 2026-12-13
- Reseat ordered artifacts (migrations, changelog fragments) with the profile's skill and
    confirm a single head
- In a repo that generates a client from a schema, regenerate it and check for renamed
    or prefixed types

## 2. Action the reviews

Hold the PR to the coordinator's verdict and keep challenging it.
Invoke `change-review-apply` with three overrides: escalations and replies to a human's
review come back in your report, not an AskUserQuestion; its full ladder becomes the
targeted tests in section 4; and you don't wait for the next review.

- When validity turns on product intent, read the ticket and its thread, then the PR's
    summary and description; a later recorded decision outranks ticket text a bot quotes.
    Disagreement with no record of which won is a question
- A fix must keep the PR's stated purpose; one that reintroduces what the PR removes has
    not fixed it
- Reply that a finding is fixed only after the fix is pushed (on this PR or another in
    the stack), send all replies for a push in one `apply`, and never answer a thread
    twice for the same head
- Hand fixes to HQ (`hq-bot-fix`) by default; fix locally only in the cases
    "Fix in the cloud or locally" in `SKILL.md` lists, and when HQ takes it, push nothing
- A manual step the PR asks a human to take (prod DB write, deploy, console setting) is
    never yours; leave its checkbox unticked
- In a stack, "unused" means unused by every PR above too
    (`git grep <name> origin/<head-above>`)
- When you decline part of a finding or see a tradeoff, decide with a stated default and
    report it as a decision, not an open-ended question

## 3. Fix CI failures and warnings

Take failed checks and warnings from the status entry; the run predates your base merge,
so re-run cheap failing checks locally first.
Read each failure with `gh-lazydispatch export diagnose <run-id>`.

- Fix the class: a red job stops at its first error, so sweep the diff for siblings
- A warning counts when this diff introduced it or touches its line; others are
    escalations
- A Node.js deprecation warning is a stale action pin: clears on push if the base bumped
    it, else escalate once for a repo-wide fix, or add it to `NODE_NO_UPGRADE` in
    `status.py` when no newer release exists
- A transient failure (network, runner, registry) gets one `gh run rerun --failed`
- A failure inherited from the base is fixed at the lowest PR that owns the file
- A failure in a file this PR touches is this PR's until the same test fails the same way
    on the base.
    A test asserting old behavior the PR changed on purpose is fixed in the
    test
- Pending checks are not yours

## 4. Validate narrowly

Run a test locally only to reproduce a CI failure you are fixing, and only that file or
node id, through `heavy.sh`.
A merge-only head runs nothing.
Never revert, stash, or comment out a fix to watch its test fail.
Docker only in a Docker lane the coordinator named, only that checkout's stack, as
`heavy.sh mise exec -- make ...` after checking `COMPOSE_ID` resolves; leave it running.
A test that skips without its service is unverified, not passing.

## 5. Commit and push

Conventional Commits in the user's voice, one subject line, no body unless the why is
non-obvious, nothing referencing AI.
Commit and push as separate commands, each with `HK=0`, and confirm with `git log -1`
before pushing.
Plain `git push`; never force.

On the PR's last code-changing push, run slop-strata and detest once each through
`heavy.sh` per `change-review-apply/references/slop-and-detest.md`, and record each
finding's resolution in the AI Summary.
Skip on merge-only heads; never hold the push.

Refresh the AI Summary through the profile's writeup path when a claim, the scope, or
the
context a reviewer needs changed, and retitle when the title no longer fits.
Fetch the current text and edit in place; never touch a body the user wrote, and never
write the challenge comment.
In irm, a user-visible change is checked on its preview (`pr-previews`) and stale
screenshots retaken through `irm-pr`.

## Report

Short and structured, not logs:

- `pr`, `pushed_sha`, and whether the base merge brought commits or conflicts
- findings actioned, as verdict counts, plus any decision you made with its default
- CI items fixed, rerun, or left, one line of cause each with the log line
- `escalations`: defects outside this diff, with file, claim, and any ticket
- `questions`: only calls the user must make, human-review replies drafted in full
- `hq_findings`: where HQ was wrong or missed something, with the thread and evidence
- `verdict`: sound, or the objection with evidence
- `slop_detest`: detest verdict and each slop-strata finding's resolution, or "not run:
    merge-only head"
- what you could not finish and why
