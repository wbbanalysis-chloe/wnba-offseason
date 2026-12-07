"""Build the single input file for the BSAN 6030 Unrivaled project.

Professor Tao's rules ask for ONE CSV that the notebook reads and cleans. This
script only *stacks* two sources into that file; it does no cleaning, filtering
or name-matching, so all of that is visible in the notebook.

Output: bsan6030_unrivaled/unrivaled_wnba_stats_2024-2026.csv
One row = one player in one league-season. `league` says which league:
  - unrivaled rows: 2025 and 2026 seasons, copied from
    data/unrivaled_player_stats_2025-2026.csv (unrivaled.basketball stats pages).
    These numbers are PER GAME (stat_basis = "per_game").
  - wnba rows: 2024 and 2025 regular seasons, every player who played, summed
    from sportsdataverse player_box with the same rules as pipeline/build.py
    (no All-Star or Commissioner's Cup final, DNPs dropped). These numbers are
    SEASON TOTALS (stat_basis = "season_total").
Names are left exactly as each source spells them (e.g. "Azurá Stevens" in
Unrivaled, "Azura Stevens" at ESPN); the notebook reconciles them.

Run (needs the cached box scores from the WNBA Game Score step):
  python bsan6030_unrivaled/build_input_csv.py <unrivaled_csv> <box_cache_dir>
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import build  # noqa: E402

WNBA_SEASONS = [2024, 2025]  # the WNBA season just before each Unrivaled season
OUT = Path(__file__).resolve().parent / "unrivaled_wnba_stats_2024-2026.csv"

COLUMNS = [
    "league", "season", "player_name", "team", "position", "stat_basis",
    "games_played", "minutes", "pts", "fgm", "fga", "fg3m", "fg3a", "ftm", "fta",
    "oreb", "dreb", "reb", "ast", "stl", "blk", "tov", "pf", "source",
]


def wnba_rows(cache_dir):
    box = build.load_dataset("player_box", WNBA_SEASONS, cache_dir)
    schedules = build.load_dataset("wnba_schedule", WNBA_SEASONS, cache_dir)
    box = build.filter_regular_season(box, build.excluded_game_ids(box, schedules))
    rows = build.played(box).sort_values(["game_date", "game_id"])
    g = rows.groupby(["season", "athlete_id"])
    out = g[[
        "minutes", "points", "field_goals_made", "field_goals_attempted",
        "three_point_field_goals_made", "three_point_field_goals_attempted",
        "free_throws_made", "free_throws_attempted", "offensive_rebounds",
        "defensive_rebounds", "rebounds", "assists", "steals", "blocks",
        "turnovers", "fouls",
    ]].sum()
    out["games_played"] = g["game_id"].nunique()
    out["player_name"] = g["athlete_display_name"].last()
    # A traded player gets her last team, joined with " / " if she had several.
    out["team"] = g["team_display_name"].agg(lambda t: " / ".join(t.unique()))
    # ESPN lists one position per player (G, F or C); take her latest.
    out["position"] = g["athlete_position_abbreviation"].last()
    out = out.reset_index().rename(columns={
        "points": "pts", "field_goals_made": "fgm", "field_goals_attempted": "fga",
        "three_point_field_goals_made": "fg3m", "three_point_field_goals_attempted": "fg3a",
        "free_throws_made": "ftm", "free_throws_attempted": "fta",
        "offensive_rebounds": "oreb", "defensive_rebounds": "dreb", "rebounds": "reb",
        "assists": "ast", "steals": "stl", "blocks": "blk", "turnovers": "tov", "fouls": "pf",
    })
    out["league"] = "wnba"
    out["stat_basis"] = "season_total"
    out["source"] = "https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores"
    return out


def unrivaled_rows(path):
    u = pd.read_csv(path)
    u = u.rename(columns={"minutes_total_approx": "minutes_unused", "min_per_game": "minutes",
                          "source_url": "source"})
    u["league"] = "unrivaled"
    u["stat_basis"] = "per_game"
    u["position"] = pd.NA  # Unrivaled's site doesn't list positions
    return u


def main(unrivaled_csv, cache_dir):
    stacked = pd.concat([unrivaled_rows(unrivaled_csv), wnba_rows(cache_dir)], ignore_index=True)
    stacked = stacked[COLUMNS].sort_values(["league", "season", "player_name"])
    stacked.to_csv(OUT, index=False)
    print(f"Wrote {len(stacked)} rows to {OUT.name}")
    print(stacked.groupby(["league", "season"]).size().to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
