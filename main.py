"""make.fun bounty entry: "Sum up 5 December's world news in one image".

Running this program writes the finished entry image to /output/entry.png.

The image itself ships inside this repository as plain text: asset_data.py
holds its bytes base64-encoded, split into 76-character chunks (the binary
PNG cannot travel through the text-only snapshot push used to publish the
repo). Here we simply join the chunks, decode them and write the resulting
bytes out untouched, so the output is byte-for-byte identical on every
run, on any machine. Standard library only; no network access.
"""

import base64
import os

from asset_data import BASE64_CHUNKS

OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def entry_image_bytes() -> bytes:
    """Rebuild the exact PNG bytes from the base64 chunks in asset_data."""
    return base64.b64decode("".join(BASE64_CHUNKS))


def main() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    with open(out_path, "wb") as fh:
        fh.write(entry_image_bytes())


if __name__ == "__main__":
    main()
