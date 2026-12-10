# Auditing HQ during a pass run (Coverbase repos)

The run audits HQ and lands fixes in idle time between passes.

Pick the model by stakes: Haiku for errands and lookups, Sonnet for lane work, triage,
and ops audits, and Opus (`opus-xhigh`) for judging review quality and design.

Audits are read-only and write to `ai-output/hq-audit/<date>/`.
The coordinator turns ranked findings into PRs on hq (or irm and account-manager where
the fix lives), worked through the same lanes.

Cover:

- review quality: testing evidence, first-round findings, scope, pushback, performance,
    and media that shows nothing
- triage root-cause accuracy and stored memory
- codegen speed and correctness, and how plainly it reports a failed step
- ops errors, throughput caps, and AWS quotas
- moving PR fix-ups to the cloud (the fix label in `hq-review-merge`, or HQ's UI and MCP)
    instead of local lanes

Fold in each worker's `hq_findings`
(`change-review-apply/references/challenging-bot-findings.md`
says what they record).
Treat a PR closed for an unproven premise as an eval case, since HQ should have
recommended the close itself.
Spot-check peers' PRs before auditing them in depth.
