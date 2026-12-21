# Vocabulary, page shapes, and detail rules

Read this when naming a problem in a review, picking a page shape, or laying out
numbers, evidence, charts, or feeds.
SKILL.md has the rules that decide most pages.

## Vocabulary

Use these words in reviews, because "it looks busy" names nothing and "four focal
points of equal weight" names the fix.

- Visual hierarchy: the order the eye takes in elements, set by contrast, size, weight,
    color, position, and isolation.
    Three sizes at most, two large elements at most
- Focal point: the one element with the most contrast, at the top of the reading order.
    The primary button and the one accented word belong to it
- Scan patterns: the F-pattern is what readers fall back to when the page gives no
    strong cues.
    Layer-cake reads headings only, spotted hunts for a word or number, and commitment
    reads everything.
    A tool page is designed for layer-cake and spotted, so headings and numbers carry
    the meaning alone
- Zig-zag: a layout that sends the eye back and forth (alternating sides, a label far
    from its value, a column that moves per row).
    NN/g found readers scan aligned layouts efficiently and stumble on zig-zag ones
- Gestalt grouping: proximity (near means related, and it beats color and shape),
    similarity (same shape means same kind), common region (one border or background
    means one group), and connectedness (a line or rail joins things)
- Chunking and Miller's law: working memory holds a handful of things.
    A row with seven chips is seven things, and three is the ceiling
- Von Restorff effect: the one element that differs is remembered, so an accent works
    only while it is rare
- Serial position: first and last are remembered, so the first row and the last button
    matter most
- Progressive disclosure: the always-visible surface answers the common case and one
    expand gives the rest.
    Two levels at most, each pointer saying what is behind it
- Staged disclosure: one step at a time. Fine when steps are independent, wrong when
    the reader needs to go back and forth
- Action zone and context zone: the part of the page that takes input, and the part
    that informs it.
    They don't interleave
- Signifier and affordance: what shows an element can be pressed
- Information scent: a label that predicts what is behind it.
    "Evidence" is weak. "9 runs on this host this week, 2 timed out" is strong
- Density: how much fits in a viewport before the reader loses their place.
    Linear's rows are the reference for compact rows that still carry the fact that
    matters
- Response limits: 0.1 s feels instant, 1 s keeps the train of thought, 10 s is the
    limit of attention
- Jakob's law: readers expect every other product's conventions (Cmd-K searches, Esc
    closes, Enter submits)
- Hick's law: choice time grows with the options.
    Two buttons, not five
- Fitts's law: the target needed most is big and near the pointer
- Tesler's law: some complexity can only be moved.
    Move it to the code, not the reader
- Peak-end rule: the last step sets the memory of a flow, so design the "done, next"
    moment

## Text and numbers

- Prose runs 60 to 80 characters a line.
    A table shrinks to its content, with the title column sized to its longest title (up to
    45ch)
    ([tables.md](tables.md))
- Tabular numerals in tables and rows, right-aligned in their own column
- A date is relative in the row ("2h ago") with the absolute value on hover, copied on
    click.
    A row never shows three timestamps
- A gap is a word with a unit ("20h over", "1d late").
    A red mark alone says something
    is wrong but not how much
- Badge only the count that needs action. Other counts stay plain text
- Labels are a last resort: "Owner: Gus" becomes "Gus" with an avatar.
    Uppercase micro-labels on every block are the slop tell
- Separate visual hierarchy from document hierarchy.
    An h2 may be small and quiet
- Chips, abbreviations, and compacted numbers get a tooltip on hover and on focus, the
    same way on every instance

## Evidence and data

- Show the data, not a sentence about it. "2 of 9 timed out" becomes a nine-row table
    or a strip of nine marks with two in color
- A typed block per kind of evidence, each with one renderer: a count with a reference,
    a series with an axis, a table with a link per row, an event list with sources, a
    before and after.
    A model may pick the tool and its parameters, the tool's typed result picks the
    renderer, and a model never authors the layout
- Every number and id deep-links to its source at the narrowest anchor
- A sentence like "a diagram is one expand away" is a placeholder.
    Label it as one or remove it

## Charts

- At most two series and five markers, labeled directly, with a unit on the axis
- Color by what it means for the reader: the normal color on track, warning at risk,
    error past due
- For a question about the future, start the time axis at now and end it just past the
    last forecast.
    History goes in the detail pane
- Snap the window to calendar steps (hour, day, Monday) and round forecast times, so a
    refresh doesn't rescale the axis
- Labels sit in fixed columns left of the chart, and the chart takes the width that is
    left

## Feeds and logs

- Color the outcomes the reader came for (closed, asked, reopened).
    Bookkeeping recedes
- Fold noise into one row: events on one item within a minute, a burst of planning.
    The row expands in the detail pane
- Key a folded row by its oldest event, so newer events join it without moving the
    cursor
- Show who did it in a short fixed column when several actors write to one feed

## Page shapes for a tool

Pick the shape from what the reader does on the page.

- A queue (home, inbox): the focal point is the first item and the count.
    Rows lead with the state word ("needs you", "queued"), then the title.
    Opening a row gives a pane with the action zone on top, and a decision lands on the
    next row
- A list with state: grouped by what the reader does next, the group that needs them on
    top.
    The heading is quiet and the row that needs them carries the accent
- A story (an incident, a subject): title, a one-paragraph summary, state, then
    milestones in time order with repeats folded and ids behind one expand
- A document: one column, a section rail, numbers with references on top.
    No cards
- A dashboard: number-with-reference tiles split by spacing, each linking to its
    series.
    No tile borders
- A guided flow (a wizard) for a long job with judgment in it: at most four stages,
    each a kind of work (bring files, confirm matches, fill gaps, review and send),
    with counts per stage in a rail instead of a progress bar.
    The AI does the first pass on every item and the reader approves each one.
    The reader can stop and come back, a stage with no work is skipped, a small job
    collapses to one page with no stepper, and a "show me the list" exit serves the
    reader who already knows the job.
    Staged disclosure suits a reader moving forward.
    A reader who needs to compare
    items gets the list
- An interview: one question per screen with the proposed answer filled in, the
    evidence beside it, and one primary button.
    Calmest for an occasional reader,
    slowest past a dozen items
- Match and confirm (a reconcile): what was asked on the left, the proposed match on the
    right, who proposed it, and one action between them.
    Here the repeated per-row button is the pattern itself, so it suits a heavy user
    with many items.
    Rows that changed since last time sort first and stay marked until
    handled, and "nothing matches" is a state with its own ways out
- Carry forward (a returning reader): start from their last answer and ask only what
    differs, sorted by how much judgment each pass needs (unchanged, changed, new), with
    the old answer shown struck beside the new ask
- A command palette: search over everything, with a second level for a mode switch
    (view as, jump to) rather than a separate control in the chrome
- An evidence page
    ([Sentry issue details](https://docs.sentry.io/product/issues/issue-details/)
    is the reference): a header with counts and controls, a trend, one recommended
    event with first and last one click away, then stackable sections
