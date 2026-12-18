---
name: goals-prep
description: Prepare Kyle to run or attend Coverbase's weekly goals meetings (Monday Standup + Focus Allocation, Friday Team Retro) from Kao's point of view. Grades each engineer's Monday goals with evidence, reviews the on-call week, drafts private DMs for anything critical, and renders one artifact page per person plus a team summary. Use when asked to prep goals, the retro, focus allocation, or to check whether someone (or Kyle) is on track this week.
---

# Goals prep

Accountability comes first: what did each person commit to Monday, what is the evidence
it happened, and what should next week's goal look like.
Kyle's own page is graded hardest.

## Inputs

Scope is one person, a group (`product`, `fde`), or everyone.
The week runs from the Monday standup to today.
Run data lives in `~/.local/share/goals-prep/<YYYY-MM-DD>/` (one dir per run, kept for
week-over-week comparison).

## Steps

1. Find the meeting and the goals source. Monday goals are spoken in "Standup + Focus
    Allocation" (Grain, recorded by Clarence) and Kao screen-shares Notion "Kao Updates"
    plus Linear project updates.
    Friday is "Team Retro". Read the Slack thread that asked Kyle to run it, if any.
1. Dispatch five Sonnet subagents in parallel, each writing one JSON file to the run dir.
    Briefs are in `references/collectors.md`:
    - `meetings.json`: Monday goals from the transcript, last Friday's carryover, every action
        item from every internal meeting in the window by assignee, mid-week slips, and how past
        retros were run
    - `oncall.json`: primary and secondary from incident.io, every ask in #on-call/#eng with
        response and resolution minutes, pages, reviews, log, verdicts against the On-call page
        expectations
    - `people.json`: role and title, Linear project updates, completed, in-progress, and
        overdue issues, and the Slack messages that matter
    - `fde.json`: per FDE, this week against their 3-week average (Pylon opened, closed, first
        response, waiting on us; Linear completions; customer calls; go-lives and slips), plus a
        confirmed answer to any customer promise they made
    - `research.md`: only on the first run or when the format changes
1. Run `scripts/gh_activity.py --since <monday> --out <run>/github.json <logins...>` for
    merged/open PRs, reviews given, review latency, and reviews owed (GraphQL, so it does
    not touch the REST budget).
1. Chase every `unknown` before writing anything.
    A goal stays `unknown` only after searching its ticket ID, synonyms of its wording (the
    fixed IP shipped as a "Lightsail proxy"), the Linear project's tickets, open and draft
    PRs, and prod (read-only SQL or the HQ tools) when the goal is a number.
    Dispatch one Sonnet subagent for the leftovers if there are many, and record the
    searches in the evidence.
    Also write `resolved.json` with team PR backlog stats (open, ready, older than 7 and 14
    days, top stale authors, change since last week).
1. Before proposing any topic, check Kyle's DMs with Kao (D09EN61S49J) and his recent 1:1s.
    A topic Kyle already raised is a follow-up, never a new idea.
    Check what a tool can answer (incident.io, Linear, prod) before asking Kyle.
1. Write `<run>/analysis.json` by hand (schema below).
    Grade each goal `done`, `partial`, `missed`, or `unknown`, cite a link.
    List every goal the person set; aggregate related ones if needed, but never cap.
1. Run `scripts/render.py <run>`, copy `index.html` to the scratchpad, and create or update
    the artifact with `publish_files`.
1. Score the result against `references/rubric.md`.
    Anything under 4 gets one fix pass. Report scores to Kyle with the reasons.
1. Create each DM as an unsent Slack draft (`slack_send_message_draft`, channel = user id).
    Never send. Anything going to Kao is a draft Kyle rewrites in his own words.

## Monday mode

Monday prep projects the week instead of grading it.
For each person, including Kyle:

- Read last week's goals and grades, and the goals from the two weeks before.
    A goal that reappears reworded is reshuffled: say how many weeks it has carried and ask
    what changes this week to break the pattern (a smaller scope, a named blocker, a
    different owner, or dropping it).
- Tie each proposed goal to the initiative it moves (Linear initiative or project, the
    Notion roadmap) and to net forward progress, not activity.
- Where Linear has thin or stale updates, summarize what Linear does and does not hold for
    that person so the gap is visible.
- Suggest a gradeable shape for each goal: one owner, an outcome, a number or demo, a day.

## Kyle's next goals

Every run (Wednesday or Friday) drafts Kyle's goals for the next Linear project update
on Product Reliability 2026, as suggestions he rewrites himself:

- Start from the "Roadmap Kyle" Notion page (weeks table: focus, committed outcome) and
    his latest project update (`get_status_updates` type=project user=me).
    Grade each current goal first with the same evidence bar as everyone else.
- Count the days he actually works that week (leave, holidays, one-meeting days) from
    memory and the calendar, and size the goals to those days.
    Fewer goals than last week when three or more slipped.
- Carry a slipped goal forward only with a smaller scope or an explicit move to a later
    roadmap week.
    Name what gets dropped.
- Include his open PR count by repo when a leave or freeze is coming, and who covers HQ
    and the on-call metrics while he is out.
- Shape: numbered goal, a short name, a colon, one plain sentence on the problem with its
    number and cause, then one nested "By <day>:" item listing deliverables with commas.
    First person, informal, credit by name. No asks for Kao.
- Wednesday runs add a progress line per goal (on track, at risk with the reason) instead
    of a new draft.
- Put the draft in `draft_goals` on Kyle's page, plus a short "restart" list for the first
    week back when a leave is coming.

## Judgment rules

- Role sets the question, Linear sets the grade.
    Product engineers are graded on goals, and one without goals is flagged.
    FDEs without goals are not a finding: they get a check-in whose ask comes from what
    stands out against their own usual (queue growth, a slipped go-live, a customer promise)
    and one blocker.
    Anyone with Linear project goals (Gage) is graded on them and credited for work past
    their role.
- On-call is graded on the primary's page (marked "(P)"), not as a separate person.
    The secondary gets a line in their role note.
- The meeting runs per person on the meeting clock at https://kyleking.me/meeting-tools/
    (roster in its localStorage), which the artifact links to.
    Team themes stay to three or four one-liners, and anything bigger goes to the parking
    lot.
- A DM asks only what tools cannot answer, or nudges something the person may have
    forgotten or deferred so they can ship it before the meeting (an approved PR not merged,
    a customer promise).
    Never DM a question you could answer yourself, and skip a DM Kyle already sent.
- Never criticize in public. Goal rewrites and anything that reads as correction are
    per-person private drafts on that person's page, never a group post.
- Critical or surprising items go in a DM before the meeting.
    Praise goes in the room, by name and specific.
    A DM asks or warns; it never scolds.
- Anticipate Kao: goals the person controls, a number, why it slipped, simplification over
    building more, customer impact.
    Do not put words in his mouth.
- Volume (PRs, issues closed) is context, never a grade.
    Kyle's agent-driven PR count especially.
- People leaving or away: list their open PRs, tickets, and action items with no new
    owner.
    Treat a departing engineer like everyone else.
- Timebox the meeting to its slot. Past retros ran 51 minutes on a 25-minute slot because
    of strategy tangents; the agenda carries a parking lot.

## analysis.json

`title`, `meeting {title, when, minutes, wrap_minutes}`,
`summary {before [], themes [], parking_lot [], caveats []}`,
`people [{slug, name, github, slack_id, role, role_kind (product_eng | leadership | fde), role_note, oncall (primary | secondary), absent, summary_note, ask, praise, goals [{goal, grade, evidence, links [{label, url}]}], oncall_goals [], rewrite {original, better}, kao_lens [], open_items [], followups [], next_week [], dm {reason, text} | null, handoff (Kyle only), draft_goals {markdown, restart []} (Kyle only), sources []}]`.
Order people in speaking order, facilitator first.
Mark `absent` people so Kyle can toggle them off in the clock.
Meeting action items are pulled into each page by the renderer from `meetings.json`.

## Gaps

- No Linear, incident.io, or Slack API token in the keychain (`tlr-*` services), so those
    sources go through MCP subagents.
    Adding `tlr-linear` would let a script prefilter Linear.
- Grain has no recordings for mid-week standups, so mid-week progress comes from Slack,
    Linear, and GitHub.
