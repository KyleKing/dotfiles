---
name: detest
description: Check that a change's tests prove its fix, using the detest CLI (kyleking/detest). Use when asked to run detest, prove a fix has a test that fails without it, audit what tests are worth, mutate, or select tests for a change, and before marking a fix PR ready.
---

# detest

`detest` is installed through mise (`github:KyleKing/detest`).
`detest --help` lists the
commands, and this file is what `detest skill` prints, so refresh an installed copy with
`detest skill > ~/.claude/skills/detest/SKILL.md` after an upgrade
(`mise upgrade github:KyleKing/detest`).
Tell the user when you upgrade or overwrite the
installed binary.

## Run it in a project directory

It anchors on one project (a Go module, a Python project with a `uv.lock`, or a
TypeScript package
with a `pnpm-lock.yaml` and Vitest).
In a monorepo
such as irm, point it at the service with `-C`, never the repo top (the top detects no
adapter):

```sh
detest init -C common                              # writes common/.detest/detest.toml
detest prove -C common --base origin/main --force  # --force when the PR title is not "fix:"
```

`init` writes an untracked `.detest/`. Delete it when you are only checking, unless the
user wants the ledger committed.
Never `git add` it unasked.

TypeScript traces per test file, not per test, and each tree gets its own
`pnpm install`,
so a run takes minutes on a large app.
A test that fakes the storage, clock, or network the old code
read can report `no-proof`: read what the fake hides before blaming the tool.

## Reading `prove`

- `proven` names the test that fails at the merge base and passes at head.
    Report it.
- `no-proof` means every changed test passes without the fix.
    Strengthen the test.
- `no-test` and `head-red` fail the gate.
- `loosened` means an old version of a changed test fails against the new code.
    Make the
    code keep the old contract, or say why the change is intended.
    Do not weaken the test to
    silence it.
- `append-only` lists changed test files that only gained lines, whose old tests were
    read from the head run instead of run again.

`prove` checks out temporary worktrees of its own, which is not the same as using
`git worktree`.
A large test change (several hundred tests) can pass the
timeout at the "old tests at head" stage: report that as not completed and give the
cases that finished.

## Other commands

`audit` ranks what each test is worth, `mutate` plants mutants, `select` picks the tests
a change must run, and `rules` runs the repo's ledger rules.
All take `-C`.
`mutate` and `trace` are slow, so run them only when asked.
When pruning, review both of `audit`'s queues (tests that caught nothing, and tests a
neighbor already covers) and read each against the code before removing it.
