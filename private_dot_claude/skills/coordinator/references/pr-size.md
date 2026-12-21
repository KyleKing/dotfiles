# PR size

Prefer fewer, larger PRs, and split a stack when review gets hard.
The ranges are guides, not gates.
Lines count the diff without lockfiles, generated clients, snapshots, and cassettes.

- Aim for about 500 to 2,000 lines per PR and one or two PRs per lane per day.
    A smaller PR is fine when the change is complete and nothing related is open
- One open PR per HQ subsystem at a time
- A fix under about 300 lines goes onto the open PR for the same subsystem, found by
    listing open PRs that touch the same files (`hq-review-merge/references/pass.md`,
    Judgment).
    When that PR is approved, the fix waits for the lane's next PR, because a push resets
    its review
- Consider a split past about 3,000 lines or 50 files, and split when a PR mixes concerns
    a reviewer judges separately (migration and UI, dependency bump and code fix,
    generated code and logic).
    A split is a `pr-stacking` stack of at most 4, merged as one unit
- A worker that would pass the limit reports a split proposal and pushes the first part
