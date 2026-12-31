"""Makes the hub's screenshot variants from the JPEGs in static/img/shots/.

For each <name>.jpg it writes, next to it:
  <name>-<w>.avif / .webp / .jpg    the whole screen at each width in WIDTHS (at most the source's)
  <name>-phone.avif / .webp / .jpg  the readable crop shown on phones (CROPS), at its own size

Pillow is not a dependency of the site, so run it in a throwaway container:

  docker run --rm -v "$PWD":/app -w /app python:3.12-slim \
    sh -c "pip install -q 'pillow>=11.3' && python scripts/make_shots.py"

Re-run it whenever a screenshot changes, and commit the results.
"""

from pathlib import Path

from PIL import Image

SHOTS = Path(__file__).resolve().parent.parent / "static" / "img" / "shots"
WIDTHS = (720, 1440)
# The part of each screen a phone shows: (left, top, right, bottom) in the source's pixels.
CROPS = {
    "xref": (300, 140, 1140, 700),
    "orvel": (805, 290, 1410, 615),
    "ginkgo": (80, 260, 1180, 1020),
    "tetherops": (0, 400, 720, 740),
    "sudoku": (195, 310, 680, 630),
    "chess": (772, 164, 1416, 550),
}


def save(img, stem):
    img.save(f"{stem}.avif", quality=60, speed=4)
    img.save(f"{stem}.webp", quality=80, method=6)
    img.convert("RGB").save(f"{stem}.jpg", quality=82, optimize=True, progressive=True)


def main():
    for src in sorted(SHOTS.glob("*.jpg")):
        name = src.stem
        if "-" in name:
            continue  # a variant made by this script
        img = Image.open(src).convert("RGB")
        for w in WIDTHS:
            w = min(w, img.width)
            h = round(img.height * w / img.width)
            save(img.resize((w, h), Image.LANCZOS), SHOTS / f"{name}-{w}")
        if name in CROPS:
            save(img.crop(CROPS[name]), SHOTS / f"{name}-phone")
        print(name, img.size)


if __name__ == "__main__":
    main()
