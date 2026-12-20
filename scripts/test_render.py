"""Contract tests for the publishing path."""
from datetime import date
import unittest
import generate


class RenderTests(unittest.TestCase):
    def test_sample_assets_are_safe_and_labelled(self):
        day = date(2026, 12, 21)
        data = generate.activity.collect(None, day)
        data["events"] = [("repo", '<tag> & "ink"', "2026-12-20")]
        drawings = generate.render(data, day)
        self.assertEqual(len(drawings), 15)
        self.assertIn("SAMPLE", drawings["header.svg"])
        self.assertIn("SAMPLE", drawings["live.svg"])
        self.assertIn("&lt;tag&gt;", drawings["live.svg"])
        self.assertEqual(drawings, generate.render(data, day))

    def test_svg_limits(self):
        for bad in ["<script/>", '<use href="https://example.org"/>', "x" * 65000]:
            with self.assertRaises(ValueError):
                generate.validate("check.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1">{bad}</svg>')
