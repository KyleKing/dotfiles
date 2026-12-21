# Tables: width, column priority, and folding

A table is read across one row at a time, so its width is a reading distance.
Every pixel between a title and its state is a jump the eye makes on every row.
Every rule here covers any list that reads across a row, including a grid or a stack of
`div` rows.
A thread list built from `div`s kept a 440 to 570 px gap after the table fix, because
the fix
named `<table>`.

## Width

- A table is as wide as its content, never the window and never a cap.
    The title column is as wide as its longest title, capped near 45ch and wrapping beyond
    that.
    The value columns sit right after it, and the table shrinks to that total.
    A wide window leaves empty space to the right of the table, never between a title and
    its values.
    HQ's alarm table filled 1,295 px and put "Firing" 900 px right of the alarm's name.
    A fixed cap (60rem) still left it 718 px away, because the title column took all the
    slack
- Tables in one section share a column grid by default, so a column doesn't jump between
    two tables on one screen.
    A grid a page has to opt into leaves the next stacked table out (Deploys' Result
    column sat at x 398, 192, 187, and 398 across four tables)
- Prose stops at about 80 characters.
    A chart with a dozen points needs no more than a table does
- Measure it, don't eyeball it: for each table, log the header widths and the x of the
    second column.
    A gap over about 400 px between the end of a typical title and the next value is a
    finding (R1)

## Column priority

Order and size columns by what the reader scans and decides on.

1. The title column comes first and is sized to its longest title, up to 45ch.
    It wraps beyond that, and never grows to take spare width
1. State comes next, as a word with its mark, sized to its longest word
1. Owner, customer, and time are sized to their longest real value (in `ch`), and never
    wrap a short name onto two lines
1. Numbers are narrow, right-aligned, and use tabular figures
1. A column whose value is the same on nearly every row (a count that is always 1, a
    source that never changes) leaves the table for the detail pane

- Never split the width evenly.
    `table-layout: fixed` with equal columns gave HQ's Runs table four 324 px columns, and
    its Quality table a 210 px ticket column that wrapped titles to five lines beside four
    200 px columns holding one word each
- A chip or badge column is sized to its longest label, or the label truncates
    ("post-deploy-")
- A clipped value shows in full on hover and focus, never "3…" with no way to read it

## Rows and folding

- A list folds at its placement's count (card 5, side list 10, page 25 in HQ) with
    "Showing N of M".
    A work queue (breached tickets) on a metrics page shows its top 5 and links to the
    page that owns it, so it doesn't push the page's story four screens down
- Ids are muted beside the title, never the second line of every row.
    A row's second line is for the one fact that changes the decision

## Narrow widths

- Under the compact breakpoint a table becomes a list: title, then one line holding state
    and the one value that matters.
    Columns that only compare across rows go to the pane
- Nothing scrolls sideways except a wide comparison grid, and that grid says so
