"""make.fun bounty entry: sum up 5 December 2026 world news in one image.

Writes the entry image to /output/entry.png. The image bytes are stored as
base64 text in asset_data.py; this program decodes them and writes the PNG
out unchanged, so every run produces exactly the same bytes. Standard
library only, no network.
"""

import base64
import os

from asset_data import BASE64_CHUNKS


def main() -> None:
    data = base64.b64decode("".join(BASE64_CHUNKS))
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
