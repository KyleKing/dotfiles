# Repo profile and lanes (pass 0)

## Repo profile

Read the repo's `AGENTS.md`/`CLAUDE.md` and list its project skills (`.claude/skills/`,
`.agents/skills/`, or wherever the repo keeps them).
Record each by what it does rather than by name:

- the PR-writeup path: a repo script or skill that owns the PR summary, or
    `~/.config/my_config/ai-gh-pr.py` when there is none
- skills for ordered artifacts a base merge invalidates (database migrations, changelog
    fragments, numbered fixtures)
- the targeted-test command and the pre-push check skill, if any
- commands the repo forbids (for example raw `gh pr comment`) and its branch rules
- which targeted-test commands need Docker, and which checkouts already run a stack
    (`docker ps`), since a hot stack is the cheapest place to test
- per-checkout env the Docker targets depend on (`COMPOSE_ID` from `mise.local.toml`, for
    instance) and how a non-interactive shell gets it (`mise exec --`), because worker
    shells do not load it

## Lanes

Assign each unit to one directory and keep it there for every pass, so the checkout
stays warm.
A PR is a Docker PR when its targeted tests need Docker (judge from
`gh pr diff --name-only`).
Queue every Docker PR sequentially in at most two Docker directories, hot stacks first,
so at most two stacks ever run, and give every other directory the rest.
Workers run Docker only to reproduce a CI failure, so a Docker queue is usually idle and
a longer one is an accepted cost.
A stack stays in one directory, except that its Docker PRs may move to a Docker
directory, still starting only after the PR below has pushed.
With more units than directories, queue them, balancing PR count per directory.
