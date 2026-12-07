"""Predict 2027 WNBA breakout players from WNBA data alone.

Design choices (Chloe, 2026-12-07; logged in docs/decisions.md):
  * A BREAKOUT is season s+1 where a player's Game Score per team game jumps by at least
    the 95th percentile of all year-over-year jumps (2015-2026) AND she ends the season in
    the league's top 40 by Game Score per team game, AND she isn't a former star:
    never top 10, and not a top-20 player who missed 40%+ of the season before
    (so stars coming back from injury, like Caitlin Clark 2026, don't count).
  * "Game Score per team game" = season total Game Score / her team's games. It mixes how
    well she plays per minute (Game Score per 40) with how much she plays (minutes share).
  * Candidates for 2027 played at least 200 WNBA minutes in 2026 and are not former stars (see former_star).
    The same 200-minute floor applies to the past seasons the model learns from.
    `minutes_sensitivity` reruns everything at 100/200/300/400 minutes.
  * Two rankings, side by side:
      1. a logistic regression fit on past seasons (gives each player a probability), and
      2. a plain checklist: under 12% of team minutes, 200+ minutes, age 29 or under,
         ranked by Game Score per 40.
    The checklist's cutoffs were chosen AFTER looking at every past season, so its
    backtest score is flattering. The model's backtest is the fair one.
  * Players listed in analysis/breakout_exclusions.csv are removed from the 2027 list
    only (analyst judgment, with the reason logged). The backtest is unchanged.
  * Main metric is the WNBA Game Score (Chloe, 2026-12-07: it fits the women's game
    better). `--metric hollinger` reruns everything with Hollinger's Game Score as a check.

Run:
  python -m analysis.breakout                     # WNBA Game Score (main)
  python -m analysis.breakout --metric hollinger  # check
Writes CSVs to data/breakout/.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "breakout"
EXCLUSIONS = ROOT / "analysis" / "breakout_exclusions.csv"

JUMP_QUANTILE = 0.95   # top 5% of year-over-year jumps
TOP_N_AFTER = 40       # must end the breakout season in the top 40
# "Former star" (Chloe, 2026-12-07): her jump is a comeback, not a breakout, if she was
# once top STAR_RANK_ALWAYS, or once top STAR_RANK and missed many games this season
# (played under HURT_GAMES_SHARE of her team's games). A top-20 player who stayed healthy
# in a smaller role (Jessica Shepard 2025) can still break out.
STAR_RANK_ALWAYS = 10
STAR_RANK = 20
HURT_GAMES_SHARE = 0.6
MIN_MINUTES = 200      # candidate must have played this many minutes the season before
TOP_K = 10             # size of each season's "named" list in the backtest
FIRST_TEST_SEASON = 2018  # predict 2019 onward, so the first fit has 3 seasons of history

# Features the model sees, all from the season BEFORE the one being predicted.
FEATURES = ["gs40", "team_minutes_share", "age_at_season_start", "ts_pct",
            "team_games_share", "yrs", "minutes"]


def load(metric: str = "wnba") -> pd.DataFrame:
    """One row per player-season with the metric chosen as `gs` (season total) and `gs40`."""
    ps = pd.read_parquet(CLEAN / "player_seasons.parquet")
    if metric == "wnba":
        w = pd.read_parquet(CLEAN / "wnba_game_score.parquet")
        ps = ps.merge(w[["season", "athlete_id", "wnba_game_score", "wnba_game_score_per40"]],
                      on=["season", "athlete_id"], how="left", validate="one_to_one")
        ps["gs"], ps["gs40"] = ps.wnba_game_score, ps.wnba_game_score_per40
    else:
        ps["gs"], ps["gs40"] = ps.game_score, ps.game_score_per40
    return ps


def add_history(ps: pd.DataFrame) -> pd.DataFrame:
    """Add rank, career-so-far info and next season's outcome to each player-season."""
    df = ps.copy()
    # team_games_share = games she played / her team's games, so this recovers team games.
    df["team_games"] = df.games_played / df.team_games_share
    df["gs_per_team_game"] = df.gs / df.team_games
    df["rank"] = df.groupby("season").gs_per_team_game.rank(ascending=False, method="min")
    df = df.sort_values(["athlete_id", "season"])
    # Seasons seen so far, counting this one. Data starts in 2015, so veterans who
    # debuted earlier are undercounted in early seasons (a known limitation).
    df["yrs"] = df.groupby("athlete_id").cumcount() + 1
    # Best rank up to and including this season: used to rule out former stars.
    df["best_rank_so_far"] = df.groupby("athlete_id")["rank"].cummin()
    # Players change names (marriage etc.) under the same ID; show the latest one.
    df["name"] = df.groupby("athlete_id").player_name.transform("last")

    nxt = df[["athlete_id", "season", "gs_per_team_game", "rank"]].copy()
    nxt["season"] -= 1
    df = df.merge(nxt, on=["athlete_id", "season"], how="left", suffixes=("", "_next"),
                  validate="one_to_one")
    df["jump"] = df.gs_per_team_game_next - df.gs_per_team_game
    return df


def former_star(df: pd.DataFrame) -> pd.Series:
    """True if a jump from this season would be a star's comeback, not a breakout."""
    return ((df.best_rank_so_far <= STAR_RANK_ALWAYS)
            | ((df.best_rank_so_far <= STAR_RANK) & (df.team_games_share < HURT_GAMES_SHARE)))


def label_breakouts(df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Flag breakouts. `breakout` on a row for season s means she broke out in s+1."""
    threshold = df.jump.quantile(JUMP_QUANTILE)   # jumps exist only for returning players
    df = df.copy()
    df["breakout"] = ((df.jump >= threshold)
                      & (df.rank_next <= TOP_N_AFTER)
                      & ~former_star(df))
    return df, threshold


def candidate_pool(df: pd.DataFrame, min_minutes: int = MIN_MINUTES) -> pd.DataFrame:
    """Players who could break out next season: enough minutes, never a star."""
    pool = df[(df.minutes >= min_minutes) & ~former_star(df)].copy()
    # A handful of tiny-minute outliers have extreme per-40 numbers; cap them so one
    # player can't dominate the fit. (Rarely binds at 200+ minutes.)
    pool["gs40"] = pool.gs40.clip(-5, 30)
    return pool


def fit_model(train: pd.DataFrame, features=None):
    """Logistic regression on standardized features (each feature: mean 0, SD 1).

    Standardizing puts every coefficient on the same scale, so you can read
    "a 1-SD higher Game Score per 40 raises the log-odds of a breakout by b".
    """
    features = features or FEATURES
    mu, sd = train[features].mean(), train[features].std()
    X = sm.add_constant((train[features] - mu) / sd)
    model = sm.Logit(train.breakout.astype(int), X).fit(disp=0)
    return model, mu, sd


def predict(model, mu, sd, df: pd.DataFrame, features=None) -> pd.Series:
    features = features or FEATURES
    X = sm.add_constant((df[features] - mu) / sd, has_constant="add")
    return model.predict(X)


def checklist_score(df: pd.DataFrame) -> pd.Series:
    """Plain-language rule: small role, young enough, then rank by Game Score per 40."""
    # The minutes floor is already applied by candidate_pool (MIN_MINUTES).
    ok = (df.team_minutes_share < 0.12) & (df.age_at_season_start <= 29)
    return df.gs40.where(ok, -np.inf)


def backtest(pool: pd.DataFrame, last_season: int) -> pd.DataFrame:
    """Rolling forecast: for each season s, fit only on seasons before s, name a top 10
    for s+1, then count how many actually broke out. This is how it would have done
    if we had run it each winter."""
    rows = []
    for s in range(FIRST_TEST_SEASON, last_season):
        train, test = pool[pool.season < s], pool[pool.season == s].copy()
        model, mu, sd = fit_model(train)
        test["model_p"] = predict(model, mu, sd, test)
        test["check"] = checklist_score(test)
        top_m = test.nlargest(TOP_K, "model_p")
        top_c = test[np.isfinite(test.check)].nlargest(TOP_K, "check")
        rows.append({
            "predicting_season": s + 1,
            "candidates": len(test),
            "actual_breakouts": int(test.breakout.sum()),
            "model_hits_in_top10": int(top_m.breakout.sum()),
            "checklist_hits_in_top10": int(top_c.breakout.sum()),
            "expected_hits_if_random": round(TOP_K * test.breakout.mean(), 2),
            "model_hits": ", ".join(top_m[top_m.breakout].name),
            "checklist_hits": ", ".join(top_c[top_c.breakout].name),
            "missed": ", ".join(test[test.breakout & ~test.index.isin(top_m.index)
                                     & ~test.index.isin(top_c.index)].name),
        })
    return pd.DataFrame(rows)


def drop_exclusions(now: pd.DataFrame, predicting_season: int) -> pd.DataFrame:
    """Remove players Chloe excluded by hand from the forward-looking list.

    Exclusions live in analysis/breakout_exclusions.csv with a reason, so they are
    visible and auditable. They only affect the list for `predicting_season`: past
    seasons, the backtest and the model fit are unchanged."""
    ex = pd.read_csv(EXCLUSIONS)
    ids = ex.loc[ex.predicting_season == predicting_season, "athlete_id"]
    return now[~now.athlete_id.isin(ids)]


def minutes_sensitivity(df: pd.DataFrame, last: int, floors=(100, 200, 300, 400)) -> pd.DataFrame:
    """Rerun the backtest and the next-season top 10 at several minutes floors.

    A higher floor drops noisy small samples, but it also drops players who later
    broke out from a small role, so the pool has fewer breakouts to find."""
    rows = []
    for floor in floors:
        pool = candidate_pool(df, floor)
        bt = backtest(pool, last)
        hist, now = pool[pool.season < last], pool[pool.season == last].copy()
        now = drop_exclusions(now, last + 1)
        model, mu, sd = fit_model(hist)
        now["p"] = predict(model, mu, sd, now)
        now["c"] = checklist_score(now)
        rows.append({
            "min_minutes": floor,
            "candidates_per_season": round(len(hist) / hist.season.nunique()),
            "breakouts_in_backtest_pool": int(bt.actual_breakouts.sum()),
            "model_hits_of_80": int(bt.model_hits_in_top10.sum()),
            "checklist_hits_of_80": int(bt.checklist_hits_in_top10.sum()),
            "random_hits_of_80": round(bt.expected_hits_if_random.sum(), 1),
            f"model_top10_{last + 1}": ", ".join(now.nlargest(TOP_K, "p").name),
            f"checklist_top10_{last + 1}": ", ".join(now[np.isfinite(now.c)].nlargest(TOP_K, "c").name),
        })
    return pd.DataFrame(rows)


def main(metric: str = "wnba") -> None:
    df, threshold = label_breakouts(add_history(load(metric)))
    last = int(df.season.max())
    pool = candidate_pool(df)
    history = pool[pool.season < last]       # seasons whose next season we know
    now = pool[pool.season == last].copy()   # 2026 players -> 2027 candidates
    now = drop_exclusions(now, last + 1)     # hand exclusions, see breakout_exclusions.csv

    bt = backtest(pool, last)

    model, mu, sd = fit_model(history)
    now["model_probability"] = predict(model, mu, sd, now)
    now["checklist"] = np.isfinite(checklist_score(now))
    now["model_rank"] = now.model_probability.rank(ascending=False, method="min").astype(int)
    c = now[now.checklist].copy()
    c["checklist_rank"] = c.gs40.rank(ascending=False, method="min").astype(int)
    now = now.merge(c[["athlete_id", "checklist_rank"]], on="athlete_id", how="left")
    cols = ["name", "teams", "age_at_season_start", "yrs", "minutes", "team_minutes_share",
            "gs40", "ts_pct", "rank", "model_probability", "model_rank", "checklist_rank"]
    cands = now[(now.model_rank <= 15) | (now.checklist_rank <= 15)][cols]
    cands = cands.sort_values(["model_rank"]).round(3)
    cands["teams"] = cands.teams.map(" / ".join)   # stored as an array of team names

    past = df[df.breakout][["season", "name", "age_at_season_start", "minutes",
                            "team_minutes_share", "gs40", "rank", "rank_next"]].copy()
    past["season"] += 1
    past = past.rename(columns={"season": "breakout_season", "rank": "rank_before",
                                "rank_next": "rank_after"}).sort_values("breakout_season")

    OUT.mkdir(parents=True, exist_ok=True)
    tag = "" if metric == "wnba" else "_hollinger"
    cands.to_csv(OUT / f"candidates_{last + 1}{tag}.csv", index=False)
    bt.to_csv(OUT / f"backtest{tag}.csv", index=False)
    past.round(3).to_csv(OUT / f"past_breakouts{tag}.csv", index=False)
    sens = minutes_sensitivity(df, last)
    sens.to_csv(OUT / f"minutes_sensitivity{tag}.csv", index=False)

    coefs = model.params.drop("const").round(2)
    print(f"Metric: {metric}. Jump threshold (95th pct): {threshold:.2f} Game Score per team game")
    print(f"Past breakouts: {len(past)}  | candidate pool (2015-{last - 1}): {len(history)}, "
          f"of whom {int(history.breakout.sum())} broke out")
    print("\nBacktest:\n" + bt.drop(columns=["model_hits", "checklist_hits", "missed"]).to_string(index=False))
    print(f"Totals: model {bt.model_hits_in_top10.sum()}, checklist {bt.checklist_hits_in_top10.sum()}, "
          f"random {bt.expected_hits_if_random.sum():.1f}, out of {TOP_K * len(bt)} picks")
    print("\nModel coefficients (per 1 SD):", coefs.to_dict())
    print("\nMinutes-floor sensitivity:\n" + sens.iloc[:, :6].to_string(index=False))
    print(f"\n{last + 1} candidates:\n" + cands.drop(columns=["teams"]).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--metric", choices=["wnba", "hollinger"], default="wnba")
    main(ap.parse_args().metric)
