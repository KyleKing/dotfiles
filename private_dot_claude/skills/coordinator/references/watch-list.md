# Hourly watch-list sweep

## Channels

| Signal                                                               | Channel                                                   |
| -------------------------------------------------------------------- | --------------------------------------------------------- |
| prod high urgency                                                    | #sys-alarms-high-urgency `C084R11B9U4`                    |
| prod low urgency                                                     | #sys-alarms-low-urgency `C0B3CE2QMHB`                     |
| stage high urgency                                                   | #nonprod-sys-alarms-high-urgency `C0AHZG49A4D`            |
| stage low urgency                                                    | #nonprod-sys-alarms-low-urgency `C0BKNP0344E`             |
| HQ                                                                   | #sys-hq-alerts `C0BNW1B8SSW`, #sys-hq-flags `C0CA104JLSD` |
| stage Pulumi                                                         | #nonprod-sys-pulumi-activity `C0AJ623VB1V`                |
| HQ Bot DMs                                                           | `D0BGX5LQJRE`                                             |
| HQ Bot user (audits; search by `from:` misses it, read the channels) | `U0BG0R2RVE2`                                             |
| @oncall tag                                                          | search `<!subteam^S0ADY1YSXPU>` across Slack              |

## Hourly brief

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

1. Alert channels: every channel in the table above, prod and stage, high and low
   urgency, plus Slack messages tagging @oncall.
   Report, never reply: the 10-minute pass owns alarm replies, and Kyle asked for fewer
   posts (Dec 18). List only a new ALARM or HQ notice that has no reply and whose cause
   no other thread states, with its evidence. Rules: [[reply-to-every-sys-alert]],
   [[slack-deep-links]], [[wd-alarms-are-symptoms]], [[read-prod-only]].
2. HQ Bot DMs (channel D0BGX5LQJRE): answer each new "HQ needs your answer" question in
   its thread, per [[answer-hq-pr-questions]].
3. HQ questions (`mcp__hq__runs` kind=questions; there is no list_questions tool): answer what an earlier answer, a memory, or the code
   settles with `mcp__hq__answer_question`. Batch the rest for Kyle with the options and
   your pick. List Needs-Input runs for 24h and report any ticket with two or more runs
   as a runaway, with each run's id and time.
4. `mcp__hq__list_daily_review`: list items waiting on a decision with your proposed call.
5. Linear issues delegated to HQ Bot: `mcp__hq__runs` (kind=list) with outcome Needs-Input or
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
8. Linear inbox (`get_notifications` unreadOnly): for each HQ Bot notice (awaiting
   input, finished, draft PR opened, post-deploy QA ticket), say what it needs and
   propose the answer or action. Mark a notice read only once it is acted on or reported.
9. Stage post-deploy: the smoke posts in #nonprod-sys-pulumi-activity (there is no
   smoke_findings tool) for warnings and error shapes on the newest stage deploys, and which ones repeat across deploys.
10. `tk status` open questions (run from ~/Developer/coverbasedev; `tk questions` is gone): note any whose answer you found.

Use `gh pr list/view --json` and GraphQL over per-PR REST calls. Keep the report under
30 lines, grouped by the numbers above, and skip sections with nothing new.
```
