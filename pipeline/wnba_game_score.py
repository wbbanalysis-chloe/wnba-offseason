"""WNBA Game Score: a WNBA-calibrated version of Hollinger's Game Score.

Secondary metric, built after the main Study 1 results were known
(docs/decisions.md 2026-12-02). Hollinger's Game Score stays the main outcome.

The recipe (fixed for every season, past and future):
  * Shot values come from possession math with THAT season's league averages:
        made 2 = 2 - ppp      made 3 = 3 - ppp      made FT = 1 - 0.44 ppp
        missed FG = -ppp * (1 - orb)                missed FT = -0.44 ppp
    where ppp = league points per possession and orb = league offensive rebound rate.
  * The other seven weights (rebounds, assists, steals, blocks, turnovers, fouls) are
    fixed numbers in pipeline/wnba_game_score_weights.csv (version 1, fit on 2015-2026).
    They were estimated by regressing each player's game plus/minus on her box-score
    counts, comparing her only to teammates in the same team-season. `--refit` reruns
    that regression; a refit is a new version, not something the build does by itself.

Run:
  python -m pipeline.wnba_game_score            # writes data/clean/wnba_game_score.parquet
  python -m pipeline.wnba_game_score --refit    # prints the regression (doesn't change v1)
"""

import argparse
import ssl
from pathlib import Path
from urllib.request import urlopen

import certifi
import pandas as pd

from pipeline import build

WEIGHTS_PATH = Path(__file__).resolve().parent / "wnba_game_score_weights.csv"
OUTPUT_PATH = build.REPO_ROOT / "data" / "clean" / "wnba_game_score.parquet"
CONSTANTS_PATH = build.REPO_ROOT / "data" / "clean" / "wnba_league_constants.csv"
TEAM_BOX_TAG = "espn_wnba_team_boxscores"

# Free throw attempts that use up a possession (the standard 0.44 estimate, also used
# for TS% in build.add_rates). And-ones and technicals are why it isn't 0.5.
FT_POSSESSION_FACTOR = 0.44

SHOT_STATS = ["fg2m", "fg3m", "ftm", "fg_miss", "ft_miss"]
FIXED_STATS = ["oreb", "dreb", "ast", "stl", "blk", "tov", "pf"]
STATS = SHOT_STATS + FIXED_STATS

# Box-score column -> short name used in the formula.
RENAME = {"offensive_rebounds": "oreb", "defensive_rebounds": "dreb", "assists": "ast",
          "steals": "stl", "blocks": "blk", "turnovers": "tov", "fouls": "pf"}


def add_formula_counts(box):
    """Split shots into the counts the formula uses (made 2s, made 3s, misses...)."""
    d = box.rename(columns=RENAME)
    d["fg3m"] = d["three_point_field_goals_made"]
    d["fg2m"] = d["field_goals_made"] - d["fg3m"]
    d["ftm"] = d["free_throws_made"]
    d["fg_miss"] = d["field_goals_attempted"] - d["field_goals_made"]
    d["ft_miss"] = d["free_throws_attempted"] - d["free_throws_made"]
    return d


def league_constants(team_box):
    """Points per possession and offensive rebound rate, per season, from team box scores.

    Possessions = FGA - OREB + TOV + 0.44 FTA, summed over every team-game (both sides).
    """
    t = team_box.groupby("season")[["field_goals_attempted", "offensive_rebounds", "defensive_rebounds",
                                    "turnovers", "free_throws_attempted", "team_score"]].sum()
    poss = (t["field_goals_attempted"] - t["offensive_rebounds"] + t["turnovers"]
            + FT_POSSESSION_FACTOR * t["free_throws_attempted"])
    return pd.DataFrame({
        "ppp": t["team_score"] / poss,
        "orb_pct": t["offensive_rebounds"] / (t["offensive_rebounds"] + t["defensive_rebounds"]),
    })


def shot_weights(ppp, orb_pct):
    """Shot values from possession math: points scored minus the possession used."""
    return {
        "fg2m": 2 - ppp,
        "fg3m": 3 - ppp,
        "ftm": 1 - FT_POSSESSION_FACTOR * ppp,
        # A miss only costs the possession when the defense gets the rebound.
        "fg_miss": -ppp * (1 - orb_pct),
        "ft_miss": -FT_POSSESSION_FACTOR * ppp,
    }


def load_fixed_weights(path=WEIGHTS_PATH):
    w = pd.read_csv(path).set_index("stat")["weight"].to_dict()
    missing = set(FIXED_STATS) - set(w)
    if missing:
        raise ValueError(f"Weights file is missing {sorted(missing)}")
    return w


def score(counts, weights):
    """Sum of count x weight over every stat in the formula."""
    return sum(counts[s] * weights[s] for s in STATS)


def score_player_seasons(player_seasons, constants, fixed):
    """WNBA Game Score total and per 40, each season scored with its own shot values."""
    df = player_seasons.copy()
    df["wnba_game_score"] = float("nan")
    for season, idx in df.groupby("season").groups.items():
        c = constants.loc[season]
        w = {**fixed, **shot_weights(c["ppp"], c["orb_pct"])}
        df.loc[idx, "wnba_game_score"] = score(df.loc[idx], w)
    minutes = df["minutes"].where(df["minutes"] > 0)
    df["wnba_game_score_per40"] = df["wnba_game_score"] / minutes * 40
    return df


def demean_within(df, cols, group):
    """Subtract each group's average: 'compare only to teammates in the same team-season'."""
    return df[cols] - df.groupby(group)[cols].transform("mean")


def fit_weights(player_games):
    """Regress game plus/minus on box-score counts + minutes, team-season fixed effects,
    standard errors clustered by game. Returns the statsmodels fit."""
    import statsmodels.api as sm

    d = player_games[player_games["minutes"] > 0].dropna(subset=["plus_minus"]).copy()
    d["team_season"] = d["season"].astype(str) + "_" + d["team_id"].astype(str)
    X = demean_within(d, STATS + ["minutes"], "team_season")
    y = demean_within(d, ["plus_minus"], "team_season")["plus_minus"]
    return sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": d["game_id"]})


def download_team_box(seasons=build.SEASONS, raw_dir=build.RAW_DIR):
    raw_dir.mkdir(parents=True, exist_ok=True)
    context = ssl.create_default_context(cafile=certifi.where())
    for season in seasons:
        target = raw_dir / f"team_box_{season}.parquet"
        if not target.exists():
            with urlopen(f"{build.RELEASE_BASE}/{TEAM_BOX_TAG}/{target.name}", context=context) as response:
                target.write_bytes(response.read())


def load_inputs():
    """Regular-season player and team box scores, same game filters and ID merges as build.py."""
    build.download_raw()
    download_team_box()
    box = build.load_dataset("player_box")
    schedules = build.load_dataset("wnba_schedule")
    team_box = build.load_dataset("team_box")
    box = build.apply_id_merges(box, pd.read_csv(build.ID_MERGES_PATH))
    excluded = build.excluded_game_ids(box, schedules)
    box = build.played(build.filter_regular_season(box, excluded))
    team_box = build.filter_regular_season(team_box, excluded)
    box = box.assign(plus_minus=pd.to_numeric(box["plus_minus"].astype(str).str.replace("+", "", regex=False),
                                              errors="coerce"))
    return add_formula_counts(box), team_box


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--refit", action="store_true", help="print the plus/minus regression on all seasons")
    args = parser.parse_args()

    box, team_box = load_inputs()
    if args.refit:
        print(fit_weights(box).summary())
        return

    constants = league_constants(team_box)
    seasons = (box.groupby(["season", "athlete_id"])
                  .agg(player_name=("athlete_display_name", "last"), minutes=("minutes", "sum"),
                       **{s: (s, "sum") for s in STATS})
                  .reset_index())
    out = score_player_seasons(seasons, constants, load_fixed_weights())
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    out[["season", "athlete_id", "player_name", "minutes", "wnba_game_score", "wnba_game_score_per40"]] \
        .to_parquet(OUTPUT_PATH, index=False)
    constants.round(4).to_csv(CONSTANTS_PATH)
    print(f"Wrote {len(out)} player-seasons to {OUTPUT_PATH.relative_to(build.REPO_ROOT)}")


if __name__ == "__main__":
    main()
