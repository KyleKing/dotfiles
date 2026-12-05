---
name: oncall-log
description: Triage a Coverbase alarm, record it in the weekly Notion on-call log, and reply in its Slack thread. Use when asked to investigate an alarm, reply to an alarm thread, or update the on-call log.
---

# On-call log and alarm replies

Load `writing-voice` before drafting either surface.

## Order

1. Read the alarm's thread, its HQ verdicts (`triage_items`, `check`), and this week's log.
1. Measure this firing. An earlier cause is a hypothesis until this window's data matches
    it.
1. Update the log, then reply in Slack with a link to the entry.

Post when asked to reply. Otherwise show the draft.
Reply in the alarm's own thread, and only for the alarm named.
Post only under the alarm bot's message.
A message addressed to a person stays a draft until the user asks for that one.
A fix PR goes in the entry's Next and the reply.

## A red deploy check

A CI smoke or synthetic failure is measured from its runs, following the repo's own
guide
(irm: `post-deploy/smoke/AGENTS.md`, "Triaging a red run").

- Take "recovered" from the check's own result.
    A bot's note or a green workflow is a claim
- Read the earlier fix PRs for the same red, including closed ones, before proposing a fix
- Group by failing step across runs, and list the distinct causes in the entry

## The log

Notion, Engineering > On-call > Weekly On-Call Logs, one page per week, times in CST.
Edit with targeted replacements. A recurrence extends its entry and never gets a second
one.

- Summary: two sentences, covering how the week went and the open risk
- Open work: only important actions that no ticket or PR tracks (customer harm, security,
    outage risk), with an owner or `none`.
    Remove a row once a ticket or PR exists, and prune on every edit.
    Noise and minor follow-ups stay in the entry
- Log entry: `### <day time> · <what happened> · <status>`, in time order, with status
    🟢 Recovered or Fixed, 🟡 Open, ⚪ No action or Blocked
- Entry body: plain-language impact and cause, then `<b>Next:</b>`, then a `Slack:` line
    of `slackMessage://coverbase.slack.com/<channel>/<ts>/<thread ts>` links
- `<toggle>` titled "Technical rollup (agent-written, check before relying on it)" holds
    numbers, ids, queries, and what is not proven

The body must read without the toggle, with no resource ids in it.
Correct any older sentence the new data makes false, including the Summary.

## The Slack reply

One short paragraph. Lead with whether it is a known issue, then link the entry by its
heading anchor (`<page url>#<block id>`, copied from an earlier reply for a recurrence).

- Recurrence: `Same issue as <time>, logged: <link>`
- New cause: `New cause, logged as "<entry title>" (not the <other> issue): <link>`

Add only what this firing changes: the key number, whether anything broke, the likely
cause with "not proven" when it isn't, and the next step or ticket.

A question to a person goes in `#on-call`, names them, links the exact object, and says
what to do under each answer.
