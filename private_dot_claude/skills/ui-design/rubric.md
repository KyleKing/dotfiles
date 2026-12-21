# UI rubric

Eighteen questions, each scored 1 to 5, grouped by what a reviewer looks at.
Answer each from a screenshot, a forced state, or a click, never from taste.
The anchors at 1, 3, and 5 keep two graders within a point of each other.
[explore.md](explore.md) says when to grade, and this file says how.

## How to score

- Collect the evidence first: screenshots at desktop and 390 px, each forced state
    (none, one, many, longest value, missing value, loading, error), and a walk of the
    main story with its clicks counted
- Score each question against its anchors.
    A 2 or a 4 sits between the anchors on either
    side
- Write "n/o" when you could not observe it (no 390 px shot, no error state) and "n/a"
    when the surface has no such element (no chart).
    Neither counts as a 3
- Every score of 1 or 2 names the element and the screenshot it is on.
    A score without
    evidence is a guess and gets dropped
- A 1 is a defect. It blocks shipping whatever the mean, and it gets fixed or ticketed.
    A 2 is a finding
- Count, don't feel. Where an anchor names a number (extra clicks, collisions, rows),
    write the count in the evidence and score from it
- Compare variants by the mean over the questions every variant and grader scored, and
    print "mean over N shared (R1, W1, ...)"
    beside each mean.
    Never compare means over different question sets, and never compare page means
    across pages unless the sets match: compare question by question instead.
    A 1 on a question outside the shared set still blocks
- Grade someone else's design, or have an independent grader (a subagent that did not
    draw it) grade yours

### What each question needs

Mark each score with how you got it. A question you could not reach is n/o.

- A screenshot: R1, R2, S1, S2, W1, W2, C1, C2, V1, K1
- A forced state or data set, at desktop and 390 px: ST1 (longest and missing values),
    ST2 (empty and error from a fixture), ST3 (none, one, many)
- A click or a live page: ST2 loading and partial (throttle the network), C3
    confirmations, F1, F2 (open each element to see where it goes), I1 (focus and hit
    area), I2 (presses and motion are invisible in a still)
- A text mock scores only R1, W1, W2, C1, C2, C3, F1, F2, and ST3 counts.
    R2, S1, S2, and I1 need a rendered sketch (static HTML in the kit's tokens), so
    they are n/o until one exists

### One defect, one question

File a defect on the question that owns its class, and leave the others unscored for
that element.
Two questions docking one defect makes means that don't compare.

- A long value clipped or overprinting at any width: ST1.
    ST3 owns volume and shape (count, page height, compact form), not a clipped title
- A label or toast that misstates where it goes or what happened: C3.
    F2 owns the number of controls and an element opening different places across
    siblings, so one mislabeled link is C3 only
- A raw or system-named value: C1, wherever it sits
- How an opener or control looks, its name, and its hit area: I1.
    ST3 asks only whether the fold exists and states what it holds, so a bare "Show" on
    a closed group is I1 only
- Color on a row: W2. Loudness of the page's top element: W1

### Grading pages with missing local data

Check the page's environment before scoring.
A value blanked because the local run lacks a secret or fixture (an incident, GitHub,
or Sentry key) is an environment artifact, not a defect.
List the affected elements as "env: missing X", score them n/o on ST2 and C1, and grade
the rest.
Grade the page's own error state once, on ST2, if it is honest about the gap.
Reload with the data if it is cheap, since a title that never loaded cannot be judged
raw or titled.

## Reading path and alignment

### R1. One reading path

Trace the eye from the first thing read to the primary action, and from each label to
its value.
Count the reversals and the jumps across a wide gap.

- 1: The eye crosses back on most rows. Labels sit at the left and values float far
    right, a value's column moves from row to row, or a label at the end of each bar
    lands in a different column per row.
    Example: an app nav, a list, and a section rail side by side under a tab strip, three
    vertical panels to cross before the content
- 2: A full-width table puts each row's values far from its title.
    Example: "Firing" 900 px right of the alarm's name, and the next table on the screen
    starting State 220 px further left ([tables.md](tables.md))
- 3: One main path with one or two breaks: a summary value floated across the page from
    its label, or the primary button in a far corner away from the inputs
- 5: One direction through the task. Labels share a column, values share the next, and
    the action sits where reading ends.
    Running down one column answers the page's question

### R2. Shared edges, no collisions

Do things that belong together share an edge, and does anything touch, overlap, or sit
off its line?

- 1: Any text touches or overprints. One instance is enough.
    Examples: a rail reading "Documents2" with the count glued to its label, and
    64-character ids running into the next column under "N in the dry run"
- 2: Nothing overprints, but text sits under 4 px from a neighbor, or three or more
    elements drift
- 3: Nothing collides, but one or two edges drift.
    Examples: attention icons 2 px above their labels, and a severity pill lower than
    the title beside it
- 5: Every element sits on a few shared edges.
    Icons center on their text, and a count sits right-aligned in its own column, apart
    from its label

## Spacing

### S1. Spacing shows the groups

Is the space inside each group clearly smaller than the space between groups, and does
it come from one scale?

- 1: Gaps are missing or equal everywhere: a count glued to its label, a heading
    equidistant from the block above and the one below, padding set per element
- 3: The groups read, but one or two gaps are ambiguous or off the scale, like an uneven
    icon-to-label gap in a top bar
- 5: Proximity alone shows every group. Gaps come from the spacing tokens, and one
    relationship gets one gap everywhere (one 8 px icon gap)

### S2. Boxes and lines

Count the borders, cards, and chips.
Does each one mark something separately actionable or a real structural edge?

- 1: A wall of equal boxes or chips, boxes inside boxes, or a divider under every block.
    Example: a right rail holding four jobs and three button styles in 240 px
- 3: Mostly grouped by spacing, with a few borders that add nothing: a card around one
    plain value, a badge around a count
- 5: Sections of one story share one surface and split with dividers.
    A border marks a separately actionable thing or structure the reader needs, like
    pinned-column rules that run to the table's bottom edge

## Weight

### W1. One focal point

Squint until the text blurs. How many elements stay equally dark?

- 1: Three or more compete, or the loudest mark answers a different question.
    Example: a black "Needs due diligence" button repeated on eight rows
- 3: One element wins, but a secondary one is nearly as loud, like a "You" tag heavier
    than the reviewer name beside it
- 5: One element wins, and it is the page's answer or its action.
    Metadata and repeated row actions recede

### W2. Emphasis follows need

Does the accent go only to what waits on the reader, and does every state color come
with a word or a shape?

- 1: Accent or state color is everywhere, the accent and failure colors look alike, or
    color alone carries state.
    Example: 17 kinds of "waiting on you" across 14 pages
- 2: Every row of a list waits on the reader and each carries the same accent, so the
    color ranks nothing.
    Example: 77 "Needs a person" rows each with an identical teal dot
- 3: The accent is rare, but a finished or routine item still carries color or a primary
    button
- 5: The accent marks what waits on the reader.
    Finished items recede.
    Each state is a word, a shape, and a color together.
    When every row waits, the rows stay quiet, one line above them gives the count, and
    the accent goes to the row to take first

## Content

### C1. The reader's words, never the system's

Is anything on screen in the system's vocabulary instead of the reader's?

- 1: Raw ids, enum keys, JSON, markup source, or the scars of a removed reference, on
    most rows of the main story's first screen or in its answer.
    Examples: an AI answer showing `[cbradardata_a39f…]` and "for example .", raw RST,
    rows named by id, and a gate code renamed in the UI but not in the copy
- 2: A page that titles some rows and leaves others raw, on the main story's first
    screen (raw alarm names beside titled ones).
    Score by the first screen, not the worst row anywhere, and name both kinds in the
    evidence
- 3: The labels are plain, but one place shows an unlabeled id, an ISO timestamp, or the
    same duration written two ways, or raw names appear only on a secondary or folded
    surface
- 5: Every value is in the reader's words.
    A thing is named by its title with the id muted beside it, copyable and linked.
    Times are relative, with the absolute value on hover

### C2. Answer first, each fact once

Does the first screen state the page's answer before any chart or table, and does each
fact appear once?

- 1: The page explains the system before the answer, or contradicts itself.
    Examples: "Nothing new firing" above two alarms that had fired for 3 and 6 days, and
    a budget planner above "0 active contracts"
- 3: The answer is on the first screen but under a chart, or a count repeats in the
    header and a card
- 5: One line at the top states the answer.
    Every fact appears once, nearest the
    decision it informs

### C3. Labels predict what happens

Does each label say where it goes or what it does, and does each confirmation say what
actually happened?

- 1: A label or message misleads.
    Examples: Confirm and Dismiss doing nothing yet toasting "Recorded.", and a link
    reading "All documents and what they say"
- 3: Labels are true but vague ("Details", "Evidence"), so the reader opens each one to
    find out
- 5: Each label names its destination or effect ("View documents", "Version 6 becomes
    the current version"), and each confirmation states what changed

## Conditional states

### ST1. Long and missing values

Load the longest real value and a missing one.
Does each stay readable in its own slot?

- 1: A long value clips mid-word, runs off its card, or overprints.
    Examples: a name field showing "Today's Date Vendor Name asses", a chip running off
    its card, a radio option running off the right edge, and a squeezed callout losing
    its body.
    Or a missing value renders blank, `null`, or a skeleton
- 3: Long values truncate with an ellipsis, but the full value is out of reach (no
    hover, no copy, no expand), or a missing value is a blank where a word belongs
- 5: Long values wrap or clamp by lines, with the full value on hover, focus, and copy.
    A missing value says "Not set" or "Unused" in the same slot.
    Nothing else moves

### ST2. Empty, loading, error, partial

Force each state. Does each one render in the part's own footprint and say what it is?
Loading and partial need a live page or a throttled network.
Without one, score empty and error from fixtures and write the rest n/o.

- 1: A state lies or never ends.
    Examples: a "Used on" cell showing a skeleton forever for an unused field, a page
    drawing eight empty chart frames, an empty result wearing the success check, or a
    submit landing on a blank white page
- 3: Each state is honest but generic ("No data", "Something went wrong"), or the layout
    jumps when it resolves
- 5: Each state fills the loaded part's footprint.
    Empty says what would fill it and how. Error names the cause and the next step.
    Partial shows what loaded and marks what did not

### ST3. Count and width

View none, one, many, and a mix, at desktop and at 390 px.
Does the layout keep what matters at every size?
A title clipped at 390 px is ST1.

- 1: Volume or width breaks it.
    Examples: a page growing to 33,869 px at 390 px, a long workflow shrinking to a strip
    of unreadable nodes, a phone fitting 2.5 rows, or the layout for several records
    dropping what the layout for one shows
- 3: Works at every count, but a long quiet tail is not folded, or one width scrolls
    sideways
- 5: Many folds into a count that opens in place ("Showing 25 of 140"), and a closed
    group says what it holds.
    Each part has a compact form at 390 px, and one item is the shortest case of the
    list layout.
    How the opener looks and its hit area score on I1

## Visuals

### V1. Numbers and charts read on their own

Does every number and chart carry a reference and stay legible at its rendered size?

- 1: Chart text shrinks to 3 px, a 40-node diagram has 1.6 px labels, ten dotted lines
    carry staggered labels that truncate, or a number stands with no denominator,
    target, or trend
- 3: Legible, but a legend stands in for direct labels, or numbers lack a reference
- 5: At most two series and five markers, direct labels with a unit on the axis, color
    by meaning, and each number with a reference and a link to its source

## Flow and clicks

### F1. Clicks for the main story

Count the actions from where the user arrives to done, for the page's main story, and
compare with the shortest path you can find.
Write both counts ("5 against 3") in the evidence.

- 1: More than twice the shortest path, or a step that loses work.
    Examples: picking a file and then having to press Upload again, and a review page
    reloading to the top after every action with no next item
- 2: Three or more extra actions, still within twice the shortest path
- 3: Two extra actions: re-selecting a record from a toolbar, or opening a fold to reach
    the form
- 4: One extra action
- 5: The shortest known path. A decision lands the reader on the next item, and choosing
    a file uploads it

### F2. One control per action, one destination per element

Does each action have one control, and does each element always open the same place?

- 1: A card offering an Upload link, an "All documents" link, and an Upload button, all
    to one tab.
    A table opening an alert on some rows and an investigation on others
- 3: One duplicate (a header action beside the empty state's button), or an element that
    opens a different place than on its sibling pages.
    The same gesture doing different things is here too: a pane closing on one Esc while
    another needs two and drops focus to the page body.
    A label that misstates its own destination is C3, not F2
- 5: One control per action, next to its object.
    An element opens the same place
    everywhere

## Interaction and motion

### I1. Looks clickable, is clickable

Does everything interactive look interactive at rest, with a hit area that covers what
looks pressable?

- 1: A radio card responding only on its 16 px circle, a control that looks like plain
    text, or a segmented control that picks between records and breaks on the first long
    title
- 3: The signifiers are right, but one hit area is smaller than its visual, or a row's
    affordance appears only on hover
- 5: Every interactive element shows its signifier at rest (chevron, button shape, link
    style), the hit area covers the visible target, and keyboard focus shows

### I2. Feedback and motion

Live page only, since a still cannot show it: write n/o from screenshots.
Press each control. Does the response come fast, does anything move that the reader did
not move, and does each animation have a job?

- 1: Content jumps under the cursor (an alert pill loading late and pushing the page
    down, or selecting a radio shifting the layout), nothing answers a press for over a
    second, or decorative motion ignores reduced motion.
    Examples: a pane showing "Loading…" for 6 s, and opening a pane scrolling the page off
    its heading
- 3: Feedback arrives, but a spinner stands where a skeleton would hold the layout, or a
    transition drags past half a second
- 5: A press answers within 100 ms and long work shows progress.
    Late content has its space reserved, so nothing shifts.
    Motion runs 100 to 300 ms, shows where a thing came from or went, and stops under
    `prefers-reduced-motion`

## Components

### K1. Same job, same part

Compare with the sibling pages and the component kit.
Does each job use the same part, variant, and tokens?

- 1: The same action looks different across tabs, a page writes its own CSS or literal
    colors, or a one-off control does a kit part's job
- 3: Kit parts throughout, but one variant is a copied and tweaked part, or a literal
    value sits where a token exists
- 5: Every element is a kit part in a named variant, styled by tokens, and placed where
    the sibling pages place it

## Calibration

A rubric is calibrated when it ranks a fixed screen above its buggy version on the
question the bug belongs to, leaves the fixed screen clean elsewhere, and two graders
agree.
Run it before trusting a score, and again whenever an anchor changes.

### Procedure

1. Pick three or four before and after pairs of a screen with a known bug and its fix
    (target question: the one the bug should fail), plus one screen nobody flagged.
    Crop away anything that reveals which shot is the fix, and shuffle them
1. Two graders score every question on every screen without seeing each other's scores:
    the human and a subagent, or two subagents with no shared context
1. Check three things.
    Separation: on the target question, every before scores 2 or less and every after 4
    or more.
    No false alarms: no after scores a 1 anywhere.
    Agreement: the graders land within one point on at least 80% of the questions both
    scored, and on the same side of 3 on every target question
1. Fix each miss at its cause.
    Graders who disagree mean the anchor names a feeling rather than an observable, so
    rewrite it in the words of the grader who was right.
    Both graders missing the bug means no anchor covers it, so add one from the pair.
    An after that scores low elsewhere is either a second real bug (ticket it) or an
    anchor that is too strict
