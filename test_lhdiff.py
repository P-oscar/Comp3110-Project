import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from lhdiff import match_lines


class MatchLinesTest(unittest.TestCase):
    def test_without_scorer_returns_unchanged_matches(self):
        old = ["HEADER", "old body", "end"]
        new = ["header", "inserted", "new body", "end"]

        self.assertEqual(match_lines(old, new), [(1, 1), (3, 4)])

    def test_scorer_receives_normalized_files_and_unmatched_line_numbers(self):
        old = ["  Shared   header", "first old", "second old", "end"]
        new = ["SHARED header", "  inserted   line", "first new", "second new", "end"]
        scores = {
            (2, 2): 0.20,
            (2, 3): 0.86,
            (2, 4): 0.79,
            (3, 2): 0.10,
            (3, 3): 0.95,
            (3, 4): 0.60,
        }

        def score_pair(old_lines, new_lines, old_number, new_number):
            self.assertEqual(old_lines, ["shared header", "first old", "second old", "end"])
            self.assertEqual(
                new_lines, ["shared header", "inserted line", "first new", "second new", "end"]
            )
            return scores[old_number, new_number]

        self.assertEqual(
            match_lines(old, new, score_pair=score_pair),
            [(1, 1), (2, 4), (3, 3), (4, 5)],
        )


class CommandLineTest(unittest.TestCase):
    def test_prints_deleted_line_as_negative_one(self):
        with TemporaryDirectory() as directory:
            old = Path(directory) / "old.txt"
            new = Path(directory) / "new.txt"
            old.write_text("first\ndeleted\nlast\n", encoding="utf-8")
            new.write_text("first\nlast\n", encoding="utf-8")

            output = subprocess.check_output(
                [sys.executable, str(Path(__file__).with_name("lhdiff.py")), str(old), str(new)],
                text=True,
            )

        self.assertEqual(output, "1-1\n2--1\n3-2\n")
