"""Team context and opportunity for the breakout analysis (exploratory).

Chloe asked (2026-12-07) whether these help predict breakouts:
  1. OPPORTUNITY: minutes that opened up on her next-season team because teammates
     left, or got hurt during the season.
  2. TEAM CONTEXT: a head-coach change on her next-season team, and playing for an
     expansion team.

Everything here describes season s+1 (the season being predicted), measured on the team
she played the most minutes for in s+1. So these are things you only know once rosters
settle (after free agency) or, for in-season injuries, only in hindsight:

  returning_competition   Sum of her s+1 teammates' team-minutes share in season s (from
                          any team). About 1.0 = a full rotation of last year's minutes
                          is back; low = minutes are up for grabs. Known after free agency.
                          A rookie teammate counts 0, since she has no season s.
  in_season_absence       Of those returning teammates' season-s minutes share, how much
                          went unused in s+1 because they missed games (injury, rest,
                          suspension). Hindsight only: not usable for a forecast.
  changed_team            She played for a different main team in s+1 than in s.
  expansion_team          Her s+1 team was in its first season (GSV 2025, POR/TOR 2026).
  coach_change            Her s+1 team had a different head coach in s+1 than in s
                          (data/breakout/head_coaches.csv, hand-compiled with sources).
                          Expansion teams count as a coach change.

Run:  python -m analysis.breakout_context
"""

from pathlib import Path

import numpy as np
import pandas as pd

from analysis import breakout as b
from pipeline import build as B

ROOT = Path(__file__).resolve().parents[1]
COACHES = ROOT / "data" / "breakout" / "head_coaches.csv"
EXPANSION = {"Golden State Valkyries": 2025, "Portland Fire": 2026, "Toronto Tempo": 2026}
# Relocations are the same franchise, not a team change for the player.
SAME_FRANCHISE = {"San Antonio Stars": "Las Vegas Aces", "Tulsa Shock": "Dallas Wings"}


def load_box() -> pd.DataFrame:
    """Regular-season box rows with the pipeline's filters and ID merges.
    Keeps did-not-play and inactive rows: a row means she was on the roster.
    Needs data/raw/ from `python pipeline/build.py`, which downloads it."""
    box = B.load_dataset("player_box")
    box = B.filter_regular_season(box, B.excluded_game_ids(box, B.load_dataset("wnba_schedule")))
    return B.apply_id_merges(box, pd.read_csv(B.ID_MERGES_PATH))


def main_teams(box: pd.DataFrame) -> pd.DataFrame:
    """Each player's main team per season: most minutes, then most roster rows."""
    g = (box.assign(m=box.minutes.fillna(0))
         .groupby(["season", "athlete_id", "team_display_name"], as_index=False)
         .agg(minutes=("m", "sum"), rows=("game_id", "size")))
    g = g.sort_values(["minutes", "rows"], ascending=False)
    return g.drop_duplicates(["season", "athlete_id"])[["season", "athlete_id", "team_display_name"]] \
            .rename(columns={"team_display_name": "team"})


def opportunity(box: pd.DataFrame, ps: pd.DataFrame) -> pd.DataFrame:
    """returning_competition and in_season_absence for every (player, season s) whose
    player appears on a roster in s+1. Indexed by the season-s row."""
    roster = box[["season", "athlete_id", "team_display_name"]].drop_duplicates() \
        .rename(columns={"team_display_name": "team"})
    share = ps[["season", "athlete_id", "team_minutes_share", "team_games_share"]]
    mains = main_teams(box)

    rows = []
    for s in sorted(ps.season.unique())[:-1]:
        nxt = roster[roster.season == s + 1]
        prev = share[share.season == s].set_index("athlete_id").team_minutes_share
        games_next = share[share.season == s + 1].set_index("athlete_id").team_games_share
        for team, mates in nxt.groupby("team"):
            ids = mates.athlete_id.unique()
            # A player traded mid-season appears on two rosters; counting her on both is
            # a small overstatement that we accept.
            s_share = prev.reindex(ids).fillna(0)
            missed = 1 - games_next.reindex(ids).fillna(0)   # on roster but never played -> missed all
            for pid in ids:
                others = s_share.drop(pid)
                rows.append({"season": s, "athlete_id": pid, "next_team": team,
                             "returning_competition": others.sum(),
                             "in_season_absence": (others * missed.drop(pid)).sum()})
    opp = pd.DataFrame(rows)
    # Keep only her main s+1 team.
    m = mains.assign(season=mains.season - 1).rename(columns={"team": "next_team"})
    opp = opp.merge(m, on=["season", "athlete_id", "next_team"], how="inner")
    this_team = mains.rename(columns={"team": "this_team"})
    opp = opp.merge(this_team, on=["season", "athlete_id"], how="left")
    franchise = lambda t: t.replace(SAME_FRANCHISE)
    opp["changed_team"] = (franchise(opp.this_team) != franchise(opp.next_team)).astype(int)
    opp["expansion_team"] = opp.apply(lambda r: int(EXPANSION.get(r.next_team) == r.season + 1), axis=1)
    return opp


def add_coach_change(opp: pd.DataFrame) -> pd.DataFrame:
    """coach_change = the coach who STARTED season s+1 differs from the coach who ENDED
    season s, for her s+1 team (franchise). A mid-season interim who keeps the job is
    not a change. Expansion teams have no season s, so they count as a change."""
    c = pd.read_csv(COACHES)   # season, team, coach_at_start, coach_at_end, source_url
    c["franchise"] = c.team.replace(SAME_FRANCHISE)
    start = c[["season", "franchise", "coach_at_start"]].assign(season=lambda d: d.season - 1)
    end = c[["season", "franchise", "coach_at_end"]]
    o = opp.assign(franchise=opp.next_team.replace(SAME_FRANCHISE))
    o = o.merge(start, on=["season", "franchise"], how="left").merge(end, on=["season", "franchise"], how="left")
    o["coach_change"] = (o.coach_at_start != o.coach_at_end).astype(int)
    return o.drop(columns=["franchise", "coach_at_start", "coach_at_end"])


CONTEXT = ["returning_competition", "changed_team", "expansion_team", "coach_change"]
HINDSIGHT = ["in_season_absence"]


def build(metric: str = "wnba") -> pd.DataFrame:
    """Candidate pool (all seasons) with the context columns attached."""
    df, _ = b.label_breakouts(b.add_history(b.load(metric)))
    opp = add_coach_change(opportunity(load_box(), b.load(metric)))
    return b.candidate_pool(df).merge(opp, on=["season", "athlete_id"], how="left")


def backtest_variants(pool: pd.DataFrame, last: int) -> pd.DataFrame:
    """Same rolling backtest as analysis.breakout, for several feature sets. To compare
    fairly, every variant uses only candidates who were on a roster the next season
    (known once rosters settle), since the context columns need her next team."""
    pool = pool[pool.next_team.notna()].copy()
    variants = {
        "box score only (current model)": b.FEATURES,
        "+ team context (known after free agency)": b.FEATURES + CONTEXT,
        "+ team context + in-season injuries (hindsight)": b.FEATURES + CONTEXT + HINDSIGHT,
    }
    rows = []
    for name, feats in variants.items():
        hits = rand = 0
        for s in range(b.FIRST_TEST_SEASON, last):
            train, test = pool[pool.season < s], pool[pool.season == s].copy()
            # A column with no variation in the training seasons (expansion before 2024)
            # can't be fit; leave it out for that season.
            use = [f for f in feats if train[f].std() > 0]
            model, mu, sd = b.fit_model(train, use)
            test["p"] = b.predict(model, mu, sd, test, use)
            hits += int(test.nlargest(b.TOP_K, "p").breakout.sum())
            rand += b.TOP_K * test.breakout.mean()
        rows.append({"features": name, "hits_of_80": hits, "random_hits": round(rand, 1),
                     "breakouts_to_find": int(pool[(pool.season >= b.FIRST_TEST_SEASON) & (pool.season < last)].breakout.sum())})
    return pd.DataFrame(rows)


def breakout_rates(pool: pd.DataFrame) -> dict:
    """How often candidates broke out, split by each context factor (2015-2025)."""
    p = pool[pool.next_team.notna() & (pool.season < pool.season.max())]
    g = lambda col: p.groupby(col).breakout.agg(candidates="size", breakouts="sum", rate="mean").round(3)
    return {
        "expansion_team": g("expansion_team"),
        "coach_change": g("coach_change"),
        "changed_team": g("changed_team"),
        "returning_competition": g(pd.cut(p.returning_competition, [0, .7, .85, 1.0, 3])),
        "in_season_absence (hindsight)": g(pd.cut(p.in_season_absence, [-.01, .1, .2, .3, 2])),
    }


if __name__ == "__main__":
    pool = build()
    last = int(pool.season.max())
    rates = breakout_rates(pool)
    for k, t in rates.items():
        print(f"\n{k}\n{t}")
    pd.concat({k: t.reset_index().rename(columns={t.index.name: "group"}).astype({"group": str})
               for k, t in rates.items()}, names=["factor"]).reset_index(level=0) \
        .to_csv(b.OUT / "context_rates.csv", index=False)
    bt = backtest_variants(pool, last)
    print("\n" + bt.to_string(index=False))
    bt.to_csv(b.OUT / "context_backtest.csv", index=False)
