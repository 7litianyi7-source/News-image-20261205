#!/usr/bin/env python3
"""Compose asset.png, the 1024x1024 entry image, from the panel artwork.

Pipeline (requires Pillow; this is a build-time tool, not the entry
program -- the submitted program is main.py):

  1. Start from a dark-navy 1024x1024 canvas.
  2. Draw a masthead in the top 140 px: the title "THE WORLD IN A DAY"
     centred in large bold type, the date line under it, and a thin red
     accent rule along the masthead's bottom edge.
  3. Take the six-panel artwork in collage.webp (a 2-column x 3-row grid),
     scale it to the full 1024 px width and centre-crop it vertically to
     the 884 px left under the masthead, then paste it in.
  4. For each panel, lay a semi-transparent black caption bar across its
     bottom edge and set the panel's headline in white bold type,
     wrapping to at most two lines and shrinking the font until it fits.
  5. Save as asset.png, keeping the file at or under 1 MiB (falling back
     to palette quantisation if the plain PNG is too large).

Run `python3 compose.py` in this directory to rebuild asset.png; then run
`python3 gen_asset_data.py` to refresh the base64 copy main.py ships.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "collage.webp")
TARGET = os.path.join(HERE, "asset.png")

SIZE = 1024            # the entry image is square: SIZE x SIZE
HEADER_H = 140         # masthead band height in px
RULE_H = 5             # red accent rule thickness in px
BODY_H = SIZE - HEADER_H

COLS, ROWS = 2, 3      # panel grid inside the artwork

FONT_FILE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (13, 17, 27)
RED = (176, 36, 50)
WHITE = (255, 255, 255)
PALE = (198, 204, 216)
BAR_FILL = (0, 0, 0, 168)   # caption bar: black at ~66% opacity

TITLE = "THE WORLD IN A DAY"
DATE_LINE = "Saturday, 5 December 2026"

CAPTIONS = [
    "UKRAINE \u2014 Russia's Night Barrage: 123 Drones, 25 Missiles",
    "CHINA \u2014 Fujian Tunnel Fire Kills 26",
    "PAKISTAN \u2014 Mine Siege Ends, Hostages Freed",
    "RUSSIA \u2014 Blast at Nuclear Centre Kills 5",
    "U.S. \u2014 Fort Hood Shooter Executed",
    "HORMUZ \u2014 F-16 Crashes, Pilot Rescued",
]

LIMIT = 1024 * 1024    # 1 MiB size cap for the finished image


def font_at(size):
    return ImageFont.truetype(FONT_FILE, size)


def shrink_to_fit(draw, text, width, start, floor=20):
    """Largest font size in [floor, start] whose text fits `width`."""
    size = start
    while size > floor and draw.textlength(text, font=font_at(size)) > width:
        size -= 2
    return font_at(size)


def wrap_caption(draw, text, width, start=29, floor=20):
    """Greedy word-wrap of `text` into at most two lines.

    Tries the starting size first and steps the font down until the wrap
    needs no more than two lines. Returns (font, lines).
    """
    words = text.split()
    size = start
    while True:
        font = font_at(size)
        lines, current = [], ""
        for word in words:
            candidate = (current + " " + word).strip()
            if current and draw.textlength(candidate, font=font) > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        if len(lines) <= 2 or size <= floor:
            return font, lines
        size -= 1


def draw_masthead(canvas):
    draw = ImageDraw.Draw(canvas)
    title_font = shrink_to_fit(draw, TITLE, SIZE - 80, 64)
    title_w = draw.textlength(TITLE, font=title_font)
    draw.text(((SIZE - title_w) / 2, 16), TITLE, font=title_font, fill=WHITE)

    date_font = font_at(29)
    date_w = draw.textlength(DATE_LINE, font=date_font)
    draw.text(((SIZE - date_w) / 2, 92), DATE_LINE, font=date_font, fill=PALE)

    draw.rectangle([0, HEADER_H - RULE_H, SIZE, HEADER_H], fill=RED)


def place_artwork(canvas):
    """Scale the collage to full width, centre-crop it, paste it in.

    Returns the panel row boundaries (top edges plus the bottom edge) in
    pasted-image coordinates, derived from the scaled-but-uncropped
    geometry so the caption bars land on the true panel edges.
    """
    art = Image.open(ARTWORK).convert("RGB")
    scaled_h = round(art.height * SIZE / art.width)
    art = art.resize((SIZE, scaled_h), Image.LANCZOS)
    top = (scaled_h - BODY_H) // 2
    canvas.paste(art.crop((0, top, SIZE, top + BODY_H)), (0, HEADER_H))

    edges = []
    for i in range(ROWS + 1):
        y = i * scaled_h / ROWS - top
        edges.append(min(max(y, 0), BODY_H))
    return edges


def draw_captions(canvas, row_edges):
    """Paint the caption bars on an overlay, then the headline text."""
    col_edges = [0, SIZE // COLS, SIZE]
    overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    painter = ImageDraw.Draw(overlay)
    pending = []  # (x, y, line, font) to draw after compositing

    probe = ImageDraw.Draw(canvas)  # measuring only; nothing is drawn on it
    for index, caption in enumerate(CAPTIONS):
        row, col = divmod(index, COLS)
        left, right = col_edges[col], col_edges[col + 1]
        bottom = HEADER_H + row_edges[row + 1]
        pad = 14
        font, lines = wrap_caption(probe, caption, (right - left) - 2 * pad)
        step = font.size + 7
        bar_h = step * len(lines) + 16
        painter.rectangle([left, bottom - bar_h, right, bottom], fill=BAR_FILL)
        y = bottom - bar_h + 8
        for line in lines:
            pending.append((left + pad, y, line, font))
            y += step

    merged = Image.alpha_composite(canvas.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(merged)
    for x, y, line, font in pending:
        draw.text((x, y), line, font=font, fill=WHITE)
    return merged.convert("RGB")


def save_within_cap(image):
    image.save(TARGET, optimize=True)
    if os.path.getsize(TARGET) <= LIMIT:
        return
    for colours in (256, 192, 128):
        image.quantize(colors=colours, method=Image.MEDIANCUT).save(
            TARGET, optimize=True)
        if os.path.getsize(TARGET) <= LIMIT:
            return


def main():
    canvas = Image.new("RGB", (SIZE, SIZE), NAVY)
    draw_masthead(canvas)
    row_edges = place_artwork(canvas)
    finished = draw_captions(canvas, row_edges)
    save_within_cap(finished)
    print("wrote", TARGET, os.path.getsize(TARGET), "bytes")


if __name__ == "__main__":
    main()
