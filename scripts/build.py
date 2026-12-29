"""Build the profile SVG assets: fetch GitHub stats (cache fallback), write themed cards."""
import base64
import json
import os
from pathlib import Path

from github_stats import fetch_data
from svg_cards import THEMES, hero, skills, stats

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"
DATA_CACHE = Path(__file__).parent / "data.json"
AVATAR = ASSETS / "avatar.jpg"


def load_data():
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    data = None
    if token:
        try:
            data = fetch_data(token)
        except Exception as exc:  # keep the last good numbers if the API fails
            print(f"using cached data: {exc}")
    if data is None:
        data = json.loads(DATA_CACHE.read_text(encoding="utf-8"))
    DATA_CACHE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return data


def main():
    data = load_data()
    img = base64.b64encode(AVATAR.read_bytes()).decode() if AVATAR.exists() else None
    ASSETS.mkdir(exist_ok=True)
    for stale in [*ASSETS.glob("hero-*.svg"), *ASSETS.glob("skills-*.svg"), *ASSETS.glob("stats-*.svg")]:
        stale.unlink()
    for mode, t in THEMES.items():
        (ASSETS / f"hero-{mode}.svg").write_text(hero(t), encoding="utf-8")
        (ASSETS / f"skills-{mode}.svg").write_text(skills(t, data), encoding="utf-8")
        (ASSETS / f"stats-{mode}.svg").write_text(stats(t, data, img), encoding="utf-8")


if __name__ == "__main__":
    main()
