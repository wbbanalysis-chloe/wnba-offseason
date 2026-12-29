"""College (NCAA Division I) seasons for the player profiles.

SOURCE
sportsdataverse's ESPN women's college basketball box scores (one row = one
player in one game), released per season as parquet:
  https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_womens_college_basketball_player_boxscores
Downloaded into data/raw/ (git-ignored), like the WNBA pipeline does.

HOW A COLLEGE SEASON LINKS TO A WNBA PLAYER
1. Same ESPN ID. For players who reached college around 2016 or later, ESPN
   uses ONE athlete ID for college and pro (Caitlin Clark is 4433403 at Iowa and
   in Indiana).
2. Same name, right years. Older players had a separate college ID (Breanna
   Stewart is 17464 at UConn, 2998928 in the WNBA). For a WNBA player with no
   ID match, a college player with exactly the same name (accents and
   punctuation removed) whose college career ended in the 8 seasons up to her
   first WNBA season is linked, but ONLY if exactly one college player fits.
   Two or more candidates are not linked and are listed for review.
Either way, a college season after her first WNBA season is impossible and is
dropped. A few very old, small ESPN IDs were also reused for different people
(ID 1053 is Glory Johnson in the WNBA but someone else in 2007 college data),
so an ID match with a DIFFERENT name on one of those old IDs (below 100,000)
is dropped too. Every dropped or ambiguous case is in output/college_review.csv.

COVERAGE (checked 2026-12-16, see README)
  2017 on:    about 5,000-6,000 games a season, minutes for everyone.
  2014-2016:  about 1,600-1,800 games a season, mostly major-conference teams.
  2006-2013:  even fewer games, a player's games are often missing (Breanna
              Stewart has 14 of UConn's 38 in 2012-13), and almost no minutes.
A season is flagged PARTIAL in `notes` if it is before 2014, or if ESPN has
fewer than 25 games for her team that season.
College totals include conference and NCAA tournament games, because that's
how college season stats are normally reported (the WNBA rows are regular
season only).

Run on its own to download and check:  python -m player_profiles.college
"""

import ssl
from pathlib import Path
from urllib.request import urlopen

import certifi
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
RELEASE = ("https://github.com/sportsdataverse/sportsdataverse-data/releases/download/"
           "espn_womens_college_basketball_player_boxscores")
SEASONS = range(2006, 2027)  # 2006 = the 2005-06 season

RELIABLE_FROM = 2014   # before this, player rows are often missing
MIN_TEAM_GAMES = 25    # fewer games for her team that season = partial
YEARS_BEFORE_WNBA = 8  # window for name-only links (see above)
# ESPN's old pro-only IDs are small numbers and were also handed to unrelated
# college players (the three clashes found are IDs 491, 1048 and 1053).
LEGACY_PRO_ID_BELOW = 100_000

STATS = {
    "points": "points",
    "rebounds": "rebounds",
    "assists": "assists",
    "steals": "steals",
    "blocks": "blocks",
    "turnovers": "turnovers",
    "fgm": "field_goals_made",
    "fga": "field_goals_attempted",
    "ftm": "free_throws_made",
    "fta": "free_throws_attempted",
}


def raw_path(season, raw_dir=RAW_DIR):
    return Path(raw_dir) / f"wbb_player_box_{season}.parquet"


def download(seasons=SEASONS, raw_dir=RAW_DIR):
    """Fetch each season's file into data/raw/, skipping ones already there."""
    Path(raw_dir).mkdir(parents=True, exist_ok=True)
    context = ssl.create_default_context(cafile=certifi.where())
    for season in seasons:
        target = raw_path(season, raw_dir)
        if not target.exists():
            with urlopen(f"{RELEASE}/player_box_{season}.parquet", context=context) as r:
                target.write_bytes(r.read())


def aggregate(box: pd.DataFrame) -> pd.DataFrame:
    """Box score rows -> one row per player x season x team (season totals).

    Games where she was listed but didn't play (did_not_play) are dropped, the
    same rule as the WNBA pipeline. Minutes are summed only when EVERY game has
    minutes; otherwise the season's minutes are unknown (empty), not a
    too-small number.
    """
    played = box[box["did_not_play"] != True].copy()  # noqa: E712 (column can be None)
    played["athlete_id"] = pd.to_numeric(played["athlete_id"], errors="coerce")
    played = played.dropna(subset=["athlete_id"])
    played["athlete_id"] = played["athlete_id"].astype(int)
    keys = ["athlete_id", "season", "team_id"]
    agg = {v: (v, "sum") for v in STATS.values()}
    out = played.groupby(keys).agg(
        player_name=("athlete_display_name", "last"),
        team=("team_location", "last"),
        games=("game_id", "nunique"),
        minutes=("minutes", "sum"),
        minutes_missing=("minutes", lambda s: s.isna().sum()),
        **agg,
    ).reset_index()
    out.loc[out["minutes_missing"] > 0, "minutes"] = float("nan")
    return out.rename(columns={v: k for k, v in STATS.items()})


def _name_key(name):
    from player_profiles.build_profiles import name_key
    return name_key(name)


def read_seasons(seasons=SEASONS, raw_dir=RAW_DIR):
    cols = ["game_id", "season", "athlete_id", "athlete_display_name", "team_id",
            "team_location", "minutes", "did_not_play"] + list(STATS.values())
    return pd.concat([pd.read_parquet(raw_path(s, raw_dir), columns=cols) for s in seasons],
                     ignore_index=True)


def link_ids(c: pd.DataFrame, wnba: pd.DataFrame):
    """Map college athlete IDs to WNBA athlete IDs (rules 1 and 2 in the docstring).

    c:    aggregated college seasons (all players).
    wnba: one row per WNBA player: athlete_id, player_name, first_wnba.
    Returns (college_id -> wnba_id, review rows).
    """
    wnba = wnba.assign(k=wnba["player_name"].map(_name_key))
    career = c.groupby("athlete_id").agg(name=("player_name", "last"),
                                         first=("season", "min"), last=("season", "max"))
    career["k"] = career["name"].map(_name_key)

    links, review = {}, []
    by_id = wnba.set_index("athlete_id")
    for wid in set(by_id.index) & set(career.index):
        w, col = by_id.loc[wid], career.loc[wid]
        # A different name on an old, small pro ID is a reused ID. A different
        # name on a modern ID is a real name change (Nia Coffey is "Nia Brodie"
        # at ESPN now, Miela Goodchild became Miela Sowah).
        if w["k"] != col["k"] and wid < LEGACY_PRO_ID_BELOW:
            review.append({"wnba_id": wid, "wnba_name": w["player_name"], "college_id": wid,
                           "college_name": col["name"], "college_last": col["last"],
                           "first_wnba": w["first_wnba"], "status": "dropped_reused_id"})
        else:
            links[wid] = wid

    unmatched = wnba[~wnba["athlete_id"].isin(list(links.values()))]
    free = career[~career.index.isin(list(links))]
    for _, w in unmatched.iterrows():
        cand = free[(free["k"] == w["k"]) & (free["last"] <= w["first_wnba"])
                    & (free["last"] > w["first_wnba"] - YEARS_BEFORE_WNBA)]
        if len(cand) == 1:
            links[int(cand.index[0])] = int(w["athlete_id"])
        elif len(cand) > 1:
            for cid, col in cand.iterrows():
                review.append({"wnba_id": w["athlete_id"], "wnba_name": w["player_name"],
                               "college_id": cid, "college_name": col["name"],
                               "college_last": col["last"], "first_wnba": w["first_wnba"],
                               "status": "ambiguous_name_not_linked"})
    return links, pd.DataFrame(review)


def load_college(wnba: pd.DataFrame, seasons=SEASONS, raw_dir=RAW_DIR):
    """College seasons for WNBA players.

    wnba: one row per WNBA player with athlete_id, player_name, first_wnba.
    Returns (rows in the profile columns, review rows).
    """
    box = read_seasons(seasons, raw_dir)
    box_ids = pd.to_numeric(box["athlete_id"], errors="coerce")
    team_games = box.groupby(["season", "team_id"])["game_id"].nunique().rename("team_games")
    c = aggregate(box.assign(athlete_id=box_ids))
    c = c.join(team_games, on=["season", "team_id"])

    links, review = link_ids(c, wnba)
    c["wnba_id"] = c["athlete_id"].map(links)
    c = c.dropna(subset=["wnba_id"]).copy()
    c["wnba_id"] = c["wnba_id"].astype(int)
    first = wnba.set_index("athlete_id")["first_wnba"]
    late = c["season"] > c["wnba_id"].map(first)
    if late.any():
        extra = c[late].assign(status="dropped_after_wnba_debut")
        review = pd.concat([review, pd.DataFrame({
            "wnba_id": extra["wnba_id"], "wnba_name": extra["wnba_id"].map(wnba.set_index("athlete_id")["player_name"]),
            "college_id": extra["athlete_id"], "college_name": extra["player_name"],
            "college_last": extra["season"], "first_wnba": extra["wnba_id"].map(first),
            "status": extra["status"]})], ignore_index=True)
    c = c[~late]

    partial = (c["season"] < RELIABLE_FROM) | (c["team_games"] < MIN_TEAM_GAMES)
    notes = pd.Series("", index=c.index)
    notes[partial] = "Partial season: ESPN is missing some of her games"
    rows = pd.DataFrame({
        "athlete_id": c["wnba_id"],
        "player_name": c["player_name"],
        "league": "college",
        "competition": "NCAA Division I",
        "team": c["team"],
        "season_label": (c["season"] - 1).astype(str) + "-" + (c["season"] % 100).astype(str).str.zfill(2),
        "timeline_year": c["season"],
        "timeline_order": 0,
        "stat_basis": "season_total",
        "games": c["games"],
        "minutes": c["minutes"],
        **{k: c[k] for k in STATS},
        "ts_pct": float("nan"),
        "game_score_per40": float("nan"),
        "notes": notes,
        "source": "sportsdataverse ESPN women's college basketball player_box",
        "college_athlete_id": c["athlete_id"],
    })
    return rows.reset_index(drop=True), review


def wnba_players(wnba_seasons: pd.DataFrame) -> pd.DataFrame:
    """One row per WNBA player: athlete_id, player_name, first_wnba."""
    return (wnba_seasons.sort_values("season")
            .groupby("athlete_id")
            .agg(player_name=("player_name", "last"), first_wnba=("season", "min"))
            .reset_index())


if __name__ == "__main__":
    download()
    w = pd.read_parquet(ROOT / "data" / "clean" / "player_seasons.parquet")
    rows, review = load_college(wnba_players(w))
    print(f"{len(rows)} college seasons for {rows['athlete_id'].nunique()} WNBA players")
    print(review["status"].value_counts().to_string() if len(review) else "nothing to review")
