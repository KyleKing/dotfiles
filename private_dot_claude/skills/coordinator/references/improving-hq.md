# Improving HQ

HQ builds, triages, and reviews on its own, so each of its misses is worth more as a fix
to HQ than as one corrected PR.
`[[name]]` is a memory in
`~/.claude/projects/-Users-kyleking-Developer-coverbasedev/memory/name.md`.

## Fix the class

- Name the class before acting: a wrong finding, a missed defect, a stalled run, an
    access blocker, a broken auto-fix.
    Search tk and open hq PRs for the same class before filing another
- One hq PR or one HQ finding per class, citing every instance as evidence.
    "Needs a grant" blockers and builds failing prod DB logins share one root (HQ's
    access) and get one fix
- When HQ's own loop should have caught it, fix the loop [[fix-the-autofixer]].
    Escalation and merge rules stay as they are: [[hq-escalations-human-choice]],
    [[no-merge-barriers]]
- Benchmark HQ's reviews against what people later caught on the same PRs
    [[hq-review-exceed-humans]], [[approval-is-not-no-findings]]

## Offload, then critique what comes back

- Codegen: delegate a Linear issue naming the repo, the defect, and the invariant, or use
    "Send a spec".
    Good fits are review follow-ups, doc drift, test gaps, and a fix with a clear alarm
    behind it.
    Security, IAM, and design calls stay local or go to Kyle
- Triage: send a firing alarm to HQ triage first and compare its answer with the logs
- Before filing, read the owning package's `AGENTS.md` and the ticket for a rule that
    makes the gap intentional, and slice a mined report's examples by the merge date of
    the rule it blames
- Critique each offload when it lands: cause proven with evidence, simplest fix, review
    answered, time and cost, what it skipped

## Grade the tickets HQ files

HQ files Linear tickets from post-deploy QA, alarm triage, and security sweeps.
Each one gets a local investigation that does not start from HQ's conclusion, then a
grade against what the investigation found:

- Real or false positive, and if false, which signal fooled it (a flaky locator, a test
    identity missing a grant, a check that fires on zero counts)
- Precise: names the failing check, URL, trace, and first bad deploy, and links them
- Readable: a person who never saw the run knows what broke and what to do in one read
- Owned: routed to the person whose change or area it is, with the reason

Record the grade in the day's review-quality note, and send each repeated miss to the hq
code that files the ticket (filing threshold, dedupe, template, owner rules) as one fix
per class.

## Review HQ's PRs adversarially

An approval, green CI, or plausible summary settles nothing.
Push back on premise (does the evidence prove the problem), design (simpler shape,
existing reference, smaller scope), and implementation (pagination, 5xx, empty results,
permissions, concurrency, stale heads, tests that assert nothing).

## Where notes go

Offload critiques and review-quality notes (incorrect findings, misses, how images and
text present, a concrete prompt or check change) go in the day's
`ai-output/<YYYY-MM-DD>-attended-run.md` with direct links, and each action item becomes
a tk item under its milestone.
