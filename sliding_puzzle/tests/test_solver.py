"""Regression tests for board rules, optimality and comparison metrics."""

import unittest
from collections import deque

from puzzle import (
    EXAMPLE, GOAL, is_solvable, manhattan, neighbors, parse_board,
    random_board,
)
from search import astar, bfs


class PuzzleTests(unittest.TestCase):
    """Exercise the public board operations and both solvers."""

    def test_entry(self):
        """Accept common separators and reject missing or duplicate tiles."""
        self.assertEqual(parse_board("1, 2, 3, 4, 5, 6, 7, 8, 0"), GOAL)
        for bad in ["", "x 1 2", "1 2 3 4 5 6 7 8 8", "1 2 3 4 5 6 7 8 9"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_board(bad)

    def test_edges(self):
        """A blank in a corner has two options and cannot wrap around."""
        actual = {child.index(0) for child in neighbors(GOAL)}
        self.assertEqual(actual, {5, 7})
        self.assertEqual(len(list(neighbors(EXAMPLE))), 4)

    def test_unsolvable(self):
        """Reject an odd permutation for either search."""
        bad = (2, 1, 3, 4, 5, 6, 7, 8, 0)
        self.assertFalse(is_solvable(bad))
        for solver in (astar, bfs):
            with self.assertRaisesRegex(ValueError, "Unsolvable"):
                solver(bad)

    def test_goal(self):
        """An already-solved board requires zero expansions or moves."""
        self.assertEqual(manhattan(GOAL), 0)
        for solver in (astar, bfs):
            result = solver(GOAL)
            self.assertEqual(result.path, [GOAL])
            self.assertEqual(result.expanded, 0)

    def test_random_boards(self):
        """Random examples must satisfy the input and parity rules."""
        for _ in range(30):
            board = random_board()
            self.assertCountEqual(board, GOAL)
            self.assertNotEqual(board, GOAL)
            self.assertTrue(is_solvable(board))

    def test_known_distances(self):
        """Check every returned move, including a 31-move benchmark."""
        hardest = (8, 6, 7, 2, 5, 4, 3, 0, 1)
        for start, distance in [(EXAMPLE, 20), (hardest, 31)]:
            for solver in (bfs, astar):
                with self.subTest(solver=solver.__name__, start=start):
                    result = solver(start)
                    self.assertEqual(result.moves, distance)
                    self.assertEqual(result.path[0], start)
                    self.assertEqual(result.path[-1], GOAL)
                    for before, after in zip(result.path, result.path[1:]):
                        self.assertIn(after, neighbors(before))

    def test_shallow_distances(self):
        """Verify both solvers against reverse distances through depth five."""
        pending = deque([(GOAL, 0)])
        seen = {GOAL}
        while pending:
            board, depth = pending.popleft()
            self.assertLessEqual(manhattan(board), depth)
            for solver in (bfs, astar):
                self.assertEqual(solver(board).moves, depth)
            if depth < 5:
                for child in neighbors(board):
                    if child not in seen:
                        seen.add(child)
                        pending.append((child, depth + 1))
