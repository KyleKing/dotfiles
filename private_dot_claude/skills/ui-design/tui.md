# Terminal UIs and text charts

Everything in SKILL.md holds in a terminal, including one reading path, which came from
review rounds on taime-keeper's TUI.
A terminal adds its own limits: one font size, a fixed cell grid, no hover, and colors
the user's theme can shift.
These rules cover only what those limits change.
For layout paradigms (Miller columns, persistent panels, drill-down stacks) and
keybinding conventions, read the hyperskills `tui-design` skill.

## Weight without font sizes

- Hierarchy comes from bold, dim, reverse video, and color, because size is fixed.
    Spend reverse video on the cursor row alone
- Thin gray lines, edge glyphs, and dotted markers vanish on a dark theme.
    Anything the reader must read gets body contrast.
    Only decoration may be faint
- Check both a light and a dark theme, since the theme remaps the palette

## Rows and height

- Measure height per item in rows at the smallest size the tool supports.
    A list meant for comparison gets one row per item, and the detail goes in the
    selected item's pane
- Every compared value sits in a fixed-width column with a header, so the eye runs down
    it.
    Truncate inside the column with `…` rather than let a value push the next one
- No hover means no tooltip. The full value of a truncated cell shows in the detail pane
    or a status line for the cursor row

## Text charts

- In rows with no blank line between them, draw bars with a colored heavy line (`━`).
    Background-color fills fuse with the rows above and below into one block, so keep
    fills for rows with space around them
- Put a tick (`┃`) at the due day and an arrow (`▸`) at the edge when the due day falls
    past the window
- Carry the axis down the chart with faint dots in empty cells at each label's column.
    Full gridlines compete with the bars
- Aggregate to the cell. One cell holds one state, chosen by a fixed priority

## Glyphs

Use box drawing and block elements.
A text-default emoji such as `↪` is drawn two cells wide by an emoji font and shifts
everything after it.
Check frames with a width checker (aragonite `tui/framecheck`) before comparing goldens.

## Tells of a generated TUI

[deslop.md](deslop.md)'s sweep and copy rules hold unchanged.
In a terminal the same defaults take these forms.

- A border around every pane and every group inside it, the terminal's box at every
    level.
    Split panes with one rule and group with blank rows
- A color for every state with no word beside it, which a theme can remap to nothing
- Emoji as status icons, which also break the cell grid (see Glyphs)
- A progress bar per item where a count in a fixed column reads faster

## Keys

- A key hint sits beside a visible control where the screen has one (Previous, Next,
    Close)
- To compare two layouts, ship both behind one key for a trial, as explore.md describes
