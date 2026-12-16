"""FIBA senior national-team events for the player profiles.

SOURCE
Each player's page on fiba.basketball (https://www.fiba.basketball/en/players/<id>)
has a "National Team: Senior" table: one row per event (Olympics, World Cup,
continental championships, qualifiers) with games played and points, rebounds
and assists PER GAME. There are no minutes on that page.

HOW THE INPUT FILE WAS MADE (2026-12-16, one-off; not re-run by the build)
1. FIBA player IDs: 94 came from the FIBA game-log links already in the
   overseas stints file; the rest from web searches of the form
   site:fiba.basketball/en/players "Name", for WNBA players with 500+ career
   WNBA minutes plus every player without US college history (the players
   most likely to have national-team play). A search hit counts only when the
   FIBA page's name equals the WNBA name after removing accents and punctuation.
2. Each player page was read and its senior table saved with
   parse_profile_markdown() below into inputs/fiba_national_team.csv, along
   with FIBA's birth date for her.
3. A link is kept only if FIBA's birth date equals our birth date for her
   (data/wnba_player_birthdates.csv). Mismatches go to output/fiba_review.csv.

Youth events (U16-U19) are left out: the profiles start at college.
"""

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIBA_CSV = ROOT / "player_profiles" / "inputs" / "fiba_national_team.csv"

ROW = re.compile(
    r"^\|\s*\[(?P<year>\d{4})\]\((?P<url>[^)]+)\)\s*\|\s*\[(?P<event>[^\]]+)\]\([^)]+\)\s*\|"
    r"\s*(?P<gp>[\d.]+)\s*\|\s*(?P<ppg>[\d.]+)\s*\|\s*(?P<rpg>[\d.]+)\s*\|\s*(?P<apg>[\d.]+)\s*\|"
    r"\s*(?P<eff>-?[\d.]+)\s*\|"
)


def parse_profile_markdown(md: str) -> list[dict]:
    """Rows of the 'National Team: Senior' table on a FIBA player page."""
    m = re.search(r"### National Team: Senior\n(.*?)(?:\n### |\Z)", md, re.S)
    if not m:
        return []
    rows = []
    for line in m.group(1).splitlines():
        r = ROW.match(line.strip())
        if not r:
            continue
        # .../events/<event-slug>/teams/<team-slug>/<id>-<name>
        parts = r["url"].split("/events/")[1].split("/")
        rows.append({
            "year": int(r["year"]),
            "event": r["event"].strip(),
            "event_slug": parts[0],
            "team_slug": parts[2] if len(parts) > 2 else "",
            "games": float(r["gp"]),
            "ppg": float(r["ppg"]),
            "rpg": float(r["rpg"]),
            "apg": float(r["apg"]),
            "eff_per_game": float(r["eff"]),
            "event_url": r["url"],
        })
    return rows


def team_name(slug: str) -> str:
    """'united-states-of-america' -> 'USA', 'new-zealand' -> 'New Zealand'."""
    if slug in ("usa", "united-states-of-america"):
        return "USA"
    return slug.replace("-", " ").title()


def load_fiba(path: Path = FIBA_CSV) -> pd.DataFrame:
    """FIBA rows in the profile columns (athlete_id instead of profile_id)."""
    f = pd.read_csv(path, dtype={"espn_athlete_id": int})
    f = f[f["dob_match"]]
    g = f["games"]
    return pd.DataFrame({
        "athlete_id": f["espn_athlete_id"],
        "player_name": f["player_name"],
        "league": "fiba",
        "competition": f["event"],
        "team": f["team_slug"].map(team_name),
        "season_label": f["year"].astype(str),
        "timeline_year": f["year"],
        # National-team windows are mostly in the WNBA summer break or after
        # the season, so they sort after that year's WNBA row.
        "timeline_order": 3,
        "stat_basis": "per_game_x_games_approx",
        "games": g,
        "minutes": float("nan"),  # FIBA's player page has no minutes
        "points": f["ppg"] * g,
        "rebounds": f["rpg"] * g,
        "assists": f["apg"] * g,
        "notes": "Totals rebuilt from FIBA's per-game averages; no minutes on FIBA's player page",
        "source": f["event_url"],
    })
