"""Write table/squares.json from geometry.py: every square's box and centre, keyed "board:lane:index"."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry  # noqa: E402


def build() -> dict:
    squares = {}
    for board, lanes in geometry.BOARDS.items():
        for lane in lanes:
            for index in range(geometry.lane_length(board, lane)):
                squares[f"{board}:{lane}:{index}"] = {
                    "box": [round(v, 5) for v in geometry.square_box(board, lane, index)],
                    "centre": [round(v, 5) for v in geometry.square_center(board, lane, index)],
                }
    return squares


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "squares.json"
    data = build()
    out.write_text(json.dumps(data), encoding="utf-8")
    print(f"wrote {len(data)} squares to {out}")
