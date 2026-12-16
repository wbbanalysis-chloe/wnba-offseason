"""Export the data the web app shows: web/src/data/unrivaled_players.json.

One entry per player who has played in Unrivaled (2025 and/or 2026). For each of her
Unrivaled seasons it carries:
- her Unrivaled per-game line (unrivaled_3on3/unrivaled_wnba_stats_2024-2026.csv,
  from unrivaled.basketball's stats pages);
- her WNBA season before and after that winter: Game Score per 40, share of team
  minutes, share of team games started, cap hit and share of the salary cap
  (unrivaled_role/role_table.csv).

The app never computes stats; it only displays what this file holds, so every number
on the site traces back to the analysis tables in this repository.

Run (from the repo root): python unrivaled_role/export_web_data.py
"""

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
UNRIVALED_STATS = REPO_ROOT / "unrivaled_3on3" / "unrivaled_wnba_stats_2024-2026.csv"
ROLE_TABLE = REPO_ROOT / "unrivaled_role" / "role_table.csv"
OUT = REPO_ROOT / "web" / "src" / "data" / "unrivaled_players.json"

POSITIONS = {"G": "Guard", "F": "Forward", "C": "Center"}


def plain_name(name):
    """Lowercase, no accents, no punctuation: "Azurá Stevens" -> "azura stevens"."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    cleaned = "".join(ch for ch in ascii_name.lower() if ch.isalnum() or ch == " ")
    return " ".join(cleaned.split())


def slugify(name):
    """URL piece for a player's page: "A'ja Wilson" -> "aja-wilson"."""
    return re.sub(r"\s+", "-", plain_name(name))


def num(value, digits=4):
    """JSON-safe number: NaN becomes null, floats are rounded to keep the file small."""
    if pd.isna(value):
        return None
    return round(float(value), digits)


def wnba_side(row, side):
    """The WNBA season before or after the winter, from one role_table row."""
    if row is None or pd.isna(row.get(f"games_played_{side}")):
        return None
    return {
        "season": int(row[f"season_{side}"]),
        "games": int(row[f"games_played_{side}"]),
        "minutes": num(row[f"minutes_{side}"], 0),
        "gameScorePer40": num(row[f"game_score_per40_{side}"], 2),
        "minutesShare": num(row[f"team_minutes_share_{side}"]),
        "startsShare": num(row[f"team_starts_share_{side}"]),
        "capHit": num(row[f"cap_hit_{side}"], 0),
        "capShare": num(row[f"cap_share_{side}"]),
    }


def build():
    stats = pd.read_csv(UNRIVALED_STATS)
    unrivaled = stats[stats["league"] == "unrivaled"].copy()
    wnba = stats[stats["league"] == "wnba"].copy()
    for df in (unrivaled, wnba):
        df["name_key"] = df["player_name"].map(plain_name)
    # Unrivaled's site lists no positions; use her most recent WNBA position.
    position = wnba.sort_values("season").groupby("name_key")["position"].last().map(POSITIONS)

    role = pd.read_csv(ROLE_TABLE)
    role = role[role["in_unrivaled"]].copy()
    role["name_key"] = role["player_name"].map(plain_name)
    # Unrivaled season S is the 2024-25 offseason for S = 2025, i.e. season_after == S.
    role_by_key = {(r.name_key, int(r.season_after)): r._asdict() for r in role.itertuples(index=False)}

    players = {}
    for r in unrivaled.sort_values(["name_key", "season"]).itertuples(index=False):
        p = players.setdefault(
            r.name_key,
            {"slug": slugify(r.player_name), "name": r.player_name,
             "position": position.get(r.name_key), "seasons": []},
        )
        match = role_by_key.get((r.name_key, int(r.season)))
        p["seasons"].append(
            {
                "unrivaledSeason": int(r.season),
                "team": None if pd.isna(r.team) else r.team,
                "unrivaled": {
                    "games": int(r.games_played),
                    "minutesPerGame": num(r.minutes, 1),
                    "pointsPerGame": num(r.pts, 1),
                    "reboundsPerGame": num(r.reb, 1),
                    "assistsPerGame": num(r.ast, 1),
                },
                "wnbaBefore": wnba_side(match, "before"),
                "wnbaAfter": wnba_side(match, "after"),
            }
        )
    out = sorted(players.values(), key=lambda p: p["name"])
    slugs = [p["slug"] for p in out]
    assert len(slugs) == len(set(slugs)), "two players share a URL slug"
    return out


def main():
    players = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"players": players}, ensure_ascii=False, indent=1) + "\n")
    seasons = sum(len(p["seasons"]) for p in players)
    matched = sum(s["wnbaBefore"] is not None for p in players for s in p["seasons"])
    print(f"Wrote {len(players)} players, {seasons} Unrivaled seasons ({matched} with a WNBA season before) "
          f"to {OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
