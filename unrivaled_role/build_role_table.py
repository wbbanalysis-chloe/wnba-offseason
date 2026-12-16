"""Build unrivaled_role/role_table.csv: one row per player per offseason (2024-25, 2025-26).

Question: after an Unrivaled spot, did a player get a bigger WNBA role or a bigger
salary the next season than similar players who didn't play in Unrivaled?

Starts from the Study 1 table (data/study1/study1_analysis_table.csv), which already has
every player who played in the WNBA season before each offseason, where she spent that
offseason, and her minutes share, games share, Game Score per 40 and age. This adds:

- starts and team_starts_share (games started / her team's games), before and after,
  from the same sportsdataverse box scores and filters as pipeline/build.py;
- cap_hit and cap_share (cap hit / that season's salary cap), before and after, from
  unrivaled_role/wnba_salaries_2024-2026.csv (built by build_salaries.py);
- signing_after: how she signed for the season after (2026 only; see build_salaries.py),
  used to compare free agents with free agents.

Why cap share and not dollars: the 2026 CBA raised the cap from $1.5M to $7M, so a
dollar change from 2025 to 2026 is mostly the new deal. Share of the cap compares a
player's pay with what teams could spend that year.

Run: python unrivaled_role/build_role_table.py
"""

import sys
import unicodedata
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
from pipeline import build  # noqa: E402

HERE = Path(__file__).resolve().parent
STUDY1_TABLE = REPO_ROOT / "data" / "study1" / "study1_analysis_table.csv"
SALARIES = HERE / "wnba_salaries_2024-2026.csv"
OUT = HERE / "role_table.csv"
SEASONS = range(2024, 2027)

# Her Hoop Stats and ESPN spell a few players differently. Keys are after plain_name().
NAME_FIXES = {}


def plain_name(name):
    """Lowercase, no accents, no punctuation: "Azurá Stevens" -> "azura stevens"."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    cleaned = "".join(ch for ch in ascii_name.lower() if ch.isalnum() or ch == " ")
    key = " ".join(cleaned.split())
    return NAME_FIXES.get(key, key)


def season_starts(raw_dir=build.RAW_DIR):
    """Games started per player-season, from the same rows pipeline/build.py counts."""
    box = build.load_dataset("player_box", SEASONS, raw_dir)
    schedules = build.load_dataset("wnba_schedule", SEASONS, raw_dir)
    box = build.filter_regular_season(box, build.excluded_game_ids(box, schedules))
    merges = pd.read_csv(REPO_ROOT / "pipeline" / "id_merges.csv")
    box["athlete_id"] = box["athlete_id"].replace(dict(zip(merges.iloc[:, 0], merges.iloc[:, 1])))
    played = build.played(box)
    return played.groupby(["season", "athlete_id"], as_index=False).agg(
        starts=("starter", "sum"), games_in_box=("game_id", "nunique")
    )


def add_side(table, side, starts, salaries):
    """Add starts and salary columns for one side ("before" or "after")."""
    season_col = f"season_{side}"
    s = starts.rename(columns={"season": season_col, "starts": f"starts_{side}"})
    table = table.merge(s[[season_col, "athlete_id", f"starts_{side}"]], on=[season_col, "athlete_id"], how="left")
    # team games = games played / share of team games (both already in the Study 1 table)
    team_games = table[f"games_played_{side}"] / table[f"team_games_share_{side}"]
    table[f"team_starts_share_{side}"] = table[f"starts_{side}"] / team_games

    sal = salaries.rename(columns={"season": season_col, "cap_hit": f"cap_hit_{side}",
                                   "cap_share": f"cap_share_{side}", "signing": f"signing_{side}"})
    table = table.merge(
        sal[[season_col, "name_key", f"cap_hit_{side}", f"cap_share_{side}", f"signing_{side}"]],
        on=[season_col, "name_key"], how="left", validate="many_to_one",
    )
    return table


def build_table(raw_dir=build.RAW_DIR):
    table = pd.read_csv(STUDY1_TABLE)
    table["name_key"] = table["player_name"].map(plain_name)
    salaries = pd.read_csv(SALARIES)
    salaries["name_key"] = salaries["player_name"].map(plain_name)
    dupes = salaries.duplicated(["season", "name_key"])
    assert not dupes.any(), salaries[dupes]

    starts = season_starts(raw_dir)
    for side in ("before", "after"):
        table = add_side(table, side, starts, salaries)
    table = table.drop(columns="signing_before")  # the before seasons (2024, 2025) have none
    for stat in ("team_starts_share", "cap_share"):
        table[f"{stat}_change"] = table[f"{stat}_after"] - table[f"{stat}_before"]
    return table


def main():
    raw_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else build.RAW_DIR
    table = build_table(raw_dir)
    table.to_csv(OUT, index=False)
    print(f"Wrote {len(table)} rows to {OUT.relative_to(REPO_ROOT)}")
    for side in ("before", "after"):
        played = table[f"games_played_{side}"].fillna(0) > 0
        print(f"{side}: played {played.sum()}, with starts {table[f'starts_{side}'].notna().sum()}, "
              f"with salary {table[f'cap_hit_{side}'].notna().sum()}")


if __name__ == "__main__":
    main()
