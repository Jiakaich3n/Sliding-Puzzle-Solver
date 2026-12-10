# Sliding Puzzle Search Explorer

Compare breadth-first search (BFS) and A* on the same 3×3 sliding puzzle.
The desktop app finds both shortest paths, shows how much work each search
did and lets you play either solution one move at a time. Tile 0 is the blank.
The goal in row order is `1 2 3 / 4 5 6 / 7 8 0`.

## Run

Use desktop Python 3.10 or newer with Tkinter. Only the Python standard
library is used. To check Tk on your system, run `python3 -m tkinter`
and close the test window that opens.

In PyCharm, open the extracted **sliding_puzzle** folder, select your local
Python interpreter, open **main.py** and click **Run**.
From a terminal inside that folder, run:

```sh
python3 main.py
```

## Try the demo

1. Keep the default board and click **Compare**. Both algorithms find a
   20-move solution. The results list 55,408 expanded states for BFS and
   91 for A* using this implementation's move order and tie-breaking.
2. Choose **A*** under **Path**. Click **Next** to inspect one move (the
   moved tile turns green), then **Play**. Pause or step backward as needed.
   Choose **BFS** to replay its own solution from the start.
3. Click **Random** for a new solvable board, or enter tiles in row order
   and click **Compare**. Try `1 2 3 4 5 6 0 7 8` for two moves, or
   `1 2 3 4 5 6 8 7 0` for an unreachable board.

## How the program works

- **puzzle.py** represents a board as an immutable tuple. Successors swap
  a neighboring tile into the blank. On this odd-width grid, a legal move
  preserves the parity of the inversion count among numbered tiles.
  The goal has even parity, and exactly the even permutations are reachable.
- **search.py** uses a FIFO queue for BFS. It explores boards in order of
  distance from the start, so reaching the goal gives a shortest path.
  A* uses a priority queue ordered by moves already taken plus Manhattan
  distance. Each move shifts one numbered tile by one cell, so that distance
  never overestimates the remaining moves. Both searches record parent
  boards to reconstruct a legal solution.
- **main.py** collects input, starts the searches on a worker thread and
  renders results and playback using Tkinter. The worker runs the algorithms
  sequentially; only the main thread updates the window.
- **tests/test_solver.py** checks input, reachability, legal moves, optimal
  solutions, random generation and known distances including a 31-move case.

### Reading the comparison

**Moves** counts tile slides on the chosen shortest path. Multiple optimal
paths may exist. **Expanded** counts boards whose neighbors the solver
examined, excluding the goal and stale queue entries. **Time (ms)** measures
search and path reconstruction on your machine, excluding input validation
and rendering. Elapsed times vary between runs. Neighbor order is blank up,
down, left, right. A* breaks equal priorities by smaller remaining Manhattan
distance and then by insertion order.

## Run the tests

From the extracted project folder:

```sh
python3 -m unittest discover -s tests -v
```

## Team Contributions

- **Jiakai Chen — Puzzle Logic and Search Algorithms.** Implemented the board
  rules, solvability check, BFS, and A* search. Added shortest-path
  reconstruction and tracked the number of states expanded by each algorithm.

- **Mingchen Sun — User Interface, Visualization, and Testing.** Built
  the Tkinter interface, connected it to the solvers, and added the results
  table and playback controls. Wrote tests for input validation, solution
  length, and legal moves.



