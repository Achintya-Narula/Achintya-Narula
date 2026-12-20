"""Run offline with python -m unittest discover -s scripts."""

import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import activity as api
from sketchbook import tour


TODAY = date(2026, 12, 21)
PROFILE = f"{api.LOGIN}/{api.LOGIN}"
DONE = {"hasNextPage": False}
NEXT = {"hasNextPage": True, "endCursor": "next"}


class ActivityTests(unittest.TestCase):
    def test_tokenless_preview_never_uses_network(self):
        with patch.object(api, "_request", side_effect=AssertionError):
            sample = api.collect(None, TODAY)
            self.assertTrue(sample["fake"])
            self.assertEqual(sample, api.collect(None, TODAY))
            self.assertEqual(len(sample["languages"]), 5)
            self.assertGreater(sample["language_total"], sum(n for _, n in sample["languages"]))

    def test_public_aggregation_and_independent_repository_language_cursors(self):
        def lang(name, n, page=DONE):
            return {"edges": [{"node": {"name": name}, "size": n}], "pageInfo": page}

        def page(info, *nodes):
            return {"user": {"followers": {"totalCount": 3},
                             "repositories": {"pageInfo": info, "nodes": nodes}}}

        repo = dict(visibility="PUBLIC", isFork=False, id="id", nameWithOwner=PROFILE,
                    owner={"login": api.LOGIN}, languages=lang("Java", 100, NEXT), stargazerCount=2)
        responses = [
            page(NEXT, dict(repo, visibility="PRIVATE"), dict(repo, isFork=True),
                 dict(repo, owner={"login": "different"}), repo),
            {"node": {"visibility": "PUBLIC", "languages": lang("SQL", 10)}},
            page(DONE, repo, dict(repo, nameWithOwner="second", languages=lang("Java", 20))),
        ]
        with patch.object(api, "_graphql", side_effect=responses):
            self.assertEqual(api._inventory("test"),
                             ({PROFILE, "second"}, 4, {"Java": 120, "SQL": 10}, 3))

    def test_restricted_and_hidden_counts_do_not_enter_calendar(self):
        def page(*nodes):
            return {"pageInfo": DONE, "nodes": nodes}

        commit = dict(occurredAt=f"{TODAY}T08:00:00Z", isRestricted=False, commitCount=7)
        public = {"visibility": "PUBLIC"}
        private = {"visibility": "PRIVATE"}
        record = dict(occurredAt="2026-12-20T19:30:00Z", isRestricted=False)
        info = {
            "contributionCalendar": {"weeks": [{"contributionDays": [
                {"date": TODAY.isoformat(), "contributionCount": 9000}]}]},
            "commitContributionsByRepository": [
                {"repository": public, "contributions": page(commit, dict(commit, isRestricted=True))},
                {"repository": private, "contributions": page(commit)}],
            "issueContributions": page(dict(record, issue={"repository": private})),
            "pullRequestContributions": page(dict(record, pullRequest={"repository": public})),
            "pullRequestReviewContributions": page(dict(record, isRestricted=True)),
            "repositoryContributions": page(dict(record, repository=public)),
        }
        with patch.object(api, "_graphql", return_value={"user": {"contributionsCollection": info}}):
            self.assertEqual(api._days("test", TODAY, TODAY), {TODAY: [7, 2]})

    def test_rolling_weeks_and_partial_calendar_edges(self):
        for offset in range(7):
            today = TODAY + offset * api.DAY
            days = {today - i * api.DAY: [int(i in (0, 6, 7, 363, 364)), int(i < 3)]
                    for i in range(365)}
            result = api._summary(today, days, {}, 0, 0, 0, [], False)
            self.assertEqual(result["commits"], [1] + [0] * 49 + [1, 2])
            self.assertEqual(result["contributions"], 8)
            self.assertEqual(result["streak"], 3)
            self.assertEqual(len(result["calendar"]), 53)
            self.assertTrue(all(len(w) == 7 for w in result["calendar"]))
            self.assertEqual(sum(w.count(-1) for w in result["calendar"]), 6)

    def test_empty_events_use_only_public_authored_commit_subjects(self):
        commit = {"commit": {"message": "Test subject\n\nBody", "author": {"date": "2026-12-20T19:29:23Z"}}}
        with patch.object(api, "_request", side_effect=[[], [commit]]) as request:
            events = api._events({PROFILE})
            self.assertEqual(events, [(api.LOGIN, "Test subject", "2026-12-20T19:29:23Z")])
            request.assert_called_with(f"/repos/{PROFILE}/commits?author={api.LOGIN}&per_page=5")

    def test_unknown_or_private_events_never_get_fetched(self):
        rows = [{"repo": {"name": PROFILE}, "public": False},
                {"repo": {"name": "unknown"}, "public": True},
                {"repo": {"name": PROFILE}, "public": True, "id": "1",
                 "type": "PullRequestEvent", "created_at": "2026-12-20T00:00:00Z",
                 "payload": {"number": 5, "action": "opened"}}]
        with patch.object(api, "_request", return_value=rows) as request:
            self.assertEqual(api._events({PROFILE}), [(api.LOGIN, "PR #5 opened", rows[2]["created_at"])])
            request.assert_called_once()

    def test_graphql_failure_cannot_become_preview_or_expose_error_text(self):
        with patch.object(api, "_request", return_value={"errors": ["private detail"]}):
            with self.assertRaises(RuntimeError) as failure:
                api.collect("token", TODAY)
            self.assertNotIn("private detail", str(failure.exception))


class TourTests(unittest.TestCase):
    def test_adjacent_days_have_different_edges_and_close_legally(self):
        previous = None
        for offset in range(14):
            path = tour.closed_tour(TODAY + offset * api.DAY)
            self.assertEqual(set(path), {(i, j) for i in range(8) for j in range(8)})
            self.assertEqual(path[0], (0, 0))
            edges = {frozenset(pair) for pair in zip(path, path[1:] + path[:1])}
            self.assertEqual(len(edges), 64)
            for (x, y), (a, b) in edges:
                self.assertEqual((a - x) ** 2 + (b - y) ** 2, 5)
            self.assertNotEqual(edges, previous)
            previous = edges

    def test_pair_is_deterministic_and_counter_matches_route(self):
        pair = tour.render_pair(TODAY)
        self.assertEqual(pair, tour.render_pair(TODAY))
        animated, still = pair
        lines = [ElementTree.fromstring(svg).find(".//{*}polyline").get("points") for svg in pair]
        self.assertEqual(lines[0], lines[1])
        self.assertEqual(len(lines[0].split()), 65)
        self.assertIn('pathLength="64"', animated)
        self.assertIn("steps(64, end)", animated)
        self.assertNotIn("@keyframes", still)
        self.assertTrue(all(len(svg.encode()) < 65_000 for svg in pair))


if __name__ == "__main__":
    unittest.main()
