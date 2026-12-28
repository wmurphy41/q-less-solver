"""Enumerate connected shapes and assignments without any search helpers."""
import itertools
import unittest

from backend.solver.lexicon import Lexicon
from backend.solver.search import search


def grow(shapes):
    bigger = set()
    for shape in shapes:
        for r, c in shape:
            for p in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                if p in shape:
                    continue
                points = shape + (p,)
                top, left = map(min, zip(*points))
                bigger.add(tuple(sorted((i-top, j-left) for i, j in points)))
    return bigger


def runs(shape):
    indices = {p: i for i, p in enumerate(shape)}
    height, width = (max(axis)+1 for axis in zip(*shape))
    rows = [[indices.get((r, c)) for c in range(width)] for r in range(height)]
    for line in rows + list(zip(*rows)):
        for occupied, group in itertools.groupby(line, lambda i: i is not None):
            cells = tuple(group)
            if occupied and len(cells) > 1:
                yield cells


class OracleTests(unittest.TestCase):
    def test_binary_multisets(self):
        shapes = {((0, 0),)}
        for size in range(2, 7):
            shapes = grow(shapes)
            if size < 3:
                continue
            layouts = [list(runs(s)) for s in shapes]
            layouts = [layout for layout in layouts if all(len(run) >= 3 for run in layout)]
            for words in ("AAA", "AAB BAA BAB", "ABA ABB BBA AAAA ABABA BBBBBB"):
                lex = Lexicon(dict.fromkeys(words.split(), 50))
                possible = set()
                for assignment in itertools.product("AB", repeat=size):
                    for layout in layouts:
                        if all("".join(assignment[i] for i in run) in lex.ranks for run in layout):
                            possible.add(assignment.count("A"))
                            break
                for a in range(size+1):
                    roll = "A"*a + "B"*(size-a)
                    for cache, prune in itertools.product((0, 20000), (False, True)):
                        with self.subTest(roll=roll, words=words, cache=cache, prune=prune):
                            result = search(roll, lex, limit=float("inf"), cache_limit=cache, prune=prune)
                            self.assertEqual(result.status, "solved" if a in possible else "exhausted")
