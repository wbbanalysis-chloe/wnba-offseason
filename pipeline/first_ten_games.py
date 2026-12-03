"""Game Score per 40 over each player's first N regular-season games.

Feeds the Study 1 exploratory check "does the offseason show up early in the
next WNBA season?" (docs/decisions.md 2026-12-03). Box scores are git-ignored,
so this writes a small CSV the notebook can read from GitHub.

Uses the same filters and Game Score formula as build.py, so the only
difference from player_seasons.parquet is which games are summed.

    python -m pipeline.first_ten_games
"""

from pathlib import Path

import pandas as pd

from pipeline import build

N_GAMES = 10
# Study 1 only needs the seasons on either side of the 2024-25 and 2025-26 offseasons.
SEASONS = range(2024, 2027)
OUTPUT_PATH = build.REPO_ROOT / "data" / "study1" / "first10_game_score.csv"


def first_n_games(box, n=N_GAMES):
    """Sum minutes and Game Score components over each player's first n games played.

    "Games played" uses build.played(), so DNP rows don't use up one of the n.
    Ties on date are broken by game_id, the same order build.py uses.
    """
    rows = build.played(box).assign(game_date=lambda d: pd.to_datetime(d["game_date"]))
    rows = rows.sort_values(["game_date", "game_id"])
    rows = rows[rows.groupby(["season", "athlete_id"]).cumcount() < n]
    grouped = rows.groupby(["season", "athlete_id"], sort=True)
    out = grouped[["minutes"] + build.COMPONENTS].sum()
    out.insert(0, "games", grouped["game_id"].nunique())
    out = build.add_rates(out.reset_index())
    return out[["season", "athlete_id", "games", "minutes", "game_score_per40"]]


def main():
    box = build.load_dataset("player_box", SEASONS)
    schedules = build.load_dataset("wnba_schedule", SEASONS)
    box = build.apply_id_merges(box, pd.read_csv(build.ID_MERGES_PATH))
    regular = build.filter_regular_season(box, build.excluded_game_ids(box, schedules))
    out = first_n_games(regular)
    out["game_score_per40"] = out["game_score_per40"].round(4)
    out.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote {len(out)} player-seasons to {OUTPUT_PATH.relative_to(build.REPO_ROOT)}")
    print(out.groupby("season")["games"].apply(lambda g: (g == N_GAMES).sum()).rename("with_all_10").to_string())


if __name__ == "__main__":
    main()
