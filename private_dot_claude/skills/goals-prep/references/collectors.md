# Collector briefs

Fill `<RUN>` (run dir), `<MON>` (Monday of the week), `<PREV_FRI>`, and `<TODAY>`.
Each brief ends with: read-only, write the JSON file, strings under 300 chars, every
claim linked, report a 10-line summary.
Load MCP schemas with ToolSearch first.

## meetings.json

Grain (list_meetings, fetch_meeting_transcript, fetch_meeting_action_items,
search_in_transcripts) and Granola (search_meetings, get_meetings, search_transcripts).
Find the Monday "Standup + Focus Allocation", the previous "Team Retro", and every other
internal meeting `<PREV_FRI>`..`<TODAY>` (handoffs, on-call, 1:1s).

1. Each person's Monday goals from the transcript, close to their words, with
    `recording_url?t=<ms>`.
    Note who stated none
1. Commitments from last Friday's retro that land this week
1. Every action item from every internal meeting in the window, by assignee, with due date
    and link.
    Grain never updates status, so mark done only from later evidence
1. Mid-week progress, blockers, slips, asks
1. Only when asked: how past retros were run (speaker order, time per person, questions
    that produced accountability, what derailed)

Keys: `meetings`, `goals [{person, goal, said_on, source_url, measurable, target}]`,
`carryover`, `action_items [{person, text, due, meeting, url, status_evidence}]`,
`midweek [{person, date, kind, summary, source_url}]`, `retro_format`.

## oncall.json

incident.io (read skill "on-call" first; schedule `<oncall-schedule-id>`, overrides,
escalations), Slack on-call and eng channels, Notion On-call page and that week's log
page, Linear On Call and alarm issues, `gh search prs --reviewed-by`.
Window: previous Friday handoff to now. Judge each on-call person against the written
expectations.

Keys: `schedule [{role, person, from, to, source_url}]`,
`requests [{asked_at, url, asker, summary, first_response_by, first_response_minutes, resolved_by, resolved_minutes, status}]`,
`pages`, `reviews_given`, `log_kept`,
`expectations_met [{person, expectation, verdict, evidence_url, note}]`, `notes`.

## people.json

For each roster member: Slack id and title (slack_search_users,
slack_read_user_profile), role (product_eng, fde, cs, gtm, leadership) with the raw
title, cross-functional note, Linear project updates they wrote since the previous
Monday, issues completed this week, in progress, past due, and the Slack messages that
matter (wins, blockers, asks waiting on someone, concerns, handoffs, goal changes).

Keys:
`people [{name, email, slack_id, github, linear_user, title, title_source, role, cross_functional_note, project_updates, completed, in_progress, overdue [{id, title, url, due}], slack [{date, kind, summary, url}]}]`,
`caveats`.

## research.md

First run only. Practices for a 25-minute accountability meeting: commitment review,
gradeable goals, facilitation and private critical feedback, people without goals,
on-call review, the facilitator held to the same bar.
15 to 25 sourced bullets plus five lines on applying them.

## fde.json

For each FDE: `this_week` and `baseline_weekly_avg` (the 3 weeks before) with
`golives_active`, `golive_slips`, `support_opened`, `support_closed` (exclude bulk-close
timestamps), `support_median_first_response_h`, `linear_completed`, `customer_meetings`.
Also `notable [{summary, url}]` (go-live progress and overdue tasks from HQ `go_lives`,
tickets waiting on us longer than 5 days, past-due Linear items, customer promises from
Granola or Grain calls), `likely_blocker {summary, url}`, and
`confirmed_facts [{question, answer, url}]` for any promise or milestone the brief
names.
Top-level `caveats []` says how Pylon tickets were mapped to people.
Read-only.

## resolved.json

Given the goals still `unknown` after the first collectors, search each by ticket ID,
synonyms, Linear project tickets, open and draft PRs, and read-only prod SQL for numeric
goals.
Return `goals [{person, goal, grade, evidence, links, searches []}]` and
`pr_backlog {repo: {open, draft, ready, older_7d, older_14d, last_week_open}, stale_authors {login: n}}`.
Read-only.
