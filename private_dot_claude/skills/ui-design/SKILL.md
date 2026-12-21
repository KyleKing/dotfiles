---
name: ui-design
description: Lay out, compare, and review web pages and terminal UIs so the eye follows one path to one focal point. Use when designing, reviewing, or fixing any UI (page, dashboard, form, TUI, text chart), choosing between layouts, grading a screen on the rubric, removing the tells that make a screen or its copy look AI-generated, or building shared components and their empty, loading, error, and overflow states.
---

# UI design: where the eye goes

A page works when a reader who has never seen it knows, in two seconds, what it is for,
what needs them, and what to press, and can read it along one path without doubling
back.
Everything else is context and recedes.

This file covers the common case. One hop away:

- [explore.md](explore.md): sketch three to five layouts, grade them, and combine the
    best.
    Read it for a new page, a redesign, or a layout people disagree on
- [rubric.md](rubric.md): the 18 graded questions, anchored on real triage bugs, which
    ones need a click or a live page, and how to calibrate them.
    Read it whenever you
    score a screen or compare variants
- [components.md](components.md): when to extract a part, tokens, variants, and one part
    rendering every state.
    Read it before writing a component or any page-local style
- [deslop.md](deslop.md): the defaults that make a screen read as generated, and the
    copy rules that replace them.
    Read it when a screen "looks AI-made", before sharing
    mocks, and when writing product copy
- [tables.md](tables.md): table width, column priority, and folding.
    Read it before building or reviewing any table or list with columns
- [reference.md](reference.md): the vocabulary, page shapes for tools (including guided
    flows and match-and-confirm), and the detail rules for numbers, evidence, charts,
    and feeds
- [sources.md](sources.md): the citations

The rules here hold in any medium. What a medium adds lives one hop away, and each file
names its sizes, its visual tells, and its keyboard rules:

- [web.md](web.md): widths, hover, panes and Esc, the load budget, auditing a live
    page, screen readers, and HTML mocks for review
- [tui.md](tui.md): the cell grid, text charts, glyphs, and keys

A repo's own design doc wins where it speaks: hq's `DESIGN.md`, and irm's `ui-design`,
`design-review`, and `unslop` skills with `dashboard/AGENTS.md` → Disclosure and
Density.
For a review report's shape, use the `design-review` skill.

## Diagnose a screenshot first

Write these answers down before touching code.

1. Squint until the text blurs. If three or more things stay equally dark, the page has
    no focal point
1. Trace the reading path from the first thing read to the action, and from each label
    to its value.
    Count the reversals and the jumps across a wide gap.
    Each one is a zig-zag
1. Name the one thing the page wants the reader to do.
    "It depends on the row" means the page is a list and the row needs the focal point
1. Split action from context.
    Action is a question, an input, a choice, a button.
    Context helps decide.
    Interleaved, the reader scrolls to find the input
1. Push the states: none, one, and many records, the longest real value, a missing
    value, a failure, and the narrowest supported size.
    Most triage bugs live here, not
    in the happy path
1. Count the repeats. A string, icon, or button on every row, or a box at every level,
    is a default nobody chose ([deslop.md](deslop.md))

The result is one sentence: "the focal point is X, the path runs from X to Y, the
action zone is Z, everything else is context".
Build to that sentence.
When a person says a screen reads badly but can't say why, name the failing step and
show two layouts as mocks instead of asking them to explain.

## One reading path

The eye travels one way through a task. Every zig-zag costs a fixation and a moment of
"where was I".

- Labels share one column and values share the next, at the same position on every row.
    A value floated to the far side of a wide row, or a column that moves per row, makes
    the eye cross the gap and hunt
- Put a label above its value, or keep the pair in a two-column grid with a fixed label
    width.
    Never label left and value right across a full-width row
- Reserve the slot of anything optional (a badge, an icon, a count), so a row without it
    doesn't shift the rest
- Text comes before graphics on a line: labels in fixed columns, then the chart in the
    width left over
- A table is as wide as its columns need.
    The title column is sized to its longest title (up to 45ch), and a row's values sit
    right after it, never across an empty field
- Don't alternate sides between sections. Align images and blocks with their text
- Share edges. Count the distinct left edges in the main column.
    More than a few is
    drift
- The path ends at the action: the primary button sits where reading ends, on the
    inputs' edge
- Order follows the job. What the reader decides on comes first in the row and the page

## The rules

Weight

- Decide which element wins before styling any.
    One focal point per screen
- Hierarchy comes from weight and color before size: two weights, three text colors,
    three sizes plus mono
- Quiet the metadata rather than enlarge the title
- An answer line's color follows its verdict against the baseline, never the mere
    presence of a failure.
    Two failures under a target of five read as on track
- One accent, spent on what waits on the reader.
    Finished items recede.
    A state color always comes with a word or a shape
- One primary button per screen, and destructive is never primary.
    A button repeated on every row is secondary or appears on hover

Spacing and lines

- Space inside a group is smaller than space between groups, and every gap comes from
    the spacing scale
- Group with spacing first, a background tint second, a border last
- Sections of one story share one surface and split with dividers.
    A box is for something separately actionable
- Nothing touches or overlaps at any supported size

Content

- The first screen states the answer in one line, before any chart or table
- Show each fact once, nearest the decision it informs
- The first two words of a row or heading carry its meaning
- Never show internals: ids, enum keys, JSON, markup source, `None`.
    Name a thing by its title, with the id muted beside it, copyable and linked
- Write each string for this reader. A label on every row, an empty value printed as
    content, and a noun taken from the data model are generated, not written
- Name who acts, including an AI, and say what still needs a person.
    Buttons are a verb and its object
- A number needs a reference (a target, baseline, trend, or denominator) and a link
- One target gets one label on every page.
    "Open the alarm" never becomes "Open the
    incident" elsewhere
- A "new since you last looked" marker clears when the reader has seen the items, per
    person and across devices, never on page load
- Two surfaces that report one state (a banner and a page) read it from one source and
    count what is still open
- A caption, tile, or answer counts the rows it sits on.
    "64 of 64 deploys succeeded" above three Cancelled rows is a second source

Conditional states

- One part renders every state in its own footprint: empty, loading, error, partial,
    overflow, long text, missing data.
    components.md has the table
- Empty says what would fill it, failed never looks like success, and waiting says what
    it waits on
- A terminal status splits by outcome: a run that finished without passing its checks
    never reads "Done" beside a check mark
- A liveness word ("Receiving", "Healthy") holds only inside its expected interval.
    Past it the word turns stale, and the page answer can't read healthy (a webhook silent
    for 428 h under "Everything is healthy.")
- A clamp never hides a number's reference.
    Put the target, baseline, or denominator before the clamp point or outside the
    caption
- Long text clamps by lines with the full value on hover and copy.
    Overflow says "Showing N of M" and never cuts silently

Flow, clicks, and interaction

- Count the actions in the main story from arrival to done.
    Re-selecting a record, a tab inside a tab, and a link that drops typed input are
    clicks the design owes
- An action on one record sits on that record, and a decision lands on the next item
- A nav entry stays inside the app or is marked as a link out, and its label, URL,
    heading, and tab title agree.
    A 404 never borrows a sibling page's crumb or title
- Every pane is one part: one Esc closes it and returns focus to its opener, and opening
    it never scrolls the page
- One control per action, and an element opens the same place everywhere.
    Moving between items has visible Previous, Next, and Close controls with their keys
    beside them, since a key hint alone is not a control
- Interactive things look interactive at rest, and their hit area covers what looks
    pressable.
    Nothing task-critical lives only in a tooltip
- A press answers within 100 ms, or shows progress.
    A page or pane shows its answer within 1 s, and no page asks for a reload.
    Nothing moves that the reader
    didn't move.
    Motion lasts 100 to 300 ms, shows where a thing came from, and stops when the reader
    asks for reduced motion

## Explore, grade, combine

For a new page, a redesign, or a disputed layout, don't build the first idea.
explore.md has the full process:

1. Frame the job, the user, how often they come, and the flow, with real data (or
    prod's real sizes) for every state
1. Sketch three to five variants, at least one basic and at least one novel, each with
    the source of its idea
1. Grade each on rubric.md with a grader who didn't draw it
1. Combine: first check whether each winner is best at a different stage of the visit,
    then merge the strongest traits
1. Re-grade the combination. It must match or beat each parent where it borrowed
1. Record the scores, the recipe, and why each loser lost, in the PR or the artifact

For a fix to one screen, grade the before and after on the questions the fix touches.

## Components

Compose the repo's kit, and write no page-local CSS, inline style, or literal color.
Tokens over literals, variants over copies, and every state rendered by the part itself.
components.md says when to extract.

## Before it ships

Run at the widest and narrowest supported sizes, in both themes, and finish the
medium's own checks in web.md or tui.md.

- [ ] Squint test: one focal point
- [ ] Reading path traced, with no reversals, and labels and values in fixed columns
- [ ] The action zone sits at the top of the opened pane, input and buttons together
- [ ] Accent only on what needs action, and every state color paired with a word
- [ ] Every border answered "spacing couldn't do this"
- [ ] None, one, many, longest, missing, loading, and failed each rendered and read
- [ ] No ids, keys, JSON, or markup source on screen
- [ ] Every number has a reference and a link, and every id deep-links
- [ ] Nothing overlaps, clips, or scrolls sideways at the narrowest size, and the
    resize was confirmed by `innerWidth`
- [ ] Each table's title-to-value gap measured, and no column split evenly
- [ ] Load timed: first useful paint, each pane's main read, and no repeated reads
- [ ] deslop.md's sweep done: no repeated labels, empty values, or box at every level
- [ ] Keyboard path walked, and every repeated control names its object
- [ ] Main story's click count written down
- [ ] No rubric question scores 1
