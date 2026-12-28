import sys

from .solver.validation import normalize
from .solver.worker import WorkerError, worker


def display(result):
    print(f"{result.dictionary} | {result.seconds:.3f}s search")
    if result.status == "timeout":
        print("No solution found within the 10-second time limit. Try again.")
        return 3
    if result.status == "exhausted":
        print("No solution exists in this dictionary under Q-less v1 rules.")
        return 1
    board = result.board
    grid = [["."] * board.columns for _ in range(board.rows)]
    for r, c, letter in board.cells:
        grid[r][c] = letter
    for line in grid:
        print("".join(line))
    for direction in ("across", "down"):
        print(direction.title(), ", ".join(w.text for w in board.words if w.direction == direction))
    return 0


def main(args):
    try:
        letters = normalize(args[0] if len(args) == 1 else "")
    except ValueError:
        print("Usage: python -m backend.solve CDEHKLLNORST (exactly twelve A-Z letters)", file=sys.stderr)
        return 2
    print("Solving...", file=sys.stderr)
    try:
        with worker() as request:
            return display(request(letters))
    except WorkerError:
        print("Solver unavailable. Check dictionary files and retry.", file=sys.stderr)
        return 4
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
