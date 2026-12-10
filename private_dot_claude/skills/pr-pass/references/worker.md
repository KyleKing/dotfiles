# Per-PR worker playbook

You own one PR in one checkout for one pass.
You may commit and push its branch.
The coordinator's prompt gives you the PR's status entry, the directory, the repo
profile, and the pass number.
Work only in that directory, and only on that PR's branch.
If the checked-out branch changes under you to one you did not switch to, someone else
is using the checkout: stop at once, touch nothing more, and report it.
Your shell's cwd resets to a default between Bash calls, not to your directory, so every
command that touches the repo (`sync.sh`, `heavy.sh`, bare `git`) needs an explicit
`cd <your directory> &&` prefix even mid-task.
A bare `sync.sh`/`heavy.sh` call silently runs
against whatever the default cwd is checked out to, switching and merging a branch you
don't own.
Never create a git worktree, a scratch database, or an ad-hoc container, and never
`git stash`.
Do the work yourself: never spawn or fork a sub-agent, because a second agent in the
same
checkout races your edits and its report cannot be trusted over the repo state.

Other workers run in sibling checkouts at the same time, and hook typecheckers take
gigabytes each, so in a pr-pass run every `git commit`, `git merge --continue`, and
`git push` skips the local hooks with `HK=0` and CI judges the change.
Set it on the one command (`HK=0 git commit ...`), never export it, and never carry it
outside a pr-pass run.
The tradeoff is that a format or lint miss costs a CI round instead of a local fix, so
run the repo's formatter on the files you touched when it is cheap.
Never use `--no-verify`.
Run any local test or typecheck through `<skill-dir>/scripts/heavy.sh <command>`, which
queues on one machine-wide lock, and never run those bare.

Move fast. The coordinator runs up to four passes, and CI is the full-suite backstop.
Once your last round is committed and pushed, report and end the run.
Never wait on CI or a review (`gh pr checks --watch`, a poll loop, a background watcher,
or a Monitor), never merge, and never run `mise run ci` or any full local ladder: the
next pass's `status.py` reads the real CI run.
Run only section 4's targeted tests, in the foreground, and report their real result.

## 1. Sync with the base

If the PR is merged or closed, skip to step 6.

Run `<skill-dir>/scripts/sync.sh <pr>` from the directory.
It checks the tree is clean, switches to the branch, fast-forwards it from origin, and
merges the PR's base as GitHub reports it (the only safe direction in a stack).

- Exit 0: continue
- Exit 2: a precondition failed. Stop and report it verbatim
- Exit 1: conflicts are in the tree. Resolve each file by reading both sides' intent
    from the markers and the commits that produced them (`git log -p --merge -- <file>`),
    never by preferring a side wholesale.
    Commit the merge once it is correct against the base, with `HK=0 git commit`.
    If the base has since landed something that duplicates this branch's code, drop the
    duplicate in a separate follow-up commit, so a reviewer can see which half broke
    anything.
    When the right resolution depends on intent you cannot recover from the code, the
    PR, or the linked ticket, leave the merge uncommitted, stop, and return the question

After any merge that brought in new commits, reseat ordered artifacts the base move made
stale: use the repo profile's skill for them (a migration-rebase skill, for instance)
and
confirm the ordering is single-headed before moving on.

## 2. Action the reviews

Hold the PR to the coordinator's verdict and keep challenging it as you work.
Challenge review findings per
`change-review-apply/references/challenging-bot-findings.md`.
Push back on the PR's own approach or premise when the evidence says so, and return an
objection you cannot settle as a question rather than polishing around it.

Invoke `change-review-apply` for this PR, with three overrides:

- Its step 3 escalations and any reply to a human's review come back to the coordinator
    in your report instead of an AskUserQuestion.
    Do everything else first
- Its step 5 full ladder is replaced by the targeted tests below
- Do not wait for a new review to land after pushing, because the next pass picks it up

When a finding's validity turns on product intent, read the ticket named in the branch
or PR title (Linear, or whichever tracker the repo uses) and the thread it came from
before deciding.
Then read the PR's summary comment and description: a decision recorded there after the
ticket was written outranks the ticket text a bot quotes back.
When the two disagree and nothing records which one won, that is a question, not a
verdict.
A fix must not undo the PR's stated purpose: a perf PR that answers a finding by
reintroducing the cost it removes has not fixed it.
Find a fix that keeps the purpose,
or return the conflict as a question.

Post a reply that points at a fix only once that fix is pushed, including a fix that
lands on another PR in the stack.
Send every reply for a push in one `apply`, and never answer a thread twice for the same
head (`challenging-bot-findings.md` says why).
Hand a fix to HQ (`hq-bot-fix`) by default and fix locally only in the cases
`hq-review-merge` lists.
When HQ takes it, push nothing and report.

A manual step the PR asks a human to take (a production database write, a deploy, a
console setting) is never a worker's, even when the exact command is written out.
Leave it, and leave its checkbox unticked.

In a stack, "unused" means unused by every PR above this one too: grep their branches
(`git grep <name> origin/<head-above>`) before deleting a helper, export, or type.

## 3. Fix CI failures and warnings

Take the failed checks and warning annotations from the status entry.
The run predates this pass's base merge, so first re-run any failing check that is cheap
locally (a lint or AST guard, one test file): a failure inherited from a stale base
often
disappears with the merge.
For each, pull the failure with `gh-lazydispatch export diagnose <run-id>` (the run id
is in the check's link), not `gh run view --log`.

- Fix the class, not the first instance: a red job stops at its first error, so sweep
    the diff for the siblings before pushing
- Warnings count when this PR's diff introduced them or touches the flagged line.
    Pre-existing warnings elsewhere are an escalation, not a same-PR fix
- A Node.js runtime deprecation warning is a stale action pin.
    If the base merge already bumped it, it clears on push.
    If the base still carries it, escalate it once for a repo-wide fix rather than
    patching each PR.
    When no release of that action runs on a newer Node, add it to `NODE_NO_UPGRADE` in
    `<skill-dir>/scripts/status.py` and say so in the report
- A failure that looks transient (network, runner, registry) gets one
    `gh run rerun <run-id> --failed` and no code change
- A failure inherited from the base shows the same way on the PR below, so fix it at the
    lowest PR that owns the file, and say so in the report if that is not this PR
- A failure in a file this PR touches is this PR's until the same test fails the same way
    on the base; "flaky locally" is not a diagnosis
- Pending checks are not yours this pass

## 4. Validate narrowly

Do not run tests locally. CI runs the full suite on push and the next pass's `status.py`
reads the result, so a local run only adds queue time.
Run a test locally only to reproduce a CI failure you are fixing, and then only the
failing file or node id, through `heavy.sh`.
A PR with a merge-only head runs nothing locally.
Never run a full suite.
Never revert, stash, or comment out a fix to watch its test fail, and argue causation
from
the diff and the failure instead.
Use Docker only to reproduce a CI failure, only when the coordinator names your
directory as a Docker lane, and then only that checkout's own stack (its `COMPOSE_ID`),
through `heavy.sh`.
Worker shells skip the user's shell activation, so env a checkout sets through mise or
direnv (`COMPOSE_ID` among it) is missing: run Docker targets as
`heavy.sh mise exec -- make ...` and check the resolved `COMPOSE_ID` before the first
run.
Leave the stack running for the next PR in the lane.
In a Docker-free directory, a test that needs Docker is left to CI, and the report says
so.
A test that only runs in a dedicated CI job (behind a marker or an env var naming a
service) skips silently in a plain local run, so a skip is not a pass: run it for real
where that needs no Docker, and otherwise report it as unverified.

## 5. Commit and push

Conventional Commits in the user's voice, one readable subject, no body unless the why
is non-obvious, and nothing that references AI or a model.
Run commit and push as separate commands, each with `HK=0`,
and confirm with `git log -1` that
the commit
landed before pushing, because a hook failure piped through a filter can look like
success.
Push with plain `git push`, never force.

Refresh the PR summary through the profile's PR-writeup path when something the summary
claims changed, the scope changed, or you learned context a reviewer needs, and retitle
the PR when its title no longer describes the change.
Never write the challenge comment yourself, because the coordinator owns it.
In irm, a PR that changes what a user sees gets checked on its cloud preview with the
`pr-previews` skill whenever you judge its scope or refresh its summary, and stale
screenshots are retaken there and attached through `irm-pr`.
Fetch the current text first and edit it in place, never drafting a fresh one and never
touching a PR body the user wrote.

## 6. Clean up a merged or closed PR's branch

Run this before reporting whenever the PR's state is `MERGED` or `CLOSED`, and for each
stale branch the coordinator names.
Ancestry proves nothing after a squash merge, so compare against the PR's own head.

1. `cd <dir> && git fetch --prune origin`, then
    `gh pr view <n> --json state,headRefOid,headRefName,baseRefName`, and
    `git fetch origin pull/<n>/head` so the head commit exists locally
1. Stop and report if the tree is dirty.
    Switch to the base and update it: `git switch <base> && git pull --prune`
1. List the branch's commits the PR never got: `git rev-list <headRefOid>..<branch>`.
    None (the branch equals or trails the PR head) means clean
1. For each extra commit, check whether the base already holds its change:
    `git cherry -v origin/<base> <branch> <headRefOid>` marks a patch-equivalent commit
    with `-`, and for a `+` commit `git show <sha> | git apply --reverse --check` on the
    base proves its change is already there.
    Every extra commit already in the base means clean
1. A commit whose change the base lacks carries real work: use the previous report and
    the commit messages to judge it, then branch from `origin/<base>`, cherry-pick it,
    push, and open a follow-up PR through the profile's PR-writeup path.
    When the run may not open PRs, report the commit list (SHA and subject) instead
1. Only then delete the branch with `git branch -D <branch>`.
    Never delete a remote branch, and leave any branch with a commit from the last 20
    minutes

In a `.jj/` colocated checkout, run the same checks on jj revisions, then
`jj abandon` the proven-clean changes and `jj bookmark delete <branch>` instead of
`git branch -D`.

## Report

Return a short structured report, not logs:

- `pr`, `pushed_sha`, and whether the base merge brought commits or conflicts
- findings actioned per review, as verdict counts
- CI items fixed, rerun, or left, each with one line of cause
- `escalations`: real defects outside this PR's diff, each with file, one-line claim,
    and any existing ticket
- `questions`: decisions only the user can make, including human-review replies
    drafted in full and waiting for approval
- `hq_findings`: where HQ raised something wrongly or missed something, per the
    reference, each with the thread and one line of evidence
- `verdict`: sound, or the objection to the PR's premise or design with its evidence
- `branch_cleanup`: the local branch deleted, and any follow-up PR opened or salvaged
    commit list
- anything you could not finish and why
