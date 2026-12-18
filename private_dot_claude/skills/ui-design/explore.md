# Explore, grade, combine

Don't build the first layout that comes to mind.
Draw a few, grade them on one fixed rubric, and build the combination of what scored
best.
In NN/g's parallel design study, merging the best ideas of four parallel designs scored
70% above the average of the four, against 56% for the single best one, and one more
iteration on the merge reached 152%.

Run the full process for a new page or flow, a redesign, a page that reads badly with no
obvious fix, or a layout two people disagree on.
For a fix to one screen, skip to step 3 and grade the before and the after on the
questions the fix touches.

## 1. Frame the job, the user, and the flow

Write these five lines before drawing anything.
Every variant answers the same frame, and every grader reads it.

```
Job:    the one question the page answers, and the one action it asks for
Users:  who opens it, how often, from where, and what they already know
Story:  As <role>, I arrive from <place> to <decide or do X>, and I'm done when <end>
Data:   real records for none, one, many, a mix, the longest value, a missing value, a failure
Limits: kit parts and tokens, the widest and narrowest sizes, keyboard, the repo's design doc
```

- Write two or three stories, main one first.
    Rubric question F1 counts the clicks of
    the main one
- Name one newcomer among the users: someone outside the project who should still know
    what they're looking at
- Write how often each user comes back. A vendor who visits a few times a year needs
    every screen to explain itself, and someone clearing 69 items in one sitting needs a
    list and keys
- Draw with real data, read-only from prod or seeded to prod's shape.
    HQ's first round of shell mockups used invented rows and did not survive about 130 PRs
    a workday
- When records can't be shown, read aggregates as counts: the median and 90th
    percentile size, the most common real values, and the junk real people type.
    On the supplier portal the demo seed had 69 documents while the prod median was 3
    and the 90th percentile 17, so the main screen had to work at 3.
    Say where stage or seed data was too thin to use
- Invented names are made up, never a real company or a real customer's subcontractor,
    and every sketch says which of its data is invented

## 2. Sketch three to five variants

Each variant changes the structure, not the paint.
Name each in a few words plus the one bet it makes: "queue with a decision pane, so the
reader decides in place".

Spread them on purpose:

- Basic: the plainest thing that could work, in existing kit parts.
    A table, or one
    column with a detail pane
- Conventional: what a well-known tool with the same job does (Linear, GitHub, Sentry, a
    lazygit-style TUI), adapted to this job
- Novel: at least one that changes an axis below on purpose
- Contrarian, when it's cheap: drop something everyone assumes the page needs (the
    sidebar, the table, the detail page) and see what breaks

The axes to vary:

- Unit: a row, a card, a cell in a heat grid, an event on a time axis, a sentence
- Order: by what the reader does next, by time, by owner, by severity
- Disclosure: inline expand, side pane, stacked panes, drawer, separate page, one item
    at a time
- Density: one line per item, two lines, a summary strip with a drill-down
- Input: pointer, keyboard first, command palette, decide in place
- Volume: every item shown, heat with marks for the exceptions, or the quiet tail folded
    into a count

Write where each variant's idea came from, in one line per source, and show it beside
the sketch.
Good sources, in rough order of how well they survive review:

- The product's own parts: a story or component that already does part of the job,
    promoted from a corner to the main path
- A tool the users already know for a similar job.
    Tax software's interview and returning-filer flows, accounting software's bank
    reconciliation, a code review's diff, a spreadsheet's frozen grid
- Something the user said about their readers or constraints
- An assigned direction from outside your taste, such as Impeccable's `concept-seed`
    roll.
    Keep the structure or one habit it brings (a reconcile view, "changed rows stay
    lit") and decline any outside world that would dress a working form up as a
    departure board or a transit map.
    Record what you declined and what you kept, and label the assigned variant apart from
    your own pick so nobody reads it as your recommendation

Past rounds are a starting set (links in [sources.md](sources.md)).
HQ next drew an edition front page, heat lanes with a stacked pane, a span track on a
time axis, and an as-of bar.
The IRM navigation review drew a job rail, entity first, an inbox with a command bar,
and an intent door.
The downtime timeline drew a month strip, swimlanes, a budget burn, and an event
drill-down, then combined the last two.

Keep every variant at the same fidelity on the same data, because a polished favorite
beside rough rivals wins on polish.
A text mock or wireframe answers a question about structure or order.
Spike it (HTML on the real tokens, a story, a branch behind a flag) when the question is
density, states, or interaction, since those only show rendered.
In a terminal the text mock is the spike: when the user can't pick between two, ship
both behind one key for a trial and name the issue that deletes the loser and its key.
Render every variant at the widest and narrowest sizes ([web.md](web.md),
[tui.md](tui.md)), in the hard states from the frame.
Sweep each with [deslop.md](deslop.md) before grading, since a sketch picks up repeated
buttons and progress bars as easily as a build does.

To take a direction further, draw its second screen, and make it the hard branch rather
than the next happy step: the request too small to need the flow, the item with nothing
to match, the question the AI couldn't answer.
A flow that only shows its happy path hasn't been tested.

## 3. Grade each variant

- Score every variant on every question in [rubric.md](rubric.md), from its screenshots
    and a walk of the main story
- Use a grader who didn't draw it: a subagent that gets the frame, the screenshots, and
    rubric.md, and never learns which variant the author prefers.
    NN/g finds one evaluator's severity ratings too unreliable to trust and the mean of
    three good enough, so a decision that is hard to undo gets three graders and the
    median per question
- Count something alongside the scores: clicks for the main story, items per screen at
    the narrowest size, distinct left edges in the main column
- Grade at the real sizes from the frame. A flow that fits the demo's extreme may be
    heavy at the median, and the right answer at 3 items is often one page with no
    stepper
- Record a table with question ids as rows and variants as columns, and one line of
    evidence under each score of 2 or less

## 4. Combine the winners

First ask whether each strong variant is best at a different stage of the same visit.
On the supplier portal, the assistant view won at bringing files in, the "already on
file" queue at confirming matches, and the grid at filling gaps and reviewing.
None of them was a rival, so the combination was a guided flow with one stage per
variant, and a stage map that shows which variant serves which stage.
Stages are kinds of work, so their count stays fixed as the data grows (four stages for
one service or twelve), and a stage the data doesn't need is skipped.

Otherwise merge traits:

- Start from the highest mean with no 1s. A variant with a 1 can still donate a trait
- For each question where another variant beat the base by two points or more, name the
    trait that earned it (B's empty state, C's one-line row, D's folded tail) and take it
    when it keeps the base's reading path
- Write the recipe as one line: "A's queue, C's row, D's fold"
- Leave a trait behind when it needs its own structure.
    A time axis doesn't graft onto a table

## 5. Re-grade

- Grade the combination with the same rubric and a fresh grader
- It must match or beat each parent on every question it took from that parent, and have
    no 1s.
    When a question drops, name the trait that broke it, then revert or redesign that
    trait
- Stop after two combine rounds. If the combination still trails, build the best parent

## 6. Record the scores

Put the frame, one screenshot per variant, the score table, the recipe, and each loser
with why it lost where the decision gets reviewed: the PR description or the exploration
artifact.
For a redesign, show the current build beside every variant at the same size, list
what already works and should be kept, and tie each variant's bullets to the finding
ids it fixes, so the reader can check the claim against the audit.
The table and the winner go on the first screen, since a decision buried under 1,200
lines of research gets relitigated.
Say what is unverified: invented data, a single grader, a state nobody rendered.

```
| Q   | A basic | B conventional | C novel | A+C   |
| R1  | 4       | 3              | 5       | 5     |
| ... |         |                |         |       |
| min | 2       | 1 (ST1: chip clips) | 3  | 4     |
| mean| 3.4     | 3.2            | 3.7     | 4.1   |
Recipe: A's queue with C's one-line row
```

When a shipped page later draws a triage bug, find the question that should have caught
it.
If that question scored the page 4 or higher, its anchor is wrong: fix it through
rubric.md's calibration.
