"""Launch a desktop comparison of breadth-first search and A*."""

import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk

from puzzle import EXAMPLE, parse_board, random_board
from search import astar, bfs, check_start

INK = "#19312f"
TEAL = "#186c5e"
PAPER = "#f7f7f1"


def compare(board):
    """Run both searches sequentially on the same board."""
    return {"BFS": bfs(board), "A*": astar(board)}


class PuzzleApp:
    """Manage puzzle entry, background search and path playback."""

    def __init__(self, root):
        """Build the interface and load the reproducible demo board."""
        self.root = root
        root.title("Sliding Puzzle | Search Explorer")
        root.configure(bg=PAPER)
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.results = {}
        self.step = 0
        self.timer = None
        self.future = None
        self.entry = tk.StringVar()
        self.algorithm = tk.StringVar(value="A*")
        self.status = tk.StringVar()
        self.counter = tk.StringVar()
        self.build_interface()
        self.entry.trace_add("write", self.input_changed)
        self.set_board(EXAMPLE)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def build_interface(self):
        """Lay out the board, search measurements and playback controls."""
        frame = tk.Frame(self.root, bg=PAPER, padx=22, pady=18)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        tk.Label(frame, text="Sliding puzzle", font=("Helvetica", 24, "bold"),
                 bg=PAPER, fg=INK).grid(row=0, column=0, columnspan=2,
                                        sticky="w")
        self.canvas = tk.Canvas(frame, width=258, height=258, bg=PAPER,
                                highlightthickness=0)
        self.canvas.grid(row=1, column=0, rowspan=2, padx=(0, 18), pady=12)

        setup = ttk.LabelFrame(frame, text="Starting board", padding=10)
        setup.grid(row=1, column=1, sticky="ew", pady=(8, 4))
        ttk.Label(setup, text="Enter tiles by row. Use 0 for the blank.").pack(
            anchor="w")
        self.field = ttk.Entry(setup, textvariable=self.entry, width=35)
        self.field.pack(fill="x", pady=5)
        self.field.bind("<Return>", lambda event: self.solve())
        actions = ttk.Frame(setup)
        actions.pack(anchor="w")
        self.inputs = [self.field]
        for label, callback in [
            ("Compare", self.solve),
            ("Example", lambda: self.set_board(EXAMPLE)),
            ("Random", lambda: self.set_board(random_board())),
        ]:
            button = ttk.Button(actions, text=label, command=callback)
            button.pack(side="left", padx=(0, 3))
            self.inputs.append(button)

        box = ttk.LabelFrame(frame, text="Search results", padding=10)
        box.grid(row=2, column=1, sticky="ew", pady=4)
        self.values = {}
        headings = ("Search", "Moves", "Expanded", "Time (ms)")
        for col, title in enumerate(headings):
            ttk.Label(box, text=title).grid(row=0, column=col, padx=5)
        for row, name in enumerate(("BFS", "A*"), 1):
            ttk.Label(box, text=name).grid(row=row, column=0)
            self.values[name] = [tk.StringVar(value="—") for _ in range(3)]
            for col, value in enumerate(self.values[name], 1):
                ttk.Label(box, textvariable=value).grid(row=row, column=col)

        playback = ttk.Frame(frame, padding=7)
        playback.grid(row=3, column=0, columnspan=2, sticky="ew")
        ttk.Label(playback, text="Path").pack(side="left", padx=(0, 4))
        self.picker = ttk.Combobox(
            playback, values=("A*", "BFS"), width=4,
            textvariable=self.algorithm, state="readonly",
        )
        self.picker.pack(side="left", padx=(0, 8))
        self.picker.bind("<<ComboboxSelected>>", self.reset_playback)
        self.back = ttk.Button(playback, text="Previous",
                               command=lambda: self.move(-1))
        self.play = ttk.Button(playback, text="Play", command=self.toggle)
        self.next = ttk.Button(playback, text="Next",
                               command=lambda: self.move(1))
        for button in (self.back, self.play, self.next):
            button.pack(side="left", padx=2)
        ttk.Label(playback, textvariable=self.counter).pack(side="right")
        self.note = tk.Label(frame, textvariable=self.status, anchor="w",
                             wraplength=560, justify="left", bg=PAPER, fg=INK)
        self.note.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    def set_board(self, board):
        """Copy a preset or random arrangement into the editable input."""
        self.entry.set(" ".join(map(str, board)))

    def input_changed(self, *_):
        """Invalidate old search results and preview the current input."""
        self.stop()
        self.results.clear()
        self.step = 0
        for row in self.values.values():
            for value in row:
                value.set("—")
        self.status.set("Goal: 1 2 3 / 4 5 6 / 7 8 blank.")
        try:
            board = parse_board(self.entry.get())
        except ValueError as exc:
            self.status.set(str(exc))
            board = None
        self.draw(board)
        self.controls()

    def draw(self, board):
        """Render numbered tiles, highlighting the last tile moved."""
        self.canvas.delete("all")
        prior_blank = -1
        if self.results and self.step:
            path = self.results[self.algorithm.get()].path
            prior_blank = path[self.step - 1].index(0)
        for i in range(9):
            tile = board[i] if board is not None else 0
            x, y = (i % 3) * 86, (i // 3) * 86
            color = TEAL if i == prior_blank else INK
            self.canvas.create_rectangle(
                x + 2, y + 2, x + 82, y + 82,
                outline="", fill=color if tile else "#dfe5db",
            )
            if tile:
                self.canvas.create_text(
                    x + 42, y + 42, text=str(tile), fill="white",
                    font=("Helvetica", 27, "bold"),
                )

    def solve(self):
        """Validate the board and search off the GUI thread."""
        if self.future is not None:
            return
        self.input_changed()
        try:
            board = parse_board(self.entry.get())
            check_start(board)
        except ValueError as exc:
            self.status.set(str(exc))
            return
        for widget in self.inputs:
            widget.state(["disabled"])
        self.status.set("Comparing both searches…")
        self.future = self.executor.submit(compare, board)
        self.root.after(30, self.collect)

    def collect(self):
        """Transfer finished results to Tk on the main thread."""
        if not self.future.done():
            self.root.after(30, self.collect)
            return
        try:
            self.results = self.future.result()
        except Exception as exc:
            self.status.set(f"Search failed: {exc}")
            return
        finally:
            self.future = None
            for widget in self.inputs:
                widget.state(["!disabled"])
        for name, result in self.results.items():
            metrics = (result.moves, f"{result.expanded:,}",
                       f"{1000 * result.seconds:.2f}")
            for value, metric in zip(self.values[name], metrics):
                value.set(metric)
        if self.results["BFS"].moves:
            self.status.set("Select a path, then press Play or Next.")
        else:
            self.status.set("This board is already at the goal.")
        self.reset_playback()

    def reset_playback(self, *_):
        """Return the selected algorithm to its initial board."""
        self.stop()
        self.step = 0
        self.refresh()

    def controls(self):
        """Enable only the playback actions available at this position."""
        result = self.results.get(self.algorithm.get())
        end = result.moves if result else 0
        self.counter.set(f"Move {self.step} / {end}" if result else "")
        for button, enabled in [(self.back, self.step > 0),
                                (self.next, self.step < end),
                                (self.play, end > 0)]:
            button.state(["!disabled" if enabled else "disabled"])
        self.picker.configure(state="readonly" if result else "disabled")
        caption = "Replay" if end and self.step == end else "Play"
        self.play.configure(text="Pause" if self.timer else caption)

    def refresh(self):
        """Draw the active playback frame and update its controls."""
        self.draw(self.results[self.algorithm.get()].path[self.step])
        self.controls()

    def move(self, delta):
        """Pause and move one frame within the path boundaries."""
        self.stop()
        end = self.results[self.algorithm.get()].moves
        self.step = min(end, max(0, self.step + delta))
        self.refresh()

    def stop(self):
        """Cancel any pending animation tick."""
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    def toggle(self):
        """Play, pause or restart the selected solution."""
        if self.timer:
            self.stop()
        else:
            if self.step == self.results[self.algorithm.get()].moves:
                self.step = 0
            self.timer = self.root.after(430, self.tick)
        self.refresh()

    def tick(self):
        """Advance the animation and schedule the following frame."""
        self.step += 1
        self.timer = None
        if self.step < self.results[self.algorithm.get()].moves:
            self.timer = self.root.after(430, self.tick)
        self.refresh()

    def close(self):
        """Stop playback, release worker resources and close the window."""
        self.stop()
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    PuzzleApp(window)
    window.mainloop()
