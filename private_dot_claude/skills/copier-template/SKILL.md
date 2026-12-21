---
name: copier-template
description: Run and troubleshoot copier updates in a project generated from one of the user's templates, and maintain the templates themselves. Use when a task mentions copier, copier update, .copier-answers.yml, .rej files after an update, ctt or copier-template-tester, or one of calcipy_template, mdformat-plugin-template, my_go_template, or app-template.
---

# Copier

Reference: https://copier.readthedocs.io/en/stable/updating/

Template authoring is in [authoring.md](authoring.md).

| Template                               | `_subdirectory`    |
| -------------------------------------- | ------------------ |
| `gh:KyleKing/calcipy_template`         | `package_template` |
| `gh:KyleKing/mdformat-plugin-template` | `package_template` |
| `gh:KyleKing/my_go_template`           | `go_template`      |
| `gh:kyleking/app-template`             | `app_template`     |

## Updating a project

Use `--conflict=rej`, not the default inline markers:

```sh
copier update --UNSAFE --conflict=rej            # copier-update
copier update --UNSAFE --conflict=rej --defaults # copier-auto-update
```

Fleet-wide: `mani run copier-auto-update --tags=calcipy-template`.
`--UNSAFE` is required because the templates run Python in `_tasks`.

1. Start from a clean `git status` (copier refuses a dirty tree)
1. Run `copier update --pretend` first when the update looks risky
1. Run the alias above
1. Review every `*.rej` by hand. Each holds hunks copier could not apply, and the file
    itself already carries the new template content
1. Delete the `.rej` files once resolved.
    The `copier-forbidden-files` pre-commit hook (`\.rej$`) blocks the commit otherwise.
    Do not bypass it
1. Commit as `build: copier-auto-update`, or `build: partial copier-auto-update` when only
    some of it was taken

## How update works

Copier regenerates a fresh project from the old template version using the recorded
answers, diffs that against the current project to extract local customization,
re-renders with the new version, then re-applies the diff.
Conflicts are failed patch hunks.
Keep the answers file accurate, because wrong answers give a wrong baseline.

## Local experimentation vs published tags

`_commit` must name the template version the project reflects, reachable from wherever
`_src_path` points.

Experimentation (unpublished template changes against a real project): commit in the
template repo first, point `_src_path` at the local checkout, and update with
`--vcs-ref=HEAD`.
`_commit` lands on a ref that exists only locally.
Use this state only on a project branch or throwaway tree, never on `main`.

Published: `_src_path` in the `gh:` form and `_commit` on a published tag.
Only this state may reach `main` and fleet runs.

To toggle back, hand-edit the answers file (`copier update` has no CLI override): set
`_src_path` to the `gh:` form and `_commit` to the last published tag the project
contains, then run a normal update once the template work ships as a tag.
Alternatively, run the experiment on a branch, discard it with the answers file, and
update from `gh:` after the tag is published.

## Footguns

- `_commit` left in the experimentation state (a never-pushed ref such as
    `2.7.2-1-gb13734f`) makes the next update fail resolving it against the `gh:` source.
    Recover with the toggle-back above
- An untagged template gives `update` no target, because copier picks from PEP 440-sorted
    tags.
    Pass `--vcs-ref=HEAD` and expect no migrations to fire
- A missing `.copier-answers.yml` is a real error, not a default (calcipy fails with a
    bare "No such file or directory")
- Do not lower `--context-lines` to dodge conflicts, because a hunk can land in a
    similar-looking block elsewhere
- `mise` pins `copier` and `copier-template-tester` to `latest`.
    Check the installed version before blaming a config
- A stale VCS clone cache can make a second `copier update` right after tagging die with
    `git worktree add … <new-tag>` → `fatal: invalid reference`.
    Deleting the clone dirs (`$TMPDIR/copier._vcs.clone.*`, `~/.cache/copier` on Linux) and
    retrying does not always help.
    When the delta is small, hand-apply it, set `_commit` to the new tag, and commit as
    `build: copier-auto-update`.
    Restore `_src_path` to the `gh:` form if the run rewrote it to the tmp clone path

## update vs recopy

Use `update`.
Use `recopy` only when the recorded `_commit` is unreachable, the template restructured
so far that diff-apply produces garbage, or the destination is not a git repo.
`recopy` overwrites local edits, so run it from a clean tree and `git diff` afterward.

## Useful variants

```sh
copier update --defaults --data key="new"   # change exactly one answer
copier update --skip-answered               # -A, only ask never-answered questions
copier update --vcs-ref=v2.1.0              # pin an exact tag
copier update --vcs-ref=:current:           # re-answer, do not change version
copier check-update --quiet                 # exit 2 if a newer version exists
```
