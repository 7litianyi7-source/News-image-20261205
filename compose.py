#!/usr/bin/env python3
"""Compose the final 1024x1024 entry image (asset.png) from collage.webp.

Layout:
  - Top masthead band (~140 px), dark navy, with the title and date.
  - Below it, the six-panel collage cropped to fill 1024x884.
  - Each panel gets a semi-transparent black caption bar at its bottom
    with a white bold English headline.
Output is written to asset.png next to this script and kept <= 1 MiB.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "collage.webp")
OUT = os.path.join(HERE, "asset.png")

W = 1024
H = 1024
MASTHEAD_H = 140
ACCENT_H = 5
AREA_H = H - MASTHEAD_H  # 884

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (13, 17, 27)
ACCENT = (176, 36, 50)
WHITE = (255, 255, 255)
SUBTITLE = (198, 204, 216)

HEADLINES = [
    "UKRAINE \u2014 Russia's Night Barrage: 123 Drones, 25 Missiles",
    "CHINA \u2014 Fujian Tunnel Fire Kills 26",
    "PAKISTAN \u2014 Mine Siege Ends, Hostages Freed",
    "RUSSIA \u2014 Blast at Nuclear Centre Kills 5",
    "U.S. \u2014 Fort Hood Shooter Executed",
    "HORMUZ \u2014 F-16 Crashes, Pilot Rescued",
]

MAX_BYTES = 1024 * 1024  # 1 MiB


def fit_font(draw, text, max_width, start_size, min_size=20):
    """Largest bold font (<= start_size) whose text fits on one line."""
    size = start_size
    while size > min_size:
        font = ImageFont.truetype(FONT_PATH, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(FONT_PATH, min_size)


def wrap_headline(draw, text, max_width, start_size=29):
    """Wrap a headline into at most 2 lines, shrinking the font if needed."""
    size = start_size
    while size >= 20:
        font = ImageFont.truetype(FONT_PATH, size)
        words = text.split()
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=font) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        if len(lines) <= 2:
            return font, lines
        size -= 1
    return ImageFont.truetype(FONT_PATH, 20), lines


def main():
    canvas = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(canvas)

    # --- masthead ------------------------------------------------------
    title = "THE WORLD IN A DAY"
    title_font = fit_font(draw, title, W - 80, 64)
    tw = draw.textlength(title, font=title_font)
    draw.text(((W - tw) / 2, 16), title, font=title_font, fill=WHITE)

    subtitle = "Saturday, 5 December 2026"
    sub_font = ImageFont.truetype(FONT_PATH, 29)
    sw = draw.textlength(subtitle, font=sub_font)
    draw.text(((W - sw) / 2, 92), subtitle, font=sub_font, fill=SUBTITLE)

    draw.rectangle([0, MASTHEAD_H - ACCENT_H, W, MASTHEAD_H], fill=ACCENT)

    # --- collage, cropped to fill 1024 x 884 ---------------------------
    collage = Image.open(SRC).convert("RGB")
    scale = W / collage.width
    scaled_h = round(collage.height * scale)
    collage = collage.resize((W, scaled_h), Image.LANCZOS)
    crop_top = (scaled_h - AREA_H) // 2
    collage = collage.crop((0, crop_top, W, crop_top + AREA_H))
    canvas.paste(collage, (0, MASTHEAD_H))

    # Panel boundaries inside the pasted collage area: the source grid is
    # 2 cols x 3 rows of equal cells in the *scaled* (pre-crop) image.
    col_bounds = [0, W // 2, W]
    row_bounds = []
    for i in range(4):
        y = i * scaled_h / 3 - crop_top
        row_bounds.append(min(max(y, 0), AREA_H))

    # --- caption bars ----------------------------------------------------
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    texts = []  # (x, y, line, font)
    for idx, headline in enumerate(HEADLINES):
        r, c = divmod(idx, 2)
        x0, x1 = col_bounds[c], col_bounds[c + 1]
        y1 = MASTHEAD_H + row_bounds[r + 1]
        pad = 14
        font, lines = wrap_headline(draw, headline, (x1 - x0) - 2 * pad)
        line_h = font.size + 7
        bar_h = line_h * len(lines) + 16
        odraw.rectangle([x0, y1 - bar_h, x1, y1], fill=(0, 0, 0, 168))
        ty = y1 - bar_h + 8
        for line in lines:
            texts.append((x0 + pad, ty, line, font))
            ty += line_h
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(canvas)
    for x, y, line, font in texts:
        draw.text((x, y), line, font=font, fill=WHITE)

    # --- save, enforcing the 1 MiB cap -----------------------------------
    final = canvas.convert("RGB")
    final.save(OUT, optimize=True)
    if os.path.getsize(OUT) > MAX_BYTES:
        for colors in (256, 192, 128):
            q = final.quantize(colors=colors, method=Image.MEDIANCUT)
            q.save(OUT, optimize=True)
            if os.path.getsize(OUT) <= MAX_BYTES:
                break
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
