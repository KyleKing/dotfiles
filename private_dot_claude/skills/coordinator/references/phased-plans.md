# Multi-phase plans

Target: a plan file (`ROADMAP.md`, `docs/**/plans/*.md`) or a phase name.
With neither, find the plan before doing anything else.

The contract for working a plan phase by phase: coordinate subagents, commit at
checkpoints, and ask rather than guess.

## Before starting: confirm scope

Read the plan, then use AskUserQuestion once, before the first edit, to settle anything
that would change the work: which phases are in scope, any already done or obsolete, a
genuine fork the plan leaves open, and whether committing on the user's behalf is
wanted.
Don't ask what the repo answers, and don't ask permission to begin.

If the plan is clear and the phases are unambiguous, say what you are about to do in two
lines and start.

## Per phase

1. Restate the phase in one line
1. Fan out with subagents where the work is independent (separate modules, separate test
    files, research that would flood the conversation), in a single message.
    Keep sequentially dependent work in the main context
1. Write the code, following the path-scoped rules for the files touched
1. Verify: tests exist and pass, lint and type checks are clean.
    Use a project-level run or test skill if one exists, else the project's own commands
    (`mise run ...`, `hk check`, `uv run pytest`), never invented ones.
    Before a checkpoint that opens or updates a PR, run slop-strata and detest once each
    per `change-review-apply/references/slop-and-detest.md`, record each finding's
    resolution in the AI Summary, and never block on them
1. Test exploratorily where the thing can run: launch the CLI, the TUI, the server, the
    site
1. Commit at the checkpoint. Running a plan this way grants the commit exception in
    CLAUDE.md, so committing is the default unless the scope question said not to.
    Conventional Commits, one subject line, no body unless the why is non-obvious
1. Update the plan document: mark the phase done and record anything discovered that
    changes later phases

## When to stop and ask

Ask through AskUserQuestion, mid-run, when a choice is the user's: a real design fork, a
phase whose premise turned out wrong, or scope that has grown well past the plan.
Do everything that does not depend on the answer first, then ask.
Don't batch every uncertainty into one interrogation at the end.

## Finishing

Leave no scratch files in the repo, no commented-out code, and no ambiguous
half-finished
plan branches.

Report in plain sentences: what changed, what failed, what comes next.
Lead with the lines that change the user's next action.
Say explicitly when a phase was skipped or blocked, and why.
