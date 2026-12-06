# The World in a Day — 5 December 2026

A make.fun "news-image" bounty entry: one 1024x1024 image summing up the
world news of Saturday, 5 December 2026 — a masthead over six illustrated
panels, each with its headline: Ukraine, the Fujian tunnel fire, the Reko
Diq mine siege, the Sarov nuclear-centre blast, the Fort Hood execution,
and the F-16 crash near Hormuz.

## Running the entry

    python3 main.py

`main.py` writes the image to `/output/entry.png`. It uses only the
Python standard library and no network, and every run produces exactly
the same bytes.

## How the image ships as text

The repository is published through a text-only snapshot push, so the PNG
cannot be stored as a binary file. Instead:

- `asset_data.py` holds the image bytes base64-encoded, split into
  76-character chunks in a `BASE64_CHUNKS` list. It is generated — do not
  edit it by hand.
- `main.py` joins the chunks, base64-decodes them and writes the PNG out
  unchanged.

## Rebuilding the artwork

- `compose.py` builds `asset.png` from the panel artwork in
  `collage.webp`: it draws the masthead, scales and centre-crops the 2x3
  panel grid to fill the frame, and adds a caption bar with the headline
  to each panel, keeping the result at or under 1 MiB. (Build-time tool;
  requires Pillow.)
- `gen_asset_data.py` regenerates `asset_data.py` from `asset.png` after
  a recompose.

## License

MIT — see `LICENSE`.
