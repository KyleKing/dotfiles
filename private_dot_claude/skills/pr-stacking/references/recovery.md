# Recovering and restructuring a stack

## A merge ran upward and GitHub auto-closed a PR

Symptoms: a PR you didn't touch shows as merged or closed in `gh pr list --state all`,
or a sibling PR's `baseRefName` changed on its own.
A merged PR cannot be reopened, so:

1. Find the branch's tip before the accidental merge: `git reflog show <branch>`, the
    entry just before the `merge <other-branch>` line
1. Confirm the remote hasn't moved further (`git fetch && git rev-parse origin/<branch>`
    matches the SHA you are about to overwrite), then force-push the branch back to that
    SHA with `git push --force-with-lease`
1. Open a fresh PR replacing the one that auto-merged (same base and head), with a
    one-line stub body plus an `AI Summary:` comment explaining the history
1. Retarget any PR that got auto-shifted back to its correct base:
    `gh pr edit <n> --base <correct-branch>`

## A head SHA has no workflow runs after a retarget

Symptoms: `gh pr checks <n>` prints nothing and
`gh api repos/<owner>/<repo>/actions/runs?head_sha=<sha>` returns `total_count: 0`.
Check the SHA rather than the branch, since older runs on the branch make
`gh run list --branch` look healthy.

GitHub recomputes `refs/pull/<n>/merge` on a base change, and a `synchronize` delivery
that arrives mid-recompute can be dropped, so no run is ever queued.
Push an empty commit to trigger a fresh `synchronize`, or close and reopen the PR
(`gh pr close <n> && gh pr reopen <n>`), which creates the runs within seconds and loses
nothing beyond moving the PR to the top of review queues.

## Inserting a PR into the middle of a stack

When a fix belongs between two branches that already have commits and open PRs (a bug
found while demoing the top of the stack that must land below the PR that surfaced it):

1. Branch the new PR off the branch it sits above: `git checkout -b <new> <lower>`.
    Commit the fix, push, and open its PR with `--base <lower>`
1. Rebase the branch that sat on `<lower>` onto `<new>`:
    `git rebase --onto <new> <lower> <upper>`.
    This is the one allowed rebase in a stack, because it replays only `<upper>`'s own
    commits onto a brand-new, unreviewed base
1. Retarget first, since GitHub does not infer the base from a rebase:
    `gh pr edit <upper-pr> --base <new>`.
    Let it settle, then `git push --force-with-lease` on `<upper>` (SKILL.md's retarget
    rule)
1. Verify with `gh pr diff <n> --name-only` on both PRs: the new one shows only the fix,
    the retargeted one only its original changes, with no overlap

Branches above `<upper>` need nothing, because its commit content is unchanged and only
its base moved.
