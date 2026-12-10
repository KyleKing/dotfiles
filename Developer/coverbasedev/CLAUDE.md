## Coverbase repos

Claude Code loads this file in every checkout under `~/Developer/coverbasedev`, on top
of
`~/.claude/CLAUDE.md`.
Rules that only hold at work live here, so personal projects never see them.

- A repo's own skills and tools win over my personal ones of the same kind (`irm-pr`
    over `ai-gh-pr`, irm's `code-review` over `change-review` for what to look for, irm's
    `unslop` over `writing-voice` for product copy).
    My personal skills still fill the gaps: second-look staging, my review voice, and my
    own prose
- Every PR goes through HQ review, and merging follows the `hq-review-merge` skill
- Never open a GitHub issue (`gh issue create`): work goes to Linear, agent context goes
    on the HQ work item, and a lasting principle goes on Atlas
- A bot dropping context posts on the HQ work item or the Linear ticket it belongs to
- Working in `hq` or `account-manager` with irm's skills: start with
    `claude --add-dir ~/Developer/coverbasedev/irm-1-review`
