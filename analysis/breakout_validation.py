"""Check the breakout rule against people's judgment: WNBA Most Improved Player voting.

For each season 2016-2026, the top three in MIP voting (ties included) come from
data/breakout/mip_voting_2016-2026.csv (Basketball-Reference voting pages; each row
cites its source). For each one we report whether our rule calls her season a breakout
and, if not, which part of the rule she failed. MIP voters and our rule are measuring
related but different things, so a miss is something to explain, not automatically a bug.

Run:  python -m analysis.breakout_validation   (writes data/breakout/mip_check.csv)
"""

import pandas as pd

from analysis import breakout as b

OUT = b.OUT / "mip_check.csv"


def why_not(row, threshold) -> str:
    if pd.isna(row.season_before_found):
        return "no WNBA season the year before"
    if pd.isna(row.jump):
        return "no WNBA season the year before"
    reasons = []
    if row.jump < threshold:
        reasons.append(f"jump {row.jump:.1f} < {threshold:.1f}")
    if row.rank_next > b.TOP_N_AFTER:
        reasons.append(f"finished rank {int(row.rank_next)} (> {b.TOP_N_AFTER})")
    if row.former:
        reasons.append(f"former star (best rank {int(row.best_rank_so_far)})")
    return "; ".join(reasons)


def check(metric: str = "wnba") -> pd.DataFrame:
    df, threshold = b.label_breakouts(b.add_history(b.load(metric)))
    df["former"] = b.former_star(df)
    # Match MIP names to any name the player has used (married names change).
    names = df[["athlete_id", "player_name"]].drop_duplicates()
    mip = pd.read_csv(b.OUT / "mip_voting_2016-2026.csv")
    mip = mip.merge(names, on="player_name", how="left")
    before = df.assign(season=df.season + 1)   # the row for season s describes s -> s+1
    keep = ["athlete_id", "season", "breakout", "jump", "rank", "rank_next", "former", "best_rank_so_far"]
    out = mip.merge(before[keep], on=["athlete_id", "season"], how="left")
    out["season_before_found"] = out["rank"]
    out["rule_says_breakout"] = out.breakout.fillna(False).astype(bool)
    out["why_not"] = [("" if r.rule_says_breakout else why_not(r, threshold)) for r in out.itertuples()]
    cols = ["season", "mip_rank", "player_name", "team", "vote_share", "rule_says_breakout",
            "rank", "rank_next", "jump", "why_not", "source_url"]
    return out[cols].rename(columns={"rank": "rank_before", "rank_next": "rank_after"}).round(2)


if __name__ == "__main__":
    res = check()
    res.to_csv(OUT, index=False)
    winners = res[res.mip_rank == "1"]
    print(f"MIP winners caught: {winners.rule_says_breakout.sum()} of {len(winners)}")
    print(f"Top-3 vote-getters caught: {res.rule_says_breakout.sum()} of {len(res)}")
    print(res.drop(columns=["source_url"]).to_string(index=False))
