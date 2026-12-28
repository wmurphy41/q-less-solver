import io
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from backend.solve import display, main
from backend.solver.lexicon import Lexicon, load
from backend.solver.search import possible, search, solve
from backend.solver.validation import check_grid, normalize, validate
from backend.solver.worker import WorkerError, worker

ROLL = "CDEHKLLNORST"
PHOTO = "..T..D. SHOCKER ..L..N. ..L...."


def cells(rows):
    return [(r, c, ch) for r, row in enumerate(rows.split())
            for c, ch in enumerate(row) if ch != "."]


def failed(pipe):
    pipe.close()


def interrupted(pipe):
    pipe.send("ready")
    pipe.recv()


def stalled(pipe):
    pipe.send("ready")
    pipe.recv()
    time.sleep(5)


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lex = load()

    def test_vocabulary(self):
        for word in "COLOR MAY DOGS RAN WALKED SHOCKER DEN TOLL".split():
            self.assertIn(word, self.lex.ranks)
        for word in "COLOUR CENTRE LONDON PARIS NASA FBI ETC XOR FTP INC VAR".split():
            self.assertNotIn(word, self.lex.ranks)

    def test_reference(self):
        grid = cells(PHOTO)
        board = validate(ROLL, grid, self.lex.ranks)
        self.assertEqual((board.rows, board.columns, len(board.cells)), (4, 7, 12))
        self.assertEqual([(w.text, w.row, w.column, w.direction) for w in board.words],
                         [("SHOCKER", 1, 0, "across"), ("TOLL", 0, 2, "down"), ("DEN", 0, 5, "down")])
        self.assertEqual(board, validate(ROLL, [(r-1, c+4, ch) for r, c, ch in grid], self.lex.ranks))
        for invalid in (grid[:-1], grid+[grid[0]], grid[:-1]+[(3, 2, "E")],
                        grid[:-1]+[(6, 6, "L")], cells(PHOTO.replace("SHOCKER", "SHOCKRE"))):
            self.assertIsNone(validate(ROLL, invalid, self.lex.ranks))
        self.assertIsNone(validate(ROLL, grid, {"SHOCKER", "TOLL"}))

    def test_adjacency(self):
        for layout in ("CAT ... DOG", "CAT... ...DOG", "CAT DOG", "CAT ..D ..O ..G"):
            grid = cells(layout)
            self.assertIsNone(check_grid("CATDOG", grid, {"CAT", "DOG", "CD", "AO", "TG"}))
        square = cells("CAT ARE TEN")
        self.assertIsNone(check_grid("CATARETEN", square, {"CAT", "TEN"}))
        words = {"CAT", "ARE", "TEN"}
        self.assertEqual(len(check_grid("CATARETEN", square, words).words), 6)
        self.assertEqual(search("CATARETEN", Lexicon(dict.fromkeys(words, 50))).status, "solved")

    def test_gap_closes_onto_existing_tile(self):
        # One remaining R can finish CA.T even though CART is four letters.
        grid = {(0, 0): "C", (0, 1): "A", (0, 3): "T"}
        self.assertTrue(possible(grid, [(0, 1)], {"CA", "CART"}))
        self.assertFalse(possible(grid, [(0, 1)], {"ZZ"}))

    def test_inputs(self):
        for bad in (ROLL[:-1], ROLL+"A", ROLL[:-1]+"1", ROLL[:-1]+" ", ROLL[:-1]+"ſ",
                    [*ROLL[:-1], "TT"]):
            with self.assertRaises(ValueError):
                normalize(bad)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["11"]), 2)

    def test_determinism(self):
        result = solve(ROLL, self.lex)
        self.assertEqual(result.status, "solved")
        self.assertEqual(validate(ROLL, result.board.cells, self.lex.ranks), result.board)
        self.assertEqual(solve(list(ROLL[::-1].lower()), self.lex).board, result.board)

    def test_exhaustion_and_timeout(self):
        lex = Lexicon({"CAT": 50})
        roll = "CAT" + "Z"*9
        done = search(roll, lex)
        self.assertEqual(done.status, "exhausted")
        self.assertGreaterEqual(done.nodes, 3)
        # Same execution until a poll inside the first child.
        ticks = iter([0]*85)
        timed = search(roll, lex, clock=lambda: next(ticks, 11))
        self.assertEqual(timed.status, "timeout")
        self.assertGreater(timed.nodes, 1)
        self.assertIsNone(timed.board)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(display(done), 1)
            self.assertEqual(display(timed), 3)

    def test_rare_route(self):
        result = search("ABCDE", Lexicon({"BAD": 50, "ABCDE": 70}))
        self.assertEqual(result.board.words[0].text, "ABCDE")
        self.assertGreater(result.cached, 0)

    def test_revalidation(self):
        board = check_grid("CAT", cells("CAT"), {"CAT"})
        with patch("backend.solver.search.check_grid", side_effect=[board, None]):
            with self.assertRaises(RuntimeError):
                search("CAT", Lexicon({"CAT": 50}))

    def test_bad_dictionary(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                load(path)
            (path/"manifest.json").write_text('{"sha256":"wrong"}')
            for raw in (b"", b"invalid"):
                (path/"words.tsv").write_bytes(raw)
                with self.assertRaises(ValueError):
                    load(path)

    def test_worker(self):
        with worker() as request:
            self.assertEqual(request(ROLL).status, "solved")
            self.assertEqual(request("Z"*12).status, "exhausted")
        for target in (failed, interrupted, stalled):
            with self.assertRaises(WorkerError):
                with worker(target, watchdog=0.05) as request:
                    request(ROLL)
        with patch("backend.solve.worker", side_effect=WorkerError), redirect_stderr(io.StringIO()):
            self.assertEqual(main([ROLL]), 4)
