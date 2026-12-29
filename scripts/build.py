"""Build the profile SVG assets: CRT terminal card in light and dark themes."""
from pathlib import Path

from crt_card import crt_card

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"


def main():
    ASSETS.mkdir(exist_ok=True)
    for stale in ASSETS.glob("hero-*.svg"):
        stale.unlink()
    svg = crt_card()
    for mode in ("light", "dark"):
        (ASSETS / f"hero-{mode}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
