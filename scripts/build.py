"""Build the profile SVG assets: hero card in light and dark themes."""
from pathlib import Path

from svg_cards import THEMES, hero

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"


def main():
    ASSETS.mkdir(exist_ok=True)
    for stale in ASSETS.glob("hero-*.svg"):
        stale.unlink()
    for mode, t in THEMES.items():
        (ASSETS / f"hero-{mode}.svg").write_text(hero(t), encoding="utf-8")


if __name__ == "__main__":
    main()
