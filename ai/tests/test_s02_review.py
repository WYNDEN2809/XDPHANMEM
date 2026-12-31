"""Synthetic receipts only. No decision is saved for a project image."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/prepare"))
import close_s02 as review


class ReviewTests(unittest.TestCase):
    def test_votes_bound_to_role_and_pair(self):
        example = {
            "id": "fixture",
            "fingerprint": "a",
            "decision": "hold",
            "note": "review edge",
        }
        doc = {
            "items": [example],
            "role": "P4",
            "confirmed": True,
            "batch": "S02",
            "date": "2026-12-24",
        }
        self.assertIn("fixture", review.decisions(doc, "P4", {"fixture": "a"}))
        for edits, role, digest in [
            ({}, "P3", "a"),
            ({}, "P4", "b"),
            ({"items": []}, "P4", "a"),
            ({"items": [example, example]}, "P4", "a"),
            ({"confirmed": False}, "P4", "a"),
            ({"items": [{**example, "note": ""}]}, "P4", "a"),
        ]:
            with self.assertRaises(ValueError):
                review.decisions({**doc, **edits}, role, {"fixture": digest})

    def test_match_one_to_one(self):
        b = [1, 0.5, 0.5, 0.2, 0.2]
        result = review.match(
            [b], [b, [1, 0.5, 0.5, 0.21, 0.21], [2, 0.5, 0.5, 0.2, 0.2]]
        )
        self.assertEqual(result["return_only"], [1, 2])
        self.assertEqual(result["draft_only"], [])

    def test_validate_returns(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "demo.jpg"
            p.write_bytes(b"fixture")
            q = p.with_suffix(".txt")
            q.write_bytes(b"")
            doc = {
                "batch": "02-C",
                "id": "s02_011",
                "assignee": "P5",
                "sha256": review.sha(p),
                "decision": "background",
                "seconds": 10,
                "note": "",
                "hard": False,
                "boxes": [],
            }
            with patch.object(review, "pair", return_value=(p, q)):
                rows = {"s02_011": {}}
                self.assertFalse(review.check_return(doc, rows)["demo"])
                for bad in (
                    {"seconds": 0},
                    {"sha256": "bad"},
                    {"batch": "02-D"},
                    {"id": "s02_005"},
                    {"assignee": "P4"},
                    {"decision": "unclear"},
                    {"decision": "positive"},
                    {"decision": "positive", "boxes": [[0, 0, 0, 1, 1]]},
                ):
                    with self.assertRaises(ValueError):
                        review.check_return({**doc, **bad}, rows)

    def test_rollback_failed_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "log.csv"
            second = Path(tmp) / "sources.csv"
            first.write_bytes(b"image_id\nfixture\n")
            second.write_bytes(b"input")
            with (
                patch.object(review, "LOG", first),
                patch.object(review, "SOURCES", second),
                patch.object(review, "inspect", side_effect=ValueError),
                self.assertRaises(ValueError),
            ):
                review.update([{"k": "v"}], [{"image_id": "new"}])
            self.assertEqual(first.read_bytes(), b"image_id\nfixture\n")
            self.assertEqual(second.read_bytes(), b"input")
