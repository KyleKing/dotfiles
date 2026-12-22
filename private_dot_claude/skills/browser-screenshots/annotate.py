# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""Number and outline regions of a screenshot: `uv run annotate.py in.png out.png MARK...`.

MARK is `n:x0,y0,x1,y1[:side[:note]]` in input pixels, tight around the element. `side` is
`l` (default) or `r`, the margin that holds the badge.
"""

import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ACCENT = (234, 88, 12)
PAGE = (246, 247, 249)
PAD = 8
MARGIN_X, MARGIN_Y = 96, 40
SCALE = 3
FONT = '/System/Library/Fonts/SFNSRounded.ttf'


def font(size: int, weight: str) -> ImageFont.FreeTypeFont:
    face = ImageFont.truetype(FONT, size * SCALE)
    face.set_variation_by_name(weight)
    return face


def framed(shot: Image.Image) -> Image.Image:
    canvas = Image.new('RGB', (shot.width + 2 * MARGIN_X, shot.height + 2 * MARGIN_Y), PAGE)
    mask = Image.new('L', (shot.width * SCALE, shot.height * SCALE))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), 14 * SCALE, 255)
    mask = mask.resize(shot.size, Image.Resampling.LANCZOS)
    shadow = Image.new('L', canvas.size)
    shadow.paste(mask.point(lambda v: v * 60 // 255), (MARGIN_X, MARGIN_Y + 8))
    canvas.paste((20, 22, 40), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)))
    canvas.paste(shot, (MARGIN_X, MARGIN_Y), mask)
    return canvas


def draw_mark(pen: ImageDraw.ImageDraw, spec: str, width: int) -> None:
    number, box, side, note = [*spec.split(':'), '', ''][:4]
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
    left, right = x0 + MARGIN_X - PAD, x1 + MARGIN_X + PAD
    top, bottom = y0 + MARGIN_Y - PAD, y1 + MARGIN_Y + PAD
    cx = width - MARGIN_X // 2 if side == 'r' else MARGIN_X // 2
    cy, radius = (top + bottom) // 2, 15
    edge = right if side == 'r' else left

    def s(*values: int) -> tuple[int, ...]:
        return tuple(v * SCALE for v in values)

    pen.rounded_rectangle(s(left, top, right, bottom), 10 * SCALE, ACCENT + (14,), ACCENT, 3 * SCALE)
    pen.line(s(cx, cy, edge, cy), ACCENT, 2 * SCALE)
    pen.ellipse(s(cx - radius - 3, cy - radius - 3, cx + radius + 3, cy + radius + 3), 'white')
    pen.ellipse(s(cx - radius, cy - radius, cx + radius, cy + radius), ACCENT)
    pen.text(s(cx, cy), number, 'white', font(18, 'Bold'), 'mm')
    if note:
        pen.text(s(cx, cy + radius + 11), note, ACCENT, font(14, 'Semibold'), 'mm')


def main(source: str, target: str, *marks: str) -> None:
    canvas = framed(Image.open(source).convert('RGB'))
    layer = Image.new('RGBA', (canvas.width * SCALE, canvas.height * SCALE))
    pen = ImageDraw.Draw(layer)
    for spec in marks:
        draw_mark(pen, spec, canvas.width)
    layer = layer.resize(canvas.size, Image.Resampling.LANCZOS)
    canvas.paste(layer, (0, 0), layer)
    canvas.save(target)


if __name__ == '__main__':
    main(*sys.argv[1:])
