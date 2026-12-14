---
name: decision-retro
description: Find decisions in merged PRs that were later changed, work out why, judge whether the question tool was used well, and turn both into guidance for getting it right the first time. Builds on slop-strata history output and Claude Code transcripts. Use when asked why work gets redone, whether questions to Kyle are effective, for a retro on a long session or a window of merged PRs, or before rewriting skills from experience.
argument-hint: <repo dir> [window, default "30 days ago"] [session id or transcript dir]
---

# Decision retro

slop-strata measures where code was rewritten.
This skill reads why, and whether a
better question or rule up front would have avoided it.
It is read-only until the last step, and its output is a report plus proposed edits to
skills, memory, or repo docs.

## 1. Find the reversed decisions

Score every merge in the window for what became of the lines it added:

```bash
cd <repo>
git log --first-parent --since "<window>" --format='%H^ %H' origin/<trunk> > <scratchpad>/pairs.txt
slop-strata change --json --pairs <scratchpad>/pairs.txt --aftermath 30 > <scratchpad>/aftermath.jsonl
```

Each line's `result.aftermath` has `lines_added`, `killed` (rewritten within 30 days),
`killed_7d`, `follow_up_fix`, and `reworked_by` (each later commit's sha, subject,
intent kind, revert flag, `days_after`, lines killed).
Moved lines don't count. `window_complete: false` means the counts can still grow.
Rank by killed share, with `follow_up_fix` or a revert first.

For repo-wide context, `slop-strata history --json --since "<window>"` adds
`oscillation.top` (functions that kept flipping), per-directory `rework` and `readd`,
and
`lineage.deaths_30d` by age and by who rewrote whose code.
Same-day deaths (`age_le_1d`) are mostly a PR's own iteration.
`slop-strata --explain <field>` defines anything.
Take the top 10 to 20; depth beats coverage.

## 2. Tie each one to the PRs that decided and undid it

Map the merge and each `reworked_by` sha to its PR (squash subjects end in `(#N)`; else
`gh pr list --search <sha> --state merged`).
slop-strata has no old line numbers or GitHub links, so pull the overlapping hunks with
`git log -L` or `git diff <merge> <rework>` for the evidence links.
It also misses follow-ups that cite an earlier PR without touching its lines; search PR
bodies for `#<n>` to catch those.
Skip pure refactors and renames: a reversal changes behavior, a default, a gate, or a
contract.

## 3. Classify why it changed

Read the evidence, not the diff alone: both PRs' bodies and AI Summaries, their review
threads (`ai-cr-review.py status --pr <n>`, human comments especially), the follow-up's
commit messages, and any linked ticket or Slack thread.
Give each reversal one primary cause, with the link that proves it:

| Cause                 | Sign                                                                |
| --------------------- | ------------------------------------------------------------------- |
| unasked question      | the follow-up cites a preference or decision nobody asked for       |
| unverified premise    | the first PR fixed a problem that was not real or not the cause     |
| taste or convention   | a reviewer or Kyle restated a rule the repo or memory already holds |
| technical correctness | a bug, race, or missed case a test or review then caught            |
| scope                 | the first PR did too much or too little for the ask                 |
| context changed       | new facts after merge, a legitimate change and not a miss           |

"context changed" is not a miss; report it separately so it does not inflate the rest.

## 4. Judge the question tool

Export the sessions that produced those PRs:

```bash
uv run ~/.claude/skills/verify-session/export_user_messages.py <session> -o <scratchpad>/requests.md
```

For each AskUserQuestion, record whether the answer was the recommended option
unchanged, a different option, an option plus text, or free text, and whether text added
scope.
Multi-select answers arrive comma-joined (sometimes as a JSON list), and a rejected call
leaves no answer.
Baseline across 65 coverbasedev transcripts (1,718 questions, measured 2026-12-13):
32% recommended unchanged, 23% another option, 7% option plus text, 37% free text.
Then mark:

- low-value questions: the answer was the recommended option and the facts were
    checkable, so the agent should have decided and recorded it
- unverified-premise questions: the question rested on a fact that was wrong
- missed questions: reversals from step 3 caused by an unasked question, with the
    question that should have been asked and when
- dropped answers: free-text asks with no later commit, ticket, or board entry

## 5. Write it up and propose the fixes

Write `ai-output/<date>-decision-retro.md` in the working directory: a one-paragraph
lead, a table of reversals (decision, PRs, cause, evidence link), the question-tool
tallies, and then the guidance.

Guidance is short and general, each item tied to two or more reversals:

- questions to ask up front, phrased as the agent would ask them, with the trigger that
    should prompt each
- taste rules that recurred, pointing at where each already lives or should live
- correctness checks that would have caught the technical misses

For each item, name the one place it belongs (a skill, a memory file, a repo
`AGENTS.md`, a lint rule) and draft the edit.
Grep first so a rule lands where its siblings live rather than as a new copy.
Show the drafts to Kyle before applying anything outside `ai-output/`.

## Bars

- Every reversal and every claim links its evidence (PR, thread comment, commit, line)
- A cause with no evidence is "unknown", never a guess
- Fewer, deeper items beat a long list
