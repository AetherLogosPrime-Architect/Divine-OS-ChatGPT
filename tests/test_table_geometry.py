"""The square map must agree with the referee's own board, or a token would be drawn on the wrong square."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the referee's code, from any working folder
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "table"))
import geometry  # noqa: E402

from engine.main_board import MAIN_BRIDGES, MAIN_LANES  # noqa: E402

BOARDS = list(geometry.BOARDS)


def test_all_three_boards_are_mapped():
    assert BOARDS == ["main", "second", "jail"]
    for board in BOARDS:
        assert (Path(__file__).resolve().parent.parent / "assets_original" / geometry.PICTURES[board]).exists()


def test_every_board_picture_in_the_assets_is_mapped_or_named_as_not_a_playing_board():
    # I once took the first board I saw for the only one. A new "*Board.png" in the assets now fails here until it is
    # mapped, or named below as a card-pile board (where cards are drawn and discarded, not where tokens walk).
    not_main_boards = {"DrawBoard.png", "DiscardBoard.png"}
    assets = Path(__file__).resolve().parent.parent / "assets_original"
    found = {p.name for p in assets.glob("*Board.png")}
    assert found - not_main_boards == set(geometry.PICTURES.values())


def test_the_first_board_has_the_same_lane_lengths_as_the_referee():
    for lane, length in MAIN_LANES.items():
        assert geometry.lane_length("main", lane) == length


def test_the_second_board_lanes_are_longer_by_two_squares_a_side_per_ring_step():
    # outer 17 side cells, then 13, 9, 5 (the picture shows these; the referee has no second board yet)
    assert [geometry.lane_length("second", lane) for lane in ("outer", "middle", "third", "core")] == [72, 56, 40, 24]


@pytest.mark.parametrize("board", BOARDS)
def test_index_zero_is_the_bottom_right_corner_of_every_ring(board):
    for lane, ring in geometry.BOARDS[board].items():
        left, top, right, bottom = geometry.square_box(board, lane, 0)
        assert right == pytest.approx(ring[2] / geometry.VIEW)
        assert bottom == pytest.approx(ring[3] / geometry.VIEW)


@pytest.mark.parametrize("board", BOARDS)
def test_the_four_corners_sit_in_the_four_corners(board):
    for lane in geometry.BOARDS[board]:
        quarter = geometry.lane_length(board, lane) // 4
        cx = [geometry.square_center(board, lane, i * quarter) for i in range(4)]
        assert cx[0][0] > 0.5 and cx[0][1] > 0.5  # bottom right
        assert cx[1][0] < 0.5 and cx[1][1] > 0.5  # bottom left
        assert cx[2][0] < 0.5 and cx[2][1] < 0.5  # top left
        assert cx[3][0] > 0.5 and cx[3][1] < 0.5  # top right


@pytest.mark.parametrize("board", BOARDS)
def test_squares_in_one_lane_do_not_overlap(board):
    for lane in geometry.BOARDS[board]:
        boxes = [geometry.square_box(board, lane, i) for i in range(geometry.lane_length(board, lane))]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1 :]:
                overlap_w = min(a[2], b[2]) - max(a[0], b[0])
                overlap_h = min(a[3], b[3]) - max(a[1], b[1])
                assert not (overlap_w > 1e-6 and overlap_h > 1e-6), (board, lane, a, b)


def test_both_ends_of_a_first_board_bridge_are_near_each_other():
    # a Transit Station is one crossing between two lanes, so its two ends sit on the same line of the picture
    for (lane_a, idx_a), (lane_b, idx_b) in MAIN_BRIDGES:
        ax, ay = geometry.square_center("main", lane_a, idx_a)
        bx, by = geometry.square_center("main", lane_b, idx_b)
        assert min(abs(ax - bx), abs(ay - by)) < 0.03, ((lane_a, idx_a), (lane_b, idx_b))


def test_the_second_and_jail_boards_spine_squares_line_up_across_rings():
    # the crossings (Transit Stations, Cell Blocks) sit in the middle of each side, so the spine squares of each ring
    # on that side share a line
    for board in ("second", "jail"):
        for side in range(4):
            spines = []
            for lane, ring in geometry.BOARDS[board].items():
                cells = ring[5]
                index = side * (cells + 1) + (cells + 1) // 2
                spines.append(geometry.square_center(board, lane, index))
            along = [c[0] if side in (0, 2) else c[1] for c in spines]
            assert max(along) - min(along) < 0.02, (board, side, along)


def test_the_jail_board_has_two_rings_of_forty_and_twenty_four_squares():
    assert [geometry.lane_length("jail", lane) for lane in ("outer", "inner")] == [40, 24]


def test_the_squares_file_the_page_reads_is_exactly_what_the_geometry_builds():
    # the page reads squares.json, not geometry.py, so a hand edit of the file (or a forgotten rebuild after a change to
    # the geometry) would move a token on screen while every other test stayed green. This pins the file to its source.
    import json

    import build_squares  # noqa: E402

    on_disk = json.loads((Path(__file__).resolve().parent.parent / "table" / "squares.json").read_text(encoding="utf-8"))
    assert on_disk == build_squares.build()


@pytest.mark.parametrize("board", BOARDS)
def test_an_index_outside_every_lane_of_every_board_is_refused_on_both_sides_of_the_edge(board):
    for lane in geometry.BOARDS[board]:
        length = geometry.lane_length(board, lane)
        geometry.square_box(board, lane, 0)
        geometry.square_box(board, lane, length - 1)  # the last square is real
        with pytest.raises(ValueError):
            geometry.square_box(board, lane, length)  # one past it is not
        with pytest.raises(ValueError):
            geometry.square_box(board, lane, -1)  # nor is one before zero
