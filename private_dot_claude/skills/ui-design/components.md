# Components

A repo's own kit rules win where they exist.
HQ: `DESIGN.md` → Compose the parts, the parts in `web/src/lib/kit/`, and the `/kit`
page
that renders every part in every state.
irm: `dashboard/AGENTS.md` → Component and Table Reuse and Disclosure and Density, and
the `frontend-placement`, `reuse-ui-table`, and `write-stories` skills.
This file covers what a repo leaves out.

## Compose before you build

- Search the kit before writing a part.
    A page composes parts and writes no CSS of its own: no page-local style, no inline
    `style=`, no literal color.
    HQ's tables became thirty by copying the nearest page
- A new part is a change to the kit, with its stories, never a page-local style

## When to extract

- Extract when a second real caller needs the same job with the same decisions
    (spacing, truncation, how each state renders).
    One caller is a function in the page, not a part
- Look-alikes that change for different reasons stay separate
- Extract the decision, not the markup.
    A `Row` that owns title-first, at most three chips, and a relative time beats a flex
    box with a prop per style
- A part takes content and a few named variants.
    It never takes color or spacing overrides, because a pass-through class defeats the
    kit

## Tokens over literals

- Every color, space, type size, radius, shadow, duration, and z-index comes from a
    token.
    A literal in a page is a bug
- Keep two tiers: primitive values (a palette step, 8 px) and semantic names for the
    role (`--bad-fg`, `--sp-2`, `--duration-quick`).
    Parts use only the semantic tier, so a theme changes one file.
    Every color token has a dark value
- When tokens leave the code (Figma, a second app), write them in the
    [DTCG 2025.10](https://www.designtokens.org/tr/2025.10/format/) format, the stable
    community report, with `{group.token}` aliases

## Variants over copies

- A difference that recurs is a variant: a prop with a closed set of values
    (`tone: neutral | warn | bad`, `density: compact | regular`).
    A copied file with one change is two parts that drift
- Keep each variant set small, and have the part refuse what it doesn't support.
    HQ's `SpanTrack` spec refuses a fourth state kind, a sixth mark, or a color the legend
    doesn't name
- The container's width picks the compact form, not the page, so one part serves a phone
    and a side pane

## Every state, same part

A part renders every state itself, in the footprint of its loaded form, so no page
writes its own fallback.
The state is a typed input (a discriminated union, not a set of booleans), decided once
in the data layer, so adding a state fails the build until every part handles it.

| State         | Renders as                                                                                             | Fails as                                                                         |
| ------------- | ------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------- |
| Loading       | Nothing under 1 s, then a skeleton the size of the loaded part. A spinner only inside one small module | The layout jumps when data lands, or an undefined value shows a skeleton forever |
| Empty         | What would fill it, and the one action that fills it                                                   | A blank box, a success check on "nothing found", empty chart frames              |
| Error         | In place, with the cause and the next step                                                             | A raw code, "Something went wrong", the whole page replaced                      |
| Partial       | What loaded, plus a marked gap with why                                                                | A silent gap that reads as complete                                              |
| Overflow      | The first N and "Showing N of M", opening in place or linking out                                      | A silent cut, or a page tens of thousands of pixels tall                         |
| Long text     | Clamped by lines, the full value on hover, focus, copy, and expand                                     | Clipped mid-word, off the card, or printed over its neighbor                     |
| Missing value | A word in the same slot ("Not set", "Unused")                                                          | Blank, `null`, `None`, or a skeleton                                             |
| Past or stale | "As of" the time it shows                                                                              | Today's data drawn into a past view                                              |

- Reserve the space of anything that arrives late (a count, a pill, an image), so
    nothing shifts when it lands
- Each part's stories cover every state with hard data: the longest real value, an
    unbroken 64-character id, none, one, and many, both themes, and the narrowest size.
    The kit page shows them side by side, and that page is what rubric.md's ST questions
    grade

## Interaction and motion

- The hit area covers the whole visible target, and focus draws one ring token
- Motion is tokens too: about 100 ms for feedback on a press, 200 to 300 ms for a larger
    change, exits shorter than entrances, and one easing set.
    Every animation stops when the reader asks for reduced motion
- One helper owns an async action's pending state for the whole surface (irm's
    `usePendingAction`), rather than a lock in each component
