"""Build one consolidated career history per player, across every league we have.

WHY THIS EXISTS
Each league's stats live in their own file, with their own player names, their
own season labels and their own stat basis (totals vs per game). This script
puts them on one shared footing so a player's whole career reads as one
timeline: college, then WNBA summers, plus whatever she did each winter
(Unrivaled, Athletes Unlimited, an overseas club) and for her country (FIBA).

WHAT GOES IN
  data/clean/player_seasons.parquet         WNBA, from pipeline/build.py (totals)
  data/raw/wbb_player_box_*.parquet         college box scores (player_profiles/college.py
                                            downloads them; see that file for linking rules)
  player_profiles/inputs/fiba_national_team.csv  FIBA senior national-team events
                                            (collected once; see player_profiles/fiba.py)
  player_profiles/inputs/unrivaled_...csv   Unrivaled, PER GAME (unrivaled.basketball)
  player_profiles/inputs/athletes_...csv    Athletes Unlimited, season TOTALS
  player_profiles/inputs/offseason_...csv   overseas club stints, games + minutes only
  player_profiles/inputs/wnba_player_birthdates.csv
  player_profiles/name_overrides.csv        hand-approved name matches (see below)

WHAT COMES OUT (player_profiles/output/)
  player_league_seasons.csv  one row = one player x league x season x team/competition,
                             every league in the same columns
  players.csv                one row = one player (the profile "header")
  name_crosswalk.csv         how every non-WNBA name was linked (or not) to a
                             WNBA player, so every join can be audited
  college_review.csv         college links that were dropped or are ambiguous
  fiba_review.csv            FIBA links not used because the birth dates disagree
  profiles.json              the same data nested per player, for the website

HOW PLAYERS ARE LINKED
The WNBA data uses ESPN athlete IDs. Unrivaled and Athletes Unlimited only give
names, so names are matched to the WNBA file after removing accents and
punctuation ("Azurá Stevens" = "Azura Stevens"). Anything that needs judgement
(a nickname, a married name) is NOT guessed in code: it goes in
name_overrides.csv, which Chloe approves row by row. A player who never played
in the WNBA still gets a profile, with an ID like "au:taj-cole".

Run:  python player_profiles/build_profiles.py
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # so `python player_profiles/build_profiles.py` can import the package
HERE = ROOT / "player_profiles"
INPUTS = HERE / "inputs"
OUTPUT = HERE / "output"

WNBA_PARQUET = ROOT / "data" / "clean" / "player_seasons.parquet"
UNRIVALED_CSV = INPUTS / "unrivaled_player_stats_2025-2026.csv"
AU_CSV = INPUTS / "athletes_unlimited_player_stats_2022-2026.csv"
OVERSEAS_CSV = INPUTS / "offseason_overseas_stints_2024-2026.csv"
BIRTHDATES_CSV = INPUTS / "wnba_player_birthdates.csv"
OVERRIDES_CSV = HERE / "name_overrides.csv"
ID_MERGES_CSV = ROOT / "pipeline" / "id_merges.csv"

# Where a season sits inside its calendar year, so a career sorts in the order
# it was played. Winter leagues (Unrivaled Jan-Mar, Athletes Unlimited Feb-Mar,
# overseas Oct-Apr) all finish before that year's WNBA season starts in May.
# College also ends in spring; it gets order 0. FIBA national-team events
# sort after that year's WNBA season (see player_profiles/fiba.py).
TIMELINE_ORDER = {"college": 0, "winter": 1, "wnba": 2, "fiba": 3}

# The shared columns every league is put into. Anything a source doesn't have
# stays empty (NaN), never zero: "unknown" and "none" are different things.
COUNT_COLS = [
    "games", "minutes", "points", "rebounds", "assists", "steals", "blocks",
    "turnovers", "fgm", "fga", "ftm", "fta",
]
SEASON_COLS = (
    ["profile_id", "player_name", "league", "competition", "team",
     "season_label", "timeline_year", "timeline_order", "stat_basis"]
    + COUNT_COLS
    + ["mpg", "ppg", "rpg", "apg", "pts_per40", "reb_per40", "ast_per40",
       "ts_pct", "game_score_per40", "notes", "source"]
)


# --------------------------------------------------------------------------
# Names
# --------------------------------------------------------------------------
def name_key(name: str) -> str:
    """Normalise a name for matching: strip accents, punctuation and case.

    'Azurá Stevens' -> 'azura stevens', "N’dea Jones" -> 'ndea jones'.
    Deliberately NOT fuzzy: two different players can have very close names,
    so anything beyond accents/punctuation goes through name_overrides.csv.
    """
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    s = s.lower().replace("-", " ")
    s = re.sub(r"[^a-z ]", "", s)
    return " ".join(s.split())


def slugify(name: str) -> str:
    return name_key(name).replace(" ", "-")


# --------------------------------------------------------------------------
# Per-league loaders. Each returns rows in SEASON_COLS shape, except that
# `profile_id` is filled in later by link_players().
# --------------------------------------------------------------------------
def load_wnba(path: Path = WNBA_PARQUET) -> pd.DataFrame:
    w = pd.read_parquet(path)
    out = pd.DataFrame({
        "athlete_id": w["athlete_id"].astype(int),
        "player_name": w["player_name"],
        "league": "wnba",
        "competition": "WNBA",
        # A traded player has several teams in one season row; join them so
        # the season stays one row (the pipeline already summed her stats).
        "team": w["teams"].map(lambda t: " / ".join(list(t))),
        "season_label": w["season"].astype(str),
        "timeline_year": w["season"].astype(int),
        "timeline_order": TIMELINE_ORDER["wnba"],
        "stat_basis": "season_total",
        "games": w["games_played"],
        "minutes": w["minutes"],
        "points": w["points"],
        "rebounds": w["offensive_rebounds"] + w["defensive_rebounds"],
        "assists": w["assists"],
        "steals": w["steals"],
        "blocks": w["blocks"],
        "turnovers": w["turnovers"],
        "fgm": w["field_goals_made"],
        "fga": w["field_goals_attempted"],
        "ftm": w["free_throws_made"],
        "fta": w["free_throws_attempted"],
        "ts_pct": w["ts_pct"],
        "game_score_per40": w["game_score_per40"],
        "notes": "",
        "source": "sportsdataverse wehoop player_box (pipeline/build.py)",
    })
    return out


def load_unrivaled(path: Path = UNRIVALED_CSV) -> pd.DataFrame:
    u = pd.read_csv(path)
    g = u["games_played"]
    # Unrivaled publishes PER-GAME numbers. Season totals = per game x games.
    # They're approximate (per-game values are rounded to one decimal), which
    # is fine for a profile but noted in stat_basis.
    out = pd.DataFrame({
        "source_key": u["player_slug"],
        "player_name": u["player_name"],
        "league": "unrivaled",
        "competition": "Unrivaled",
        "team": u["team"],
        "season_label": u["season"].astype(str),
        "timeline_year": u["season"].astype(int),
        "timeline_order": TIMELINE_ORDER["winter"],
        "stat_basis": "per_game_x_games_approx",
        "games": g,
        "minutes": u["minutes_total_approx"],
        "points": u["pts"] * g,
        "rebounds": u["reb"] * g,
        "assists": u["ast"] * g,
        "steals": u["stl"] * g,
        "blocks": u["blk"] * g,
        "turnovers": u["tov"] * g,
        "fgm": u["fgm"] * g,
        "fga": u["fga"] * g,
        "ftm": u["ftm"] * g,
        "fta": u["fta"] * g,
        # No TS% for Unrivaled: a free throw there can be worth 1, 2 or 3
        # points, so the usual TS% formula (which assumes 1-point free throws)
        # would be wrong. Left empty rather than misleading.
        "ts_pct": float("nan"),
        "game_score_per40": float("nan"),
        "notes": "Totals rebuilt from per-game stats; free throws can be worth 1-3 points, so no TS%",
        "source": u["source_url"],
    })
    return out


def load_au(path: Path = AU_CSV) -> pd.DataFrame:
    a = pd.read_csv(path)
    out = pd.DataFrame({
        "source_key": a["player_name"].map(slugify),
        "player_name": a["player_name"],
        "league": "athletes_unlimited",
        "competition": "Athletes Unlimited",
        # AU re-drafts teams every week, so there is no season-long team.
        "team": "",
        "season_label": a["season"].astype(str),
        "timeline_year": a["season"].astype(int),
        "timeline_order": TIMELINE_ORDER["winter"],
        "stat_basis": "season_total",
        "games": a["games_played"],
        "minutes": a["MP"],
        "points": a["PTS"],  # basketball points, NOT 'TOTAL PTS' (AU leaderboard score)
        "rebounds": a["REB"],
        "assists": a["AST"],
        "steals": a["STL"],
        "blocks": a["B"],
        "turnovers": a["TOV"],
        "fgm": a["FGM"],
        "fga": a["FGA"],
        "ftm": a["FTM"],
        "fta": a["FTA"],
        "ts_pct": float("nan"),  # filled by add_rates() with the standard formula
        "game_score_per40": float("nan"),
        "notes": "Teams change weekly in AU, so no team is listed",
        "source": a["source_url"],
    })
    return out


def load_overseas(path: Path = OVERSEAS_CSV, merges: dict | None = None) -> pd.DataFrame:
    o = pd.read_csv(path, dtype={"espn_athlete_id": str})
    merges = merges or {}

    def one_id(raw):
        # Li Yueru is listed with both her old and new ESPN IDs ("a;b").
        # Apply the approved merge in pipeline/id_merges.csv so she ends up
        # under one ID, like in the WNBA data.
        if pd.isna(raw) or raw == "":
            return pd.NA
        ids = {merges.get(int(x), int(x)) for x in str(raw).split(";")}
        if len(ids) != 1:
            raise ValueError(f"overseas row has IDs that don't merge to one player: {raw}")
        return ids.pop()

    known = o["stats_status"].isin(["collected", "collected_eurobasket"])
    out = pd.DataFrame({
        "athlete_id": o["espn_athlete_id"].map(one_id).astype("Int64"),
        "source_key": o["player_name"].map(slugify),
        "player_name": o["player_name"],
        "league": "overseas",
        "competition": o["league"],
        "team": o["team"],
        "season_label": o["offseason"],
        # "2024-25" ends in 2025, before the 2025 WNBA season.
        "timeline_year": o["offseason"].str[:4].astype(int) + 1,
        "timeline_order": TIMELINE_ORDER["winter"],
        "stat_basis": "season_total",
        # Only games and minutes were collected overseas. Where no free source
        # had them, they stay EMPTY (unknown), not zero: she was there, we
        # just don't know how much she played.
        "games": o["games_played"].where(known),
        "minutes": o["minutes_total"].where(known),
        "notes": o["stats_status"].where(~known, "")
                 .replace({"not_available_free_sources": "Played here; games and minutes not available from free sources",
                           "not_found_on_fiba": "Listed on the roster; no FIBA game log (may not have played)",
                           "not_found_eurobasket": "Listed on the roster; no Eurobasket game log found"}),
        "source": o["stats_source_url"].fillna(o["roster_source"]),
    })
    for c in COUNT_COLS:
        if c not in out:
            out[c] = float("nan")
    out["ts_pct"] = float("nan")
    out["game_score_per40"] = float("nan")
    return out


# --------------------------------------------------------------------------
# Linking names to one player ID
# --------------------------------------------------------------------------
def build_name_index(wnba: pd.DataFrame) -> dict:
    """name_key -> ESPN athlete_id, from the WNBA file.

    Raises if two different WNBA players share a normalised name, because then
    a name match would be ambiguous.
    """
    pairs = wnba[["athlete_id", "player_name"]].drop_duplicates()
    pairs = pairs.assign(k=pairs["player_name"].map(name_key))
    clash = pairs.groupby("k")["athlete_id"].nunique()
    if (clash > 1).any():
        raise ValueError(f"WNBA names that collide after normalising: {list(clash[clash > 1].index)}")
    return dict(zip(pairs["k"], pairs["athlete_id"]))


def load_overrides(path: Path = OVERRIDES_CSV) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=["league", "source_name", "athlete_id", "evidence", "approved_on"])
    return pd.read_csv(path, dtype={"athlete_id": "Int64"})


def link_players(frame: pd.DataFrame, index: dict, overrides: pd.DataFrame, league_prefix: str):
    """Give every row a profile_id and record how it was matched.

    Order of precedence:
      1. An approved override in name_overrides.csv (approved_on filled in).
      2. An ESPN ID already in the source (overseas file).
      3. Exact match on the normalised name.
      4. No match -> she gets her own ID, e.g. "au:taj-cole".
    """
    ov = overrides[(overrides["league"] == frame["league"].iloc[0])
                   & overrides["approved_on"].notna()]
    ov = dict(zip(ov["source_name"], ov["athlete_id"]))
    pending = overrides[(overrides["league"] == frame["league"].iloc[0])
                        & overrides["approved_on"].isna()]
    pending = set(pending["source_name"])

    ids, methods = [], []
    for _, r in frame.iterrows():
        given = r.get("athlete_id", pd.NA)
        if r["player_name"] in ov:
            ids.append(str(int(ov[r["player_name"]])))
            methods.append("override_approved")
        elif pd.notna(given):
            ids.append(str(int(given)))
            methods.append("espn_id_in_source")
        elif name_key(r["player_name"]) in index:
            ids.append(str(int(index[name_key(r["player_name"])])))
            methods.append("name_match")
        else:
            ids.append(f"{league_prefix}:{r['source_key']}")
            methods.append("pending_review" if r["player_name"] in pending else "no_wnba_match")
    out = frame.copy()
    out["profile_id"] = ids
    out["match_method"] = methods
    return out


# --------------------------------------------------------------------------
# Rates
# --------------------------------------------------------------------------
def add_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Per-game, per-40 and TS%. Per 40 because a WNBA game is 40 minutes.

    Per-40 needs minutes; where minutes are unknown or zero the rate is empty.
    TS% = points / (2 * (FGA + 0.44 * FTA)), only where it isn't already set
    and the league uses 1-point free throws (so never for Unrivaled).
    """
    out = df.copy()
    g = out["games"].where(out["games"] > 0)
    m = out["minutes"].where(out["minutes"] > 0)
    out["mpg"] = out["minutes"] / g
    out["ppg"] = out["points"] / g
    out["rpg"] = out["rebounds"] / g
    out["apg"] = out["assists"] / g
    out["pts_per40"] = out["points"] / m * 40
    out["reb_per40"] = out["rebounds"] / m * 40
    out["ast_per40"] = out["assists"] / m * 40
    tsa = 2 * (out["fga"] + 0.44 * out["fta"])
    ts = out["points"] / tsa.where(tsa > 0)
    fill = out["ts_pct"].isna() & (out["league"] != "unrivaled")
    out.loc[fill, "ts_pct"] = ts[fill]
    return out


# --------------------------------------------------------------------------
# Assemble
# --------------------------------------------------------------------------
def build(write: bool = True, with_college: bool = True):
    merges_df = pd.read_csv(ID_MERGES_CSV)
    merges = dict(zip(merges_df["old_athlete_id"], merges_df["new_athlete_id"]))

    wnba = load_wnba()
    index = build_name_index(wnba)
    overrides = load_overrides()

    unr = link_players(load_unrivaled(), index, overrides, "unr")
    au = link_players(load_au(), index, overrides, "au")
    ovs = link_players(load_overseas(merges=merges), index, overrides, "ovs")
    wnba = wnba.assign(profile_id=wnba["athlete_id"].astype(str), match_method="wnba")

    frames = [wnba, unr, au, ovs]
    college_review = pd.DataFrame()
    if with_college:
        from player_profiles import college
        college.download()
        w = pd.read_parquet(WNBA_PARQUET)
        col, college_review = college.load_college(college.wnba_players(w))
        frames.append(col.assign(profile_id=col["athlete_id"].astype(str)))

    from player_profiles import fiba
    fiba_review = pd.DataFrame()
    if fiba.FIBA_CSV.exists():
        raw = pd.read_csv(fiba.FIBA_CSV)
        fiba_review = raw[~raw["dob_match"]].drop_duplicates("espn_athlete_id")
        fb = fiba.load_fiba()
        frames.append(fb.assign(profile_id=fb["athlete_id"].astype(str)))

    crosswalk = (
        pd.concat([unr, au, ovs])
        [["league", "player_name", "source_key", "profile_id", "match_method"]]
        .drop_duplicates()
        .sort_values(["league", "player_name"])
        .reset_index(drop=True)
    )

    seasons = pd.concat(frames, ignore_index=True)
    seasons = add_rates(seasons)
    seasons = seasons[SEASON_COLS].sort_values(
        ["profile_id", "timeline_year", "timeline_order", "league", "competition"]
    ).reset_index(drop=True)

    players = build_players(seasons)
    if write:
        OUTPUT.mkdir(exist_ok=True)
        seasons.to_csv(OUTPUT / "player_league_seasons.csv", index=False, float_format="%.4g")
        players.to_csv(OUTPUT / "players.csv", index=False)
        crosswalk.to_csv(OUTPUT / "name_crosswalk.csv", index=False)
        college_review.to_csv(OUTPUT / "college_review.csv", index=False)
        fiba_review.to_csv(OUTPUT / "fiba_review.csv", index=False)
        write_json(players, seasons, OUTPUT / "profiles.json")
    return seasons, players, crosswalk


def build_players(seasons: pd.DataFrame) -> pd.DataFrame:
    """One row per player: name, birth date, and which leagues/years she played."""
    dob = pd.read_csv(BIRTHDATES_CSV, dtype={"athlete_id": str})[["athlete_id", "date_of_birth"]]

    # Display name: the WNBA (ESPN) spelling when she has one, else the most
    # recent spelling from any league.
    s = seasons.sort_values(["timeline_year", "timeline_order"])
    # (College rows keep the name ESPN had then, e.g. Miela Goodchild before
    # she became Miela Sowah, so they are never used for the display name
    # when a WNBA name exists.)
    wnba_name = s[s["league"] == "wnba"].groupby("profile_id")["player_name"].last()
    any_name = s.groupby("profile_id")["player_name"].last()
    name = wnba_name.reindex(any_name.index).fillna(any_name)

    def years(league):
        sub = s[s["league"] == league]
        return sub.groupby("profile_id")["timeline_year"].agg(["min", "max"])

    p = pd.DataFrame({"player_name": name})
    p["leagues"] = s.groupby("profile_id")["league"].agg(lambda x: ";".join(sorted(set(x))))
    for lg in ["college", "wnba", "unrivaled", "athletes_unlimited", "overseas", "fiba"]:
        y = years(lg)
        p[f"{lg}_first"] = y["min"].reindex(p.index).astype("Int64")
        p[f"{lg}_last"] = y["max"].reindex(p.index).astype("Int64")
    p["wnba_minutes"] = s[s["league"] == "wnba"].groupby("profile_id")["minutes"].sum().reindex(p.index)
    p = p.reset_index().rename(columns={"index": "profile_id"})
    p["espn_athlete_id"] = p["profile_id"].where(p["profile_id"].str.isdigit(), "")
    p = p.merge(dob, left_on="espn_athlete_id", right_on="athlete_id", how="left").drop(columns="athlete_id")
    cols = ["profile_id", "player_name", "espn_athlete_id", "date_of_birth", "leagues"] + \
           [c for c in p.columns if c.endswith(("_first", "_last"))] + ["wnba_minutes"]
    return p[cols].sort_values("player_name").reset_index(drop=True)


def write_json(players: pd.DataFrame, seasons: pd.DataFrame, path: Path):
    """Nested per-player JSON for the website. NaN becomes null."""
    by_player = {pid: g for pid, g in seasons.groupby("profile_id", sort=False)}
    out = []
    for _, p in players.iterrows():
        rows = by_player[p["profile_id"]].drop(columns=["profile_id"])
        rows = json.loads(rows.to_json(orient="records", double_precision=4))
        head = json.loads(p.to_json(double_precision=4))
        head["seasons"] = rows
        out.append(head)
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    seasons, players, crosswalk = build()
    print(f"Wrote {len(seasons)} league-season rows for {len(players)} players")
    print(seasons["league"].value_counts().to_string())
    print("\nName matching (non-WNBA rows):")
    print(crosswalk.groupby(["league", "match_method"]).size().to_string())
