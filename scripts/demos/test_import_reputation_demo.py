#!/usr/bin/env python3
"""Tests for the reputation demo importer (stdlib only, no network, no Pillow).

    python3 scripts/demos/test_import_reputation_demo.py
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_reputation_demo as demo  # noqa: E402

DRAFT = "Thank you, Erik. We are sorry. Please call the office."


def review(posted, edited):
    reply = {"status": "posted", "draft": DRAFT, "edited_by_person": edited, "trigger": "event", "model": "m"}
    return {"id": "r", "rating": 1, "reviewer": "Erik", "text": "No show.", "replies": [reply], "reply_on_google": posted}


class AddedWords(unittest.TestCase):
    def test_an_insertion_is_what_the_person_added(self):
        posted = DRAFT.replace("Please", "Our lead is on it. Please")
        self.assertEqual(demo.review_row(review(posted, True))["added"], "Our lead is on it.")

    def test_two_insertions_are_joined(self):
        posted = DRAFT.replace("We", "Truly, we did read this. We") + " Ask for Dana."
        self.assertEqual(demo.added_words(DRAFT, posted), "Truly, we did read this. … Ask for Dana.")

    def test_a_deletion_is_not_an_addition_and_the_texts_still_differ(self):
        row = demo.review_row(review(DRAFT.replace(" We are sorry.", ""), True))
        self.assertEqual(row["added"], "")
        self.assertNotEqual(row["posted"], row["draft"])  # what the include reads to say the wording changed

    def test_a_replacement_is_not_an_addition(self):
        self.assertEqual(demo.added_words(DRAFT, DRAFT.replace("sorry", "listening")), "")

    def test_approved_as_drafted(self):
        row = demo.review_row(review(DRAFT, False))
        self.assertEqual((row["added"], row["posted"]), ("", DRAFT))


class Pillow(unittest.TestCase):
    def test_without_pillow_nothing_is_written_and_nothing_claims_to_be(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "reputation.json"
            (Path(tmp) / "capture.json").write_text(json.dumps({"simulated": True}), encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.object(demo, "has_pillow", return_value=False), mock.patch.object(demo, "DATA", data), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = demo.main(["--evidence", tmp])
            self.assertEqual(code, 1)
            self.assertFalse(data.exists())
        self.assertEqual(out.getvalue(), "")
        self.assertIn("Pillow", err.getvalue())


if __name__ == "__main__":
    unittest.main()
