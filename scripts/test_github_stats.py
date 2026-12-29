import unittest

from github_stats import shape, top_languages, top_repos


class TopLanguagesTest(unittest.TestCase):
    def test_percentages_round_to_one_decimal(self):
        self.assertEqual(top_languages({"C": 981, "Python": 19}),
                         [["C", 98.1], ["Python", 1.9]])

    def test_small_languages_fold_into_other(self):
        sizes = {"C": 990, "Python": 4, "Shell": 3, "HTML": 3}
        self.assertEqual(top_languages(sizes, floor=0.5),
                         [["C", 99.0], ["Other", 1.0]])


class TopReposTest(unittest.TestCase):
    def test_sorted_by_stars_then_name(self):
        nodes = [{"name": "b", "stargazerCount": 1},
                 {"name": "a", "stargazerCount": 1},
                 {"name": "c", "stargazerCount": 5}]
        self.assertEqual(top_repos(nodes, limit=2), [["c", 5], ["a", 1]])


class ShapeTest(unittest.TestCase):
    def test_shape_aggregates_languages_and_stars(self):
        data = {"user": {
            "followers": {"totalCount": 0},
            "issues": {"totalCount": 2},
            "repositoriesContributedTo": {"totalCount": 1},
            "repositories": {"totalCount": 2, "nodes": [
                {"name": "a", "stargazerCount": 3, "languages": {"edges": [
                    {"size": 90, "node": {"name": "C"}}, {"size": 10, "node": {"name": "Python"}}]}},
                {"name": "b", "stargazerCount": 1, "languages": {"edges": [
                    {"size": 100, "node": {"name": "C"}}]}},
            ]},
            "contributionsCollection": {
                "totalCommitContributions": 7,
                "totalPullRequestContributions": 1,
                "totalIssueContributions": 2,
                "contributionCalendar": {"totalContributions": 9},
            },
        }}
        out = shape(data)
        self.assertEqual(out["stars"], 4)
        self.assertEqual(out["repositories"], 2)
        self.assertEqual(out["contributions"], 9)
        self.assertEqual(out["languages"], [["C", 95.0], ["Python", 5.0]])
        self.assertEqual(out["top_repos"], [["a", 3], ["b", 1]])


if __name__ == "__main__":
    unittest.main()
