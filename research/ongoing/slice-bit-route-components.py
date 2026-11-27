"""Bitboard route checker for independent streamed certificate replay."""
from functools import lru_cache

WIDTH = 9
FULL_BOARD = (1 << (WIDTH * WIDTH)) - 1
LOW_ROW = (1 << WIDTH) - 1
HIGH_ROW = LOW_ROW << (WIDTH * (WIDTH - 1))
RIGHT_FILE = sum(1 << index for index in range(WIDTH - 1, WIDTH * WIDTH, WIDTH))
AVAILABLE_EAST = FULL_BOARD ^ RIGHT_FILE
AVAILABLE_NORTH = FULL_BOARD ^ HIGH_ROW


def square_index(cell):
    x, y = cell
    return (y - 1) * WIDTH + x - 1


def deletion_masks(edges):
    east = north = 0
    for first, second in edges:
        source, target = sorted((square_index(first), square_index(second)))
        if target - source == 1:
            assert source % WIDTH != WIDTH - 1
            east |= 1 << source
        else:
            assert target - source == WIDTH
            north |= 1 << source
    return east, north


def flood(start, east, north):
    reached = start
    while True:
        expanded = (
            reached
            | ((reached & east) << 1)
            | ((reached >> 1) & east)
            | ((reached & north) << WIDTH)
            | ((reached >> WIDTH) & north)
        )
        if expanded == reached:
            return reached
        reached = expanded


def make_components(base_closed, wall_edges):
    base_east, base_north = deletion_masks(base_closed)
    extra_masks = {key: deletion_masks(edges) for key, edges in wall_edges.items()}

    @lru_cache(maxsize=32768)
    def components(anchors):
        east_removed, north_removed = base_east, base_north
        for anchor in anchors:
            east_wall, north_wall = extra_masks[anchor]
            east_removed |= east_wall
            north_removed |= north_wall
        east = AVAILABLE_EAST & ~east_removed
        north = AVAILABLE_NORTH & ~north_removed
        upper = flood(HIGH_ROW, east, north)
        lower = flood(LOW_ROW, east, north)
        return upper, lower

    return components
