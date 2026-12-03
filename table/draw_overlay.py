"""Draw every square's box and number onto a board picture so a human (or I) can see whether the map is right.

    python table/draw_overlay.py main|second OUT.png [size]
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets_original"
COLOURS = {"outer": (220, 0, 0), "middle": (0, 90, 255), "third": (0, 150, 0), "core": (170, 0, 200), "inner": (255, 120, 0)}


def main(board: str, out: str, size: int = 1932) -> None:
    img = Image.open(ASSETS / geometry.PICTURES[board]).convert("RGB").resize((size, size))
    draw = ImageDraw.Draw(img)
    for lane in geometry.BOARDS[board]:
        colour = COLOURS[lane]
        for index in range(geometry.lane_length(board, lane)):
            left, top, right, bottom = (v * size for v in geometry.square_box(board, lane, index))
            draw.rectangle((left, top, right, bottom), outline=colour, width=2)
            cx, cy = (left + right) / 2, (top + bottom) / 2
            draw.text((cx - 6, cy - 5), str(index), fill=colour)
    img.save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1932)
