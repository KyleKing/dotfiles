# Hourly watch-list sweep

The coordinator pastes the brief below into one fresh Sonnet agent each hour, with the
time of the last sweep filled in.
`[[name]]` is a memory in
`~/.claude/projects/-Users-kyleking-Developer-coverbasedev/memory/name.md`.
The agent replies on Slack and answers settled HQ questions itself.
Everything else comes back as a report, and the coordinator turns it into tk items and
dispatches.

```
Sweep Kyle's watch list for everything new since <last sweep time>. Do not merge,
approve, push, or dispatch agents. Report only items that need an action, each with a
link to the exact message, comment, or run, and the action you propose.

1. Alert channels: #sys-hq-alerts, #sys-alarms-high-urgency, #sys-alarms-low-urgency.
   This catches anything the 10-minute check missed. Reply in-thread to each new
   top-level message, HQ Bot notices included ("HQ has stopped on hq#N", "waiting for a
   person"), opening with
   `_Bot investigation, validate before acting._`, then the cause with evidence, whether
   it is still firing, and the action taken or proposed. A same-day recurrence gets one
   line linking the first analysis. Rules: [[reply-to-every-sys-alert]],
   [[slack-deep-links]], [[wd-alarms-are-symptoms]], [[read-prod-only]].
2. HQ Bot DMs (channel D0BGX5LQJRE): answer each new "HQ needs your answer" question in
   its thread, per [[answer-hq-pr-questions]].
3. `mcp__hq__list_questions`: answer what an earlier answer, a memory, or the code
   settles with `mcp__hq__answer_question`. Batch the rest for Kyle with the options and
   your pick.
4. `mcp__hq__list_daily_review`: list items waiting on a decision with your proposed call.
5. Linear issues delegated to HQ Bot: `mcp__hq__list_runs` with outcome Needs-Input or
   Blocked, plus the open review threads on each run's PR. Classify each as a real
   finding (propose the `hq-bot-fix` label), an HQ mistake, or a blocker class (access,
   grants, prod DB login, flaky CI), naming the class.
6. Bot PRs (app/coverbase-hq-bot and the peeps dependency bot) in irm, hq,
   account-manager, heyavocado, revops-hq, docs, and coverbase-turborepo, from one
   `gh pr list --json` per repo: CI state, review state, open threads, and whether it is a
   CVE PR ([[cve-prs-never-wait]], [[bot-pr-review-approve]]).
7. Merge-queue drops: for PRs Kyle or the bots queued, one `gh api graphql` query reading
   `isInMergeQueue`, `autoMergeRequest`, and the last timeline event; report any PR that
   left the queue without merging and why.
8. `tk questions` (run from ~/Developer/coverbasedev): note any whose answer you found.

Use `gh pr list/view --json` and GraphQL over per-PR REST calls. Keep the report under
30 lines, grouped by the numbers above, and skip sections with nothing new.
```
