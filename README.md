# The World in a Day — 5 December 2026

A make.fun "news-image" bounty entry: one 1024x1024 image summing up the
world news of Saturday, 5 December 2026.

Run it with `python3 main.py` — it writes the image to `/output/entry.png`.
The image bytes are stored as base64 text in `asset_data.py`; `main.py`
decodes them and writes the PNG out unchanged (standard library only, no
network), so every run produces exactly the same bytes. `compose.py` is the
script that originally composed the image from its illustrated panels.
