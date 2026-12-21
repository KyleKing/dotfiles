# Web pages

Everything in SKILL.md holds on the web.
This file covers what a browser adds: widths, hover, motion settings, assistive
technology, and the visual defaults that mark a generated web UI.

## Sizes and themes

- Render at 1440 wide and at 390 (375 for an older phone), in light and dark
- At the narrow width, check that the account or brand switcher doesn't sit between the
    nav and the content, the nav doesn't scroll sideways and cut an item, and a line of
    help text doesn't wrap three times beside its button
- A wide grid (a services-by-documents matrix) needs a stacked form at the narrow width,
    such as one column per tab

## Hover, focus, and motion

- A tooltip opens on hover and on focus, the same way on every instance, and never holds
    the only copy of something the task needs
- Motion stops under `prefers-reduced-motion`.
    No overshooting easing on a status dot
- The focus ring is one token in the brand's palette, visible on every control

## Panes, peeks, and Esc

A side pane is one shared part, so the same gesture does the same thing on every page.
HQ's alarm pane got these right and its thread pane got most of them wrong.

- One Esc closes the top pane and returns focus to the link that opened it.
    A first Esc that only moves focus into the pane is a bug
- Back closes the pane, and the pane stack lives in the URL
- Opening a pane never scrolls the page under it, so the heading and banner stay put
- A pane has one close control and one title.
    A pane inside a pane with its own close, its own Previous and Next, and a truncated
    copy of the title is two parts doing one job
- The pane's header draws at once from the row that opened it, with the body filling in
    below, and never a bare "Loading…" for seconds
- The width a list has beside an open pane is a supported width.
    A pane that pushes the list under its compact breakpoint changes the row the reader
    just clicked into a different layout
- A click dismisses the hover peek. A peek left open covers the rows beside the pane
- The pane titles its noun by name, never by its id

## Load budget

Measure, then judge.
Read `performance.getEntriesByType('navigation' | 'paint' | 'resource')` in the page,
and strip query strings before printing URLs.

- First useful paint (the answer line and first rows) under 1 s, and a pane's header
    under 100 ms from the click
- The main read behind a page or pane answers within 1 s at p50.
    Over 2 s is a finding, and a pane over 5 s is S1
- One navigation reads each API once.
    A second read of the same route after the page rewrites its own URL is a bug
- A slower panel fills in its reserved space.
    A page never asks the reader to reload it ("Reload in a few seconds to see them")
- A region with no text and no "Loading…" is still loading.
    Time first paint by when content appears, since a blank panel passes a check for
    loading text (Dashboards sat blank for 10.2 s)
- Time the first load after a release apart from warm loads.
    A cold static file took 6.5 s and the page painted at 4.7 to 8.4 s, while a reload
    painted at 0.2 s

## Auditing a live page

- Work in a tab you opened, and click only to navigate, open panes, sort, and filter
- Confirm a resize took before claiming a narrow-width result: check `innerWidth`.
    When the window won't resize and the app refuses framing, mark the narrow width as
    not verified rather than guessing from the desktop
- A fetch still pending is missing from `performance.getEntriesByType('resource')`.
    Time a "Loading…" state by polling the DOM until its text goes
- `resize_window` can report success without changing `innerWidth`, and a new tab can
    open at a different viewport.
    Check `innerWidth` in each tab and use whichever tab fits
- Save each screenshot at a scale you can read on a phone, and name the file for the
    issue it proves

## Keyboard and screen reader

Check with the accessibility tree and real Tab presses.
Say so in the review when no real screen reader was used.

- A repeated control names its object.
    Twenty-eight buttons all named "Upload" are heard as "Upload, button" 28 times.
    Name
    each one "Upload adverse action notice"
- Keep counts out of the run-on link name.
    "Requests5" and "Assigned to me0" come from a
    badge with no separator.
    Use an `aria-label` such as "Requests, 5 open"
- One `main` landmark, a label on every `nav` and `aside`, and a skip link when the
    content sits behind a long nav
- Headings start at `h1`, and the `h1` names the job rather than repeating the brand
- Count Tab presses from page load to the first content control.
    Closed flyouts and menus keep their links out of the tab order (36 stops before the
    first control is a finding)
- A live region announces upload progress, "Saved", and errors
- The current step of a stepper carries `aria-current="step"`
- Shortcuts help a heavy user working through a long queue (`Y`, `U`, `J`).
    An occasional
    visitor needs none, though `/` for search helps someone who works across several
    portals

## Visual tells of a generated web UI

These are what [deslop.md](deslop.md)'s sweep finds on a web page, most recognized
first.

- Tracked-caps eyebrow labels above every block ("NEXT UP", "REQUEST DETAILS").
    A heading can carry itself
- A box at every level: tinted shell, white page card, bordered card, bordered panel
- Inter at three weights on a slate palette, the stock look of a generated dashboard.
    Use the brand's faces when it has them
- Hairline borders on every container and row, one radius, and one near-black for every
    kind of text
- A left-border accent stripe on a row or card
- One button with a gradient and inner shadow while the rest are flat.
    One primary style
- A grey square with a letter in it standing in for a logo
- The same file icon on every row of a list

Impeccable's `detect` command finds some of these from source (fonts, border stripes,
easing).
It reads markup and classes, so pair it with a read of the rendered page.

## Mocks for review

- Draw sketches as static HTML at 1440 by 900 on the product's real tokens, one file per
    screen, so each can be opened alone and screenshotted at a fixed size
- To show sketches side by side in an artifact, scale each `iframe` to its column with a
    `ResizeObserver` rather than shrinking the sketch's own layout
- A lazy-loaded `iframe` screenshots blank until it is scrolled into view and given a
    moment to paint.
    Scroll the page through before capturing it
- Screenshot every sketch after the last edit and look at each one before sharing.
    A reviewer who can't see a variant can't grade it
