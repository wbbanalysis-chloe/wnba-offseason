"""Build the attendance tables for the LA launch project (part 1 of 3).

Question this feeds: can Los Angeles fill Unrivaled's 3,000-seat Santa Monica venue in
2028, and which fans and matchups should the league go after? Part 1 looks at the best
public record of LA's appetite for women's pro basketball: Sparks home crowds.

Writes two files next to this script:

- attendance_games.csv: one row per WNBA regular-season game, 2015-2026, with the
  announced attendance, the home team, the visitor, the venue, the local day of the
  week and month, and whether it was on national TV.
- visitor_players.csv: for 2023-2026, one row per visiting player per game, with
  whether she played. The notebook uses it to ask whether a star's presence (not just
  her team's) moves the crowd, by comparing her team's road games with and without her.

Source: the sportsdataverse wehoop-wnba-data schedules and player box scores, the same
files pipeline/build.py downloads into data/raw/.

Rules (each is logged in docs/decisions.md, 2026-12-29):
- Regular season only. All-Star games, the Commissioner's Cup championship and
  neutral-site games in another city (e.g. Atlanta's 2025 game in Vancouver) are left out,
  because their crowds say nothing about the home market.
- Attendance of 0 or missing is stored as empty, not zero. That is every 2020 game (the
  bubble) and some 2021 games (COVID limits).
- Day of week and month use the home team's local time. ESPN stores tip-off in UTC, and
  a 7 p.m. Pacific tip is already the next day in UTC.

Run: python la_launch/build_attendance.py
"""

import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
from pipeline import build  # noqa: E402

HERE = Path(__file__).resolve().parent
GAMES_OUT = HERE / "attendance_games.csv"
PLAYERS_OUT = HERE / "visitor_players.csv"
SEASONS = range(2015, 2027)
PLAYER_SEASONS = range(2023, 2027)

# Every franchise that has hosted a regular-season game since 2015, and its time zone.
# Anything else in home_abbreviation is an All-Star team (EAST, WIL, CLA, COOP, ...).
TEAM_TZ = {
    "ATL": "America/New_York",
    "CON": "America/New_York",
    "CONN": "America/New_York",
    "IND": "America/New_York",
    "NY": "America/New_York",
    "WSH": "America/New_York",
    "TOR": "America/Toronto",
    "CHI": "America/Chicago",
    "DAL": "America/Chicago",
    "MIN": "America/Chicago",
    "SA": "America/Chicago",
    "TUL": "America/Chicago",
    "PHX": "America/Phoenix",  # Arizona has no daylight saving time
    "LA": "America/Los_Angeles",
    "LV": "America/Los_Angeles",
    "SEA": "America/Los_Angeles",
    "GS": "America/Los_Angeles",
    "POR": "America/Los_Angeles",
}
# Connecticut changed its ESPN abbreviation in 2024; one name keeps the team together.
SAME_TEAM = {"CONN": "CON"}


def local_tipoff(games):
    """Tip-off in the home team's time zone, as a naive local timestamp."""
    utc = pd.to_datetime(games["date"], utc=True)
    return pd.Series(
        [t.tz_convert(TEAM_TZ[team]).tz_localize(None) for t, team in zip(utc, games["home_abbreviation"])],
        index=games.index,
    )


def build_games(schedules):
    """One row per regular-season home-market game, with the fields the notebook uses."""
    s = schedules[(schedules["season_type"] == build.REGULAR_SEASON)].copy()
    s = s[s["home_abbreviation"].isin(TEAM_TZ)]
    headline = s["notes_headline"].fillna("")
    cup_final = headline.str.contains("commissioner's cup championship", case=False) | s["game_id"].isin(
        build.CUP_CHAMPIONSHIP_OVERRIDES
    )
    s = s[~cup_final]
    # A "neutral site" game in the home team's own city (LA's 2026 game at USC's Galen
    # Center) still measures the home market, so only out-of-town neutral games go.
    home_city = s[~s["neutral_site"]].groupby("home_abbreviation")["venue_address_city"].agg(
        lambda c: c.mode().iat[0]
    )
    out_of_town = s["neutral_site"] & (s["venue_address_city"] != s["home_abbreviation"].map(home_city))
    s = s[~out_of_town]

    tip = local_tipoff(s)
    attendance = pd.to_numeric(s["attendance"], errors="coerce")
    games = pd.DataFrame(
        {
            "game_id": s["game_id"].astype("int64"),
            "season": s["season"].astype(int),
            "local_date": tip.dt.date,
            "local_tip_hour": tip.dt.hour,
            "weekday": tip.dt.day_name(),
            "month": tip.dt.month,
            "home": s["home_abbreviation"].replace(SAME_TEAM),
            "away": s["away_abbreviation"].replace(SAME_TEAM),
            "venue": s["venue_full_name"],
            "venue_city": s["venue_address_city"],
            "attendance": attendance.where(attendance > 0),
            "national_tv": s["broadcast_market"].eq("national"),
            "broadcast": s["broadcast_name"],
        }
    )
    return games.sort_values(["season", "local_date", "home"]).reset_index(drop=True)


def build_visitor_players(box, games):
    """Every visiting player listed in each box score (2023-2026), and whether she played."""
    b = box[box["game_id"].isin(games["game_id"])].copy()
    b["team"] = b["team_abbreviation"].replace(SAME_TEAM)
    away = games.set_index("game_id")["away"]
    b = b[b["team"].values == away.reindex(b["game_id"]).values]
    minutes = pd.to_numeric(b["minutes"], errors="coerce").fillna(0)
    return (
        pd.DataFrame(
            {
                "game_id": b["game_id"].astype("int64"),
                "season": b["season"].astype(int),
                "team": b["team"],
                "athlete_id": b["athlete_id"].astype("int64"),
                "player": b["athlete_display_name"],
                "played": (~b["did_not_play"].fillna(False).astype(bool)) & (minutes > 0),
                "reason": b["reason"],
            }
        )
        .sort_values(["season", "game_id", "player"])
        .reset_index(drop=True)
    )


def main():
    schedules = build.load_dataset("wnba_schedule", SEASONS)
    games = build_games(schedules)
    games.to_csv(GAMES_OUT, index=False)
    print(f"Wrote {len(games)} games to {GAMES_OUT.relative_to(REPO_ROOT)}")
    print(f"  with attendance: {games['attendance'].notna().sum()}; LA home games: {(games['home'] == 'LA').sum()}")

    box = build.load_dataset("player_box", PLAYER_SEASONS)
    players = build_visitor_players(box, games[games["season"].isin(PLAYER_SEASONS)])
    players.to_csv(PLAYERS_OUT, index=False)
    print(f"Wrote {len(players)} visiting player-games to {PLAYERS_OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
