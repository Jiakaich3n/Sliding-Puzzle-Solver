"""Board rules for the classic 3 by 3 sliding puzzle."""

from collections.abc import Iterator
from random import sample

Board = tuple[int, ...]
GOAL: Board = (1, 2, 3, 4, 5, 6, 7, 8, 0)
EXAMPLE: Board = (7, 2, 4, 5, 0, 6, 8, 3, 1)


def validate(board: Board) -> None:
    """Require exactly one copy of each number from zero through eight."""
    if len(board) != 9 or set(board) != set(GOAL):
        raise ValueError("Enter every digit from 0 to 8 exactly once.")


def parse_board(text: str) -> Board:
    """Read nine numbers separated by spaces or commas, in row order."""
    try:
        board = tuple(int(token) for token in text.replace(",", " ").split())
    except ValueError as exc:
        raise ValueError("Use numbers separated by spaces or commas.") from exc
    validate(board)
    return board


def is_solvable(board: Board) -> bool:
    """Return whether a valid board has even inversion parity."""
    tiles = [tile for tile in board if tile]
    inversions = sum(a > b for i, a in enumerate(tiles) for b in tiles[i + 1:])
    return inversions % 2 == 0


def neighbors(board: Board) -> Iterator[Board]:
    """Yield legal boards in blank-up, down, left, right order."""
    blank = board.index(0)
    row, col = divmod(blank, 3)
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        r, c = row + dr, col + dc
        if 0 <= r < 3 and 0 <= c < 3:
            other = 3 * r + c
            tiles = list(board)
            tiles[blank], tiles[other] = tiles[other], tiles[blank]
            yield tuple(tiles)


def manhattan(board: Board) -> int:
    """Sum each numbered tile's distance from its goal cell."""
    total = 0
    for index, tile in enumerate(board):
        if tile:
            row, col = divmod(index, 3)
            goal_row, goal_col = divmod(tile - 1, 3)
            total += abs(row - goal_row) + abs(col - goal_col)
    return total


def random_board() -> Board:
    """Draw a solvable, non-goal board uniformly by rejection sampling."""
    while True:
        board = tuple(sample(GOAL, len(GOAL)))
        if board != GOAL and is_solvable(board):
            return board
