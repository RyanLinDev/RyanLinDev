import unittest

from crt_card import (FONT_SIZE, GRID_H, GRID_W, LINES, TEXT_X, W, crt_card,
                      logo_mask)


class LogoMaskTest(unittest.TestCase):
    def test_mask_stays_inside_grid(self):
        mask = logo_mask()
        self.assertTrue(mask)
        self.assertTrue(all(0 <= c < GRID_W and 0 <= r < GRID_H for c, r in mask))

    def test_mask_looks_like_the_openai_logo(self):
        mask = logo_mask()
        self.assertEqual(len(mask), 416)
        self.assertIn((18, 3), mask)
        self.assertIn((10, 11), mask)
        self.assertNotIn((21, 19), mask)
        self.assertNotIn((0, 0), mask)


class CrtCardTest(unittest.TestCase):
    def test_svg_is_self_contained(self):
        svg = crt_card()
        self.assertIn('role="img"', svg)
        self.assertIn('<use href="#portrait"', svg)
        self.assertIn('<use href="#infotext"', svg)
        self.assertNotIn("http://", svg.replace("http://www.w3.org/2000/svg", ""))
        self.assertNotIn("https://", svg)

    def test_text_lines_fit_inside_card(self):
        widest = max(len(line) for line in LINES)
        self.assertLess(TEXT_X + widest * FONT_SIZE * 0.6, W - 16)

    def test_prompt_and_cursor_present(self):
        svg = crt_card()
        self.assertIn("ryanlin@pc:~$", svg)
        self.assertIn('class="blink"', svg)

    def test_about_block_is_inside_the_card(self):
        svg = crt_card()
        self.assertIn("cat about.txt", svg)
        self.assertIn("嵌入式工程师", svg)


if __name__ == "__main__":
    unittest.main()
