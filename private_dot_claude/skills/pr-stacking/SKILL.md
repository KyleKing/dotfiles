---
name: pr-stacking
description: Plan and scaffold up to four stacked PRs, skeleton first, synced by merge-forward, never rebase. Use when stacking a feature, splitting work into stacked PRs, or syncing a stack.
---

# PR stacking

Draft a stacking plan, get explicit approval, then scaffold the approved branches and
draft PRs.
Never skip straight to execution.
Working open PRs to green in repeated passes is `hq-review-merge`'s pass run, which uses
the sync rules below.

## Identifying an existing stack

When invoked on an existing PR, discover the full stack with `gh` instead of asking the
user or assuming the named PR stands alone:

```
gh pr view <n> --json number,baseRefName,headRefName,title,url
```

Walk down by finding the PR whose head is `baseRefName`
(`gh pr list --head <branch> --state all --json number,baseRefName,headRefName,title`)
until the base is the default branch.
Walk up with `gh pr list --base <headRefName> --state open --json ...` until no PR has
that base.
Report the chain (`<n1> > <n2> > <n3>`) before acting on it.

## Phase 1: plan

Produce a stack of at most 4 PRs, fewer when a stage needs no review cycle of its own.
Stack only a change past the limits in `coordinator/references/pr-size.md`.
If the feature needs more than 4, say so and ask before proposing a longer stack.

Default shape:

1. **Walking skeleton**: the thinnest path through every layer the feature touches (schema
    or accessor through to caller, UI, or endpoint), happy path only, minimal tests, no
    polish
1. **Additional vertical slices** (0 to 2 PRs), only for materially independent slices (two
    unrelated entry points into the same core logic), each a complete path end to end
1. **Edge cases and extended logic**: validation, error handling, less-common paths.
    Touching one layer at a time is fine here
1. **Polish** (optional): observability, docs, extra coverage, only when large enough for
    its own review pass

For each PR, write:

- branch name and base (the branch below, or `main` for the first)
- one paragraph of scope: what it does and what it defers to a later PR
- a review note when it introduces an interface (accessor, query shape, endpoint
    signature) the reviewer cannot judge without its caller, naming the later PR that has
    the caller

Skip "horizontal" and "vertical" as labels.
Say whether each PR cuts across all layers or stays within one.

Present the plan and stop. Wait for explicit approval before touching git.

When the feature crosses a numbered security invariant, read
`references/security-boundary.md` before drawing the split.

## Phase 2: scaffold (on approval)

Create branches and draft PRs bottom-up, with the repo's own PR-creation skill or script
when it has one, else:

```
git checkout -b <branch-1> main
git push -u origin <branch-1>
gh pr create --base main --head <branch-1> --draft --title "..." --body "..."

git checkout -b <branch-2> <branch-1>
git push -u origin <branch-2>
gh pr create --base <branch-1> --head <branch-2> --draft --title "..." --body "..."
```

Every PR whose base is not `main` belongs in a GitHub native stack.
`ai-gh-pr.py create --base` and most repo PR scripts link it, and a raw `gh pr create`
needs `gh stack link <branch-1> <branch-2> ...`, bottom to top.
Keep PRs as drafts unless told otherwise.
Each description links the PR below and says it is part of a stack.

## Syncing the stack by merge-forward

Never rebase or force-push a branch in an open stack.
Multiple commits per branch are fine.

Whenever a branch gains commits the branches above lack (review fixes on a lower PR, or
`main` moving under the bottom PR), merge forward one level at a time, pushing as you
go.

Fast-forward local `main` immediately before every merge of `main` and before trusting
any conflict signal involving it (GitHub's `mergeable` or `mergeStateStatus` on a PR
based on `main`, or a local test-merge).
`hq-review-merge`'s `sync.sh` merges `origin/<base>` from a fresh fetch and needs no
extra step.

```
git fetch origin main:main
git checkout <branch-1>
git merge main          # only when syncing from main
git push
git checkout <branch-2>
git merge <branch-1>
git push
```

Squash or regular merge to `main` is fine per PR.

When the bottom PR merges, retarget the next PR to `main` first
(`gh pr edit <n> --base main`), then `git merge main` into it.
In a native stack, `gh pr merge` on the bottom PR fails with "Auto-merge is not
supported for stacked pull requests" and `gh pr edit --base` fails with "part of a
stack".
Use `gh stack merge <bottom-pr> --yes`, which queues that PR (and anything below it) and
lets GitHub retarget the next one.

### Merge only from the base into the dependent

Every merge runs from the branch a PR is based on into the branch that depends on it.
Merging an upper branch into a lower one makes GitHub auto-merge and close the upper PR
and retarget any PR based on it.
`git merge` gives no warning, so check before merging:

```
git merge-base --is-ancestor <other-branch> <branch-you-are-on> && echo "safe: other-branch is below you"
```

`--is-ancestor A B` exits 0 when A is an ancestor of B, so name the branch below you
first.
Once both branches have their own commits, the check fails for a correct merge too.
Treat that failure as unproven and settle direction from the stack order: merge in the
branch your PR is based on.

If a PR you didn't touch shows as merged or closed, or a sibling's `baseRefName` changed
on its own, follow `references/recovery.md`.

### Retarget before pushing, never in the same window

Retarget a PR's base first, let it settle, then push.
Keep that order for each PR separately in a bulk restack.
When `gh pr checks <n>` prints nothing after a push, read `references/recovery.md`.

## Validating a fix before it propagates

The hook suite (hk, pre-commit) runs format, lint, and type-check per commit, so trust
its output.

- Run targeted tests for the files or module the fix touches (`pytest -k <name>`, or the
    project's scoped-test flag), never a full suite mid-stack
- Let CI be the full-suite backstop: push, and when CI flags something, fix forward with a
    small commit and re-sync upward
- Use the project's full gate ladder only when the fix touches shared infra many suites
    depend on, or CI is slow or flaky enough that a local check is faster
- When the shared dev stack's migration or fixture state does not match the checked-out
    branch, reset it with the project's own reset command.
    Never start an ad-hoc container or scratch database, and ask the user first when a reset
    would discard state they asked you to keep

## Inserting a PR into the middle of a stack

When a fix must land between two branches that already have commits and open PRs, follow
the insertion steps in `references/recovery.md`, which hold the one allowed rebase in a
stack.
