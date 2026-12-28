"""Exhaustive crossing search. A deadline aborts the entire traversal."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from time import perf_counter

from .validation import Board, check_grid, normalize

DIRECTIONS = ((0, 1), (1, 0))
LIMIT = 10


@dataclass(frozen=True)
class Result:
    status: str
    dictionary: str
    seconds: float
    nodes: int
    cached: int
    candidates: int
    board: Board | None = None


class Deadline(Exception):
    pass


def possible(grid, additions, fragments):
    # Any final run covering this fragment must contain it contiguously.
    # A gap can close onto existing cells. Length alone cannot price an extension.
    for r, c in additions:
        for dr, dc in DIRECTIONS:
            y, x = r, c
            while (y-dr, x-dc) in grid:
                y, x = y-dr, x-dc
            fragment = ""
            while (y, x) in grid:
                fragment += grid[y, x]
                y, x = y+dr, x+dc
            if len(fragment) > 1 and fragment not in fragments:
                return False
    return True


def solve(entries, lexicon):
    return search(normalize(entries), lexicon)


def search(letters, lexicon, *, clock=perf_counter, limit=LIMIT, cache_limit=20000, prune=True):
    """Internal entry also permits small, unbounded oracle comparisons."""
    start = clock()
    counts = Counter(letters)
    failed = set()
    nodes = 0
    words = []

    def poll():
        if clock() - start >= limit:
            raise Deadline

    def result(status, board=None):
        elapsed = clock() - start
        if elapsed >= limit:
            status, board = "timeout", None
        return Result(status, lexicon.identity, elapsed, nodes, len(failed), len(words), board)

    def moves(grid, remaining):
        if not grid:
            for word in words:
                for dr, dc in DIRECTIONS:
                    yield {(i*dr, i*dc): ch for i, ch in enumerate(word)}
            return
        for band in sorted(index):
            options = []
            tried = set()
            for (r, c), letter in grid.items():
                for word, i in index[band][letter]:
                    poll()
                    for dr, dc in DIRECTIONS:
                        y, x = r-i*dr, c-i*dc
                        key = (word, dr, dc, y, x)
                        if key in tried:
                            continue
                        tried.add(key)
                        add = {}
                        available = remaining.copy()
                        for ch in word:
                            p = (y, x)
                            if p in grid:
                                if grid[p] != ch:
                                    break
                            elif not available[ch]:
                                break
                            else:
                                available[ch] -= 1
                                add[p] = ch
                            y, x = y+dr, x+dc
                        else:
                            if add:
                                options.append((-len(add), key, add))
            for _, _, add in sorted(options):
                yield add

    def visit(grid, remaining):
        nonlocal nodes
        poll()
        nodes += 1
        top = min((r for r, c in grid), default=0)
        left = min((c for r, c in grid), default=0)
        key = tuple(sorted((r-top, c-left, ch) for (r, c), ch in grid.items()))
        if key in failed:
            return None
        if len(grid) == len(letters):
            return check_grid(letters, key, lexicon.ranks)
        for add in moves(grid, remaining):
            poll()
            child = grid | add
            if prune and not possible(child, add, fragments):
                continue
            rest = remaining.copy()
            for ch in add.values():
                rest[ch] -= 1
            answer = visit(child, rest)
            if answer is not None:
                return answer
        poll()
        if len(failed) < cache_limit:
            failed.add(key)
        return None

    try:
        words.extend(lexicon.candidates(counts, poll))
        words.sort(key=lambda w: (lexicon.ranks[w], -len(w), w))
        index = defaultdict(lambda: defaultdict(list))
        fragments = set()
        for word in words:
            poll()
            for i, letter in enumerate(word):
                index[lexicon.ranks[word]][letter].append((word, i))
                for j in range(i+2, len(word)+1):
                    fragment = word[i:j]
                    fragments.add(fragment)
        if not words:
            # No seed can be placed.
            return result("exhausted")
        board = visit({}, dict(counts))
        if board is None:
            return result("exhausted")
        if check_grid(letters, board.cells, lexicon.ranks) != board:
            raise RuntimeError("Inconsistent result")
        return result("solved", board)
    except Deadline:
        return result("timeout")
