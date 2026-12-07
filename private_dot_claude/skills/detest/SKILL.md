---
name: detest
description: Check that a change's tests prove its fix, using the detest CLI (kyleking/detest). Use when asked to run detest, prove a fix has a test that fails without it, audit what tests are worth, mutate, or select tests for a change, and before marking a fix PR ready.
---

# detest

`detest` is installed through mise (`github:KyleKing/detest`).
Read `detest --help` and
`~/Developer/kyleking/detest/README.md` for the full command list.
Upgrade it with `mise upgrade github:KyleKing/detest`: 0.7.3 lacked
subdirectory support and ran plain `python3` instead of `uv run`, which failed with "No
module named pytest".
Tell the user when you upgrade or overwrite the installed binary.

## Run it in a project directory

It anchors on one project (a Go module, or a Python project with a `uv.lock`).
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
