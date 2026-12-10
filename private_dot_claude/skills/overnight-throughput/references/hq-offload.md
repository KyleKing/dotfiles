# Offloading to HQ and critiquing what comes back (Coverbase repos)

HQ builds and triages on its own, so hand it work that is well specified and low risk,
and spend local agents on what it cannot do.

- Codegen: delegate a Linear issue that names the repo and states the defect and the
    invariant, or use "Send a spec" (`send_spec`).
    Delegating is the go-ahead and starts a build.
    Good fits are small follow-ups from a review's unchecked boxes, doc drift, test gaps,
    and a fix with a clear alarm or log line behind it.
    Security, IAM, and design calls stay local or go to the user
- Triage: send a firing alarm or a vague error to HQ triage (on-call page) before
    investigating by hand, and compare its answer with your own read of the logs
- Before filing a gap or an offload, read the owning package's `AGENTS.md` and the
    ticket for a rule that makes it intentional, and prove the premise (a log line, a run
    page).
    An unproven premise is a question for the user, never a ticket for HQ
- Mined outcomes mix findings from before and after fixes shipped.
    Before building from a mined report, slice its examples by the merge date of the rule
    it blames, and check `main` for the check it asks for (a third of one report's build
    items already existed)
- Critique every offload when it lands: was the cause proven with evidence, is the PR the
    simplest fix, did it answer its own review, what did it cost in time and money, and
    what did it get wrong or skip.
    Review its PR like any unfamiliar PR
- Record each offload in `ai-output/<YYYY-MM-DD>-wd-offload-actions.md`: the ticket or
    spec link, the PR or triage page link, the critique, and action items as `- [ ]`
    lines that each link the exact comment, diff line, run page, or ticket they come from.
    Action items become the next offload or local task

## Recording HQ review quality

After each HQ review, add one entry per PR to
`ai-output/<YYYY-MM-DD>-wd-review-quality.md` in the orchestrating directory, with
direct
links to the review, the finding, the diff line, and any screenshot or recording:

- findings that were incorrect, and why
- defects HQ missed that a person or agent later found
- how the review presents images and text: does the screenshot show the claim, is the
    annotation readable, is the summary scannable, is the evidence linked or only
    described
- a concrete change to the reviewer prompt, checks, or presentation
