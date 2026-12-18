# Deslop: defaults nobody chose

A generated screen gives itself away through defaults, not through ugliness.
It prints every field it has, boxes every level, labels every row, and repeats one
button down the page.
Each default looks reasonable alone, and together they leave nothing to pull the eye
and no sign anyone wrote the page for this reader.
Read this when a screen "looks AI-made", before sharing mocks, and when writing product
copy.
irm's `unslop` skill wins for irm's product copy.
The visual tells for each medium are in [web.md](web.md) and [tui.md](tui.md).

## Sweep in this order

Detectors read markup and class names, so they find a left-border accent or a default
font and miss the three tells that matter most.
On the supplier portal review, Impeccable's detector found four issues, none of them on
the pages a vendor sees, while reading the screens found 27.
Read the rendered screen for these first.

1. Words come from fields.
    Count the repeats on one screen: "No due date" six times, "Optional" 28 times, "Too
    few" eight times.
    A string repeated on every row carries no information, and an empty value printed as
    content is noise
1. Every level gets a box.
    Count the nested surfaces: tinted shell, page card, bordered card, bordered panel.
    Past two, nothing wins the squint test and the one action has no pull
1. The job is hidden.
    Write the real task in one sentence with its number ("69 documents, most asked for
    by four of five products") and find where the screen says it.
    Often it appears once, deep in a hub, or nowhere

Then the rest:

- The noun comes from the data model rather than the reader.
    A request typed "questionnaire" that only asks for uploads gets called a
    questionnaire, and the reader opens it expecting questions
- Statuses disagree. "0 of 1 steps" on home, "Done" in the rail, and zero files uploaded
- Two items share one generated name ("Product documents · Cards" twice).
    Name each by
    what tells it apart
- Case and voice drift: one title-case row among sentence-case ones, "us" with no clear
    referent, "Open" that reads as a status when it is a link
- The same icon on every row: a column of grey that tells nothing apart.
    Drop it, or spend it on state
- Bars for everything. A one-step progress bar can only be empty or full, and a home
    page of bars gives no place to start.
    Use counts and named stages ("4 of 28 documents", "3 short passes left"), and lead
    with the one next step
- A primary button on every row or every card.
    One primary per screen, and a repeated
    action is secondary
- Uniform weight: one border, one radius, and one near-black for titles, values, and
    buttons.
    Squint and the button, the heading, and the record title come out equal

## Copy

- Name who acts. "Coverbase AI drafted 6", "Claude found 18".
    A passive "6 answers were
    generated" hides who to trust
- Buttons are a verb and its object: "Save reason", "Approve the 4 with sources".
    Never "OK", "Submit", or "Continue" alone
- No made-up durations. "About 15 minutes" is a guess dressed as a fact.
    A count is
    true: "46 documents", "6 drafts to check"
- Say nothing when nothing applies, or say it once at the top ("No deadline from
    Orchard"), rather than a placeholder in every row
- Label the exception. If three of 28 are required, mark those three
- A score that can't be computed says when it can: "Scores start after 5 invoices.
    You
    have 0." rather than "Too few" on every line
- A disabled control says why, beside it
- Fixed choices beat a required free-text box.
    In prod the most common typed reasons for a missing document were "w", "ww", "www",
    and "NA"

## AI in the copy

- Say what the AI did and what still needs a person, in that order
- Every draft names its source at the narrowest anchor (the page, the file)
- Say plainly what it couldn't answer, and give that item to the reader as a plain
    question
- An AI that proposes never submits. The reader approves before anyone else sees it,
    and the screen says so
- Show the scope of an outside assistant up front: which customer, which requests, and
    when its access ends

## Whose page it is

On a white-labeled or customer-branded surface the customer's brand wins.

- The customer's color and name lead. A wordmark in type beats a grey placeholder
    square, which reads as unfinished
- The platform's name stays out of navigation and breadcrumbs.
    "← Coverbase" names a vendor, not a destination.
    Use "← All requests"
- The page title carries the job ("5 requests from Orchard"), never a repeat of the
    brand card beside it
- A secure default stays on. A box that shares the reader's files with a wider library
    starts unchecked and says who sees the library

## Your own mocks drift too

Sketches pick up the same defaults while you draw them: a primary button repeated on
every row, progress bars on home, a filter chip marked selected while the rows show
another filter.
Sweep every mock with this file and grade it on [rubric.md](rubric.md) before anyone
sees it, because the reader judges the idea by the mock's worst row.
