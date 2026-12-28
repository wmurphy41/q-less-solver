"""Rules evaluated from final cells only, independent of placement history."""
from collections import Counter
from dataclasses import dataclass
from string import ascii_letters, ascii_uppercase


def normalize(entries):
    if len(entries) != 12 or any(not isinstance(c, str) or len(c) != 1 or c not in ascii_letters
                                 for c in entries):
        raise ValueError("Expected exactly twelve A-Z letters")
    return "".join(entries).upper()


@dataclass(frozen=True)
class Word:
    direction: str
    row: int
    column: int
    text: str


@dataclass(frozen=True)
class Board:
    rows: int
    columns: int
    cells: tuple[tuple[int, int, str], ...]
    words: tuple[Word, ...]


def validate(entries, cells, vocabulary):
    return check_grid(normalize(entries), cells, vocabulary)


def check_grid(letters, cells, vocabulary):
    """Also accepts smaller inventories for exhaustive test comparisons."""
    grid = {}
    for r, c, ch in cells:
        if (type(r) is not int or type(c) is not int or (r, c) in grid
                or not isinstance(ch, str) or len(ch) != 1 or ch not in ascii_uppercase):
            return None
        grid[r, c] = ch
    if not grid or Counter(grid.values()) != Counter(letters):
        return None

    seen = set()
    todo = [next(iter(grid))]
    while todo:
        r, c = todo.pop()
        if (r, c) in seen:
            continue
        seen.add((r, c))
        todo.extend(p for p in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)) if p in grid)
    if len(seen) != len(grid):
        return None

    top = min(r for r, c in grid)
    left = min(c for r, c in grid)
    ordered = sorted(grid)
    covered = set()
    words = []
    for direction, dr, dc in (("across", 0, 1), ("down", 1, 0)):
        for r, c in ordered:
            if (r-dr, c-dc) in grid:
                continue
            run = []
            y, x = r, c
            while (y, x) in grid:
                run.append((y, x))
                y, x = y+dr, x+dc
            if len(run) == 1:
                continue
            text = "".join(grid[p] for p in run)
            if len(text) < 3 or text not in vocabulary:
                return None
            covered.update(run)
            words.append(Word(direction, r-top, c-left, text))
    if covered != seen:
        return None
    cells = tuple((r-top, c-left, grid[r, c]) for r, c in ordered)
    return Board(max(seen)[0]-top+1, max(c for r, c in seen)-left+1, cells, tuple(words))
