#!/usr/bin/env python3
"""
Unit tests for drop_resurfaced_stories in crawler.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crawler import drop_resurfaced_stories

GN = "https://news.google.com/rss/articles/x"


def art(title, url=GN):
    return {"title": title, "url": url}


class TestResurfacedStories(unittest.TestCase):

    def run_drop(self, new_titles, old_titles):
        categorized = {"dont": [art(t) for t in new_titles]}
        older = [{**art(t), "published": "2026-02-12"} for t in old_titles]
        kept, dropped = drop_resurfaced_stories(categorized, older)
        return [a["title"] for a in kept["dont"]], dropped

    def test_redated_funding_story_is_dropped(self):
        kept, dropped = self.run_drop(
            ["OPAQUE Raises $24M Series B at $300M Valuation to Advance "
             "Confidential AI for Enterprise - HPCwire"],
            ["Opaque raises $24M at $300M valuation for ‘confidential AI’ "
             "platform - SiliconANGLE"])
        self.assertEqual(kept, [])
        self.assertEqual(len(dropped), 1)

    def test_new_round_with_different_figures_is_kept(self):
        kept, _ = self.run_drop(
            ["Opaque raises $60M at $900M valuation for confidential AI platform"],
            ["Opaque raises $24M at $300M valuation for confidential AI platform"])
        self.assertEqual(len(kept), 1)

    def test_titles_without_figures_are_kept(self):
        kept, _ = self.run_drop(["What is confidential computing? - InfoWorld"],
                                ["What is confidential computing? - InfoWorld"])
        self.assertEqual(len(kept), 1)

    def test_years_are_not_figures(self):
        kept, _ = self.run_drop(
            ["Linux Foundation Newsletter: November 2026 - Linux Foundation"],
            ["Linux Foundation Newsletter: June 2026 - Linux Foundation"])
        self.assertEqual(len(kept), 1)

    def test_no_older_entries(self):
        kept, dropped = self.run_drop(["Opaque raises $24M"], [])
        self.assertEqual(len(kept), 1)
        self.assertEqual(dropped, [])


if __name__ == "__main__":
    unittest.main()
