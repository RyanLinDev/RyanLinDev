import unittest

from generate_snake import (THEMES, build_cells, build_svg, build_tour, compress,
                            eat_time, schedule, segment_size, sweep_range)


def make_weeks(colored=()):
    """53 weeks of 7 days; `colored` is a set of (col, row) to light up."""
    weeks = []
    for col in range(53):
        days = []
        for row in range(7):
            level = "FIRST_QUARTILE" if (col, row) in colored else "NONE"
            days.append({"date": f"2026-01-{row + 1:02d}", "contributionCount": 1 if level != "NONE" else 0,
                         "contributionLevel": level, "weekday": row})
        weeks.append({"contributionDays": days})
    return weeks


class TourTest(unittest.TestCase):
    def test_tour_ends_in_start_pose(self):
        path = build_tour(0, 52)
        self.assertEqual(path[:4], [(3, -1), (2, -1), (1, -1), (0, -1)])
        self.assertEqual(path[-4:], path[:4])

    def test_tour_visits_every_cell_once(self):
        path = build_tour(0, 52)
        self.assertEqual(len(path) - 4, 432)
        self.assertEqual(len(set(path)), len(path) - 4)

    def test_tour_covers_grid(self):
        path = build_tour(35, 52)
        inside = {p for p in path if 0 <= p[0] <= 52 and 0 <= p[1] <= 6}
        self.assertEqual(inside, {(c, r) for c in range(35, 53) for r in range(7)})
        self.assertEqual(path[-4:], path[:4])


class EatTimeTest(unittest.TestCase):
    def test_eat_time_follows_serpentine(self):
        self.assertEqual(eat_time(10, 0, 10), 1)
        self.assertEqual(eat_time(10, 6, 10), 7)
        self.assertEqual(eat_time(11, 6, 10), 8)
        self.assertEqual(eat_time(11, 0, 10), 14)

    def test_schedule_sorted_by_eat_step(self):
        cells = build_cells(make_weeks({(10, 3), (11, 6), (13, 0)}))
        c0, c1 = sweep_range(cells)
        self.assertEqual((c0, c1), (10, 13))
        eats = schedule(cells, c0)
        self.assertEqual([(t, col, row) for t, col, row, _ in eats],
                         [(4, 10, 3), (8, 11, 6), (28, 13, 0)])


class SvgTest(unittest.TestCase):
    def test_svg_has_one_segment_per_eaten_cell(self):
        weeks = make_weeks({(10, 3), (11, 6), (13, 0)})
        cells = build_cells(weeks)
        c0, c1 = sweep_range(cells)
        svg = build_svg(cells, c0, c1, THEMES["dark"])
        for i in range(7):  # 4 initial + 3 eaten
            self.assertIn(f'class="s s{i}"', svg)
        self.assertNotIn('class="s s7"', svg)
        self.assertIn("@keyframes v4", svg)
        self.assertIn("@keyframes v6", svg)
        self.assertNotIn("@keyframes v3", svg)
        self.assertIn('class="c c0"', svg)

    def test_segment_taper(self):
        self.assertAlmostEqual(segment_size(0, 20), 14.4)
        self.assertAlmostEqual(segment_size(4, 20), 9.6)

    def test_compress_keeps_corners(self):
        pts = [(0, 0, 0), (1, 1, 0), (2, 2, 0), (3, 2, 1), (4, 2, 2)]
        self.assertEqual(compress(pts), [(0, 0, 0), (2, 2, 0), (4, 2, 2)])


if __name__ == "__main__":
    unittest.main()
