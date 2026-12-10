"""Two optimal graph searches with comparable measurements."""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from time import perf_counter

from puzzle import Board, GOAL, is_solvable, manhattan, neighbors, validate


@dataclass
class Result:
    """Store the complete path, expanded-state count and wall time."""

    path: list[Board]
    expanded: int
    seconds: float

    @property
    def moves(self) -> int:
        """Count edges between the start and goal boards."""
        return len(self.path) - 1


def check_start(start: Board) -> None:
    """Reject malformed or unreachable boards before searching."""
    validate(start)
    if not is_solvable(start):
        raise ValueError("Unsolvable board: inversion count is odd.")


def finish(parent: dict, expanded: int, started: float) -> Result:
    """Follow parent links from the goal, then reverse the path."""
    path = []
    board = GOAL
    while board is not None:
        path.append(board)
        board = parent[board]
    path.reverse()
    return Result(path, expanded, perf_counter() - started)


def bfs(start: Board) -> Result:
    """Search by distance from start using a first-in, first-out queue."""
    check_start(start)
    started = perf_counter()
    frontier = deque([start])
    parent = {start: None}
    expanded = 0
    while frontier:
        board = frontier.popleft()
        if board == GOAL:
            return finish(parent, expanded, started)
        expanded += 1
        for child in neighbors(board):
            if child not in parent:
                parent[child] = board
                frontier.append(child)
    raise RuntimeError("Search exhausted on a solvable board.")


def astar(start: Board) -> Result:
    """Search by moves so far plus Manhattan distance to the goal."""
    check_start(start)
    started = perf_counter()
    order = count()
    h = manhattan(start)
    frontier = [(h, h, next(order), 0, start)]
    parent = {start: None}
    best_cost = {start: 0}
    expanded = 0
    while frontier:
        _, _, _, cost, board = heappop(frontier)
        if cost != best_cost[board]:
            continue
        if board == GOAL:
            return finish(parent, expanded, started)
        expanded += 1
        for child in neighbors(board):
            new_cost = cost + 1
            if new_cost < best_cost.get(child, float("inf")):
                best_cost[child] = new_cost
                parent[child] = board
                h = manhattan(child)
                # Smaller h breaks ties, then insertion order.
                entry = (new_cost + h, h, next(order), new_cost, child)
                heappush(frontier, entry)
    raise RuntimeError("Search exhausted on a solvable board.")
