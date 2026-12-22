---
name: browser-screenshots
description: Capture and persist browser screenshots or GIFs for visual review of a web UI. Use when verifying a UI change visually, reviewing a page's layout, recording a multi-step interaction (dropdown, hover, form flow), toggling dark mode for a comparison shot, or writing a screenshot to disk.
---

# Browser screenshots

Ask for a target directory at the start of any visual review session if one has not been
specified.

## Persist every capture

`computer` and `gif_creator` write under
`/var/folders/.../claude-chrome-screenshots-*/`,
which nothing keeps.
Copy each shot you rely on into the screenshot folder the repo names in its `AGENTS.md`
or PR skill, else `<work-checkout>/ai-output/screenshots/`.
Name it `<page>-<width>-<theme>.png`, such as `settings-1440-dark.png`, and report that
path, not the temp one.

## Widths

Capture 1440 and 390 for any layout change.
Call `resize_window` (`width`, `height`, `tabId`; 1440x900 and 390x844) before the shot,
then confirm with `javascript_tool` that `window.innerWidth` matches.
When the window stays put, use Playwright, which sets the viewport per page and covers
any page that needs no sign-in:

```bash
uv run --with playwright playwright install chromium   # once
uv run --with playwright python shot.py <url> <name>
```

```python
import sys
from playwright.sync_api import sync_playwright

url, name = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height in ((1440, 900), (390, 844)):
        for theme in ("light", "dark"):
            page = browser.new_page(
                viewport={"width": width, "height": height}, color_scheme=theme
            )
            page.goto(url)
            page.screenshot(path=f"{name}-{width}-{theme}.png", full_page=True)
            page.close()
    browser.close()
```

`color_scheme` also covers the dark shot for apps keyed off `prefers-color-scheme`.

## Picking a capture method

Try in this order.

1. `gif_creator` for any multi-step interaction.
    One GIF per feature is clearer than several stills, and it writes a file to disk and
    returns the path.
    It only works on the agent's managed tab group (elsewhere it fails with "not in
    managed tab group")
1. `computer` with `save_to_disk: true` for a still, including one that must land on
    disk.
    It writes a `.jpg` under a temp directory and returns the path in the tool result.
    When the target is a `<canvas>`, `javascript_tool` can read it out
    (`canvas.toDataURL()`) for the Write tool instead
1. `mss` stills driven from Bash, only when the browser tools are unavailable (a
    classifier denial, or a page outside the managed tab group).
    Full procedure in [mss-capture.md](mss-capture.md).
    It photographs the whole screen, so a macOS screen-recording prompt can overlay the
    shot and only the user can clear it

## Annotating

Draw callouts with [annotate.py](annotate.py), not by hand, so every image matches:

```bash
uv run annotate.py in.png out.png '1:34,116,1094,139' '3:102,383,335,405:l:optional'
```

- Give each box tight around the element and its label.
    The script adds the margin, so an
    outline never touches text
- Number the marks to match the written steps, with one number per step across images
- Use the script's one accent for every mark.
    Do not pick a color per image or per step
- Badges sit in the outer margin, never on top of content.
    A leader line that would cross
    a label means the box should start before that label
- Crop to what the step needs, then read the output image and fix any overlap before
    showing it

## Dark mode

Check how the app themes before toggling.
The class toggle below covers Tailwind-style `.dark` setups.
Apps keyed off
`prefers-color-scheme` or a `data-theme` attribute need `window.matchMedia` emulation or
the attribute set instead.

```js
document.documentElement.classList.add('dark') // or .remove('dark')
```

## Methods that do not work

- `screencapture -x` in Bash (the shell process lacks screen recording permission)
- `html2canvas` (fails on the modern CSS `color()` function)
- `tell application "Google Chrome" to activate` on its own (picks the wrong window when
    several are open), so use the URL-matching loop in [mss-capture.md](mss-capture.md)
