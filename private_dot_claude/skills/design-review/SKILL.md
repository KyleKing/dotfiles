---
name: design-review
description: Review the rendered screens of a change or a page for design, beyond the diff, and return a classified report. Use when asked for a design review, UX critique, or visual QA of a web UI.
---

# Design review

Review what a user sees, the way a product designer does, and hand back a report for
whoever acts on it.
It posts and fixes nothing.
A repo's own `design-review` skill or `DESIGN.md` replaces this one: follow it and use
this
only for what it leaves out.

## 1. Find the surfaces and get the screens

List every changed template, component, story, and string file, and map each to the
route
or story that renders it.
With no diff, start from the page and mark every finding `pre-existing`.
Add one or two sibling pages with the same job, since consistency findings come from
comparing them.
Read the PR body and ticket for the job the change claims to do, and any posted design
direction: a diff that contradicts it is a finding even when the screen looks fine.
Review both states of anything gated (a flag, a role), and label findings with the
state.

Use the cheapest source that shows every state (screenshots on the PR, a preview, the
local
app, Storybook) and record which one each finding came from.
Drive each surface through none, one, several, and a mix of records, the longest real
value, a missing value, and a failure partway through, at desktop width and at 390 px.
Read every screenshot before judging it.
When no source works, review from the code, say so in the header, and list the questions
that need pixels as not reviewed.
Never route around a login.

## 2. Review

1. Walk one realistic record through the change as the role it serves.
    A tidy screen that sends the user to the wrong place next is a finding
1. Run the `ui-design` skill's diagnosis and pre-ship checklist
1. Check what blocks: a finding blocks only when the screen misleads the user or loses
    their work.
    That means a state with no owner when the surface holds several objects, a layout for
    several that drops what the layout for one shows, more than one status or a status
    that hides whether the user must act, an empty or failed result that looks like
    success, waiting with no cause or end, input lost on leaving a modal or page, and copy
    that promises what does not run today
1. Read every string together, toasts, empty states, and errors included, with the
    `writing-voice` hollow-prose signs
1. Read the code for what a screenshot hides: a string built from fragments, an id or enum
    shown raw, an icon-only control with no accessible name

Before proposing to remove a line, border, or icon, find what it does in the code.

## 3. Classify and report

Each finding gives where (route, component, state, screenshot), what (the failure as the
user meets it, then the change), severity (`blocking` or `suggestion`), relation to the
diff (`introduced`, `exposed`, or `pre-existing`), and disposition (`this PR`,
`stacked PR`, `ticket`, `design decision`, or `drop`).
Findings with one cause become one finding that names every place.

Open the report with "These findings are not limited to the diff, so whoever acts on it
decides what is in scope."
Then the sources and any that failed, blocking findings most harmful first, suggestions
by
disposition, dropped findings with reasons, open questions, and what read clean.
Write each `ticket` finding so it pastes as an issue naming one problem on one surface.
