"""Tests for la_launch/build_attendance.py: which games count, and local day of week."""

import pandas as pd

from la_launch.build_attendance import build_games, build_visitor_players


def schedule_row(game_id, home, away, date_utc, city, neutral=False, headline="", attendance=10000):
    return {
        "game_id": game_id,
        "season": int(date_utc[:4]),
        "season_type": 2,
        "date": date_utc,
        "home_abbreviation": home,
        "away_abbreviation": away,
        "venue_full_name": f"{city} Arena",
        "venue_address_city": city,
        "neutral_site": neutral,
        "notes_headline": headline,
        "attendance": attendance,
        "broadcast_market": "national",
        "broadcast_name": "ESPN",
    }


def test_drops_all_star_cup_final_and_out_of_town_neutral_games():
    s = pd.DataFrame(
        [
            schedule_row(1, "LA", "SEA", "2025-06-01T02:00Z", "Los Angeles"),
            schedule_row(2, "ATL", "SEA", "2025-06-02T23:00Z", "Atlanta"),
            schedule_row(3, "ATL", "LV", "2025-06-10T23:00Z", "Vancouver", neutral=True),
            schedule_row(4, "CLA", "COOP", "2025-07-19T23:00Z", "Indianapolis"),
            schedule_row(5, "MIN", "IND", "2025-07-01T23:00Z", "Minneapolis",
                         headline="WNBA Commissioner's Cup Championship"),
            schedule_row(6, "LA", "PHX", "2025-08-12T02:00Z", "Los Angeles", neutral=True),
        ]
    )
    games = build_games(s)
    # The Vancouver game, the All-Star game and the Cup final go; LA's in-city neutral game stays.
    assert sorted(games["game_id"]) == [1, 2, 6]


def test_day_of_week_uses_home_team_local_time():
    # 7 p.m. Pacific on Saturday May 31 is 02:00 UTC on Sunday June 1.
    s = pd.DataFrame([schedule_row(1, "LA", "SEA", "2025-06-01T02:00Z", "Los Angeles")])
    row = build_games(s).iloc[0]
    assert row["weekday"] == "Saturday"
    assert row["local_tip_hour"] == 19


def test_zero_attendance_is_missing_not_zero():
    s = pd.DataFrame([schedule_row(1, "LA", "SEA", "2025-06-01T02:00Z", "Los Angeles", attendance=0)])
    assert build_games(s)["attendance"].isna().all()


def test_visitor_players_keeps_only_the_away_team_and_flags_dnps():
    games = pd.DataFrame({"game_id": [1], "away": ["IND"]})
    box = pd.DataFrame(
        {
            "game_id": [1, 1, 1],
            "season": [2025, 2025, 2025],
            "team_abbreviation": ["IND", "IND", "LA"],
            "athlete_id": [10, 11, 12],
            "athlete_display_name": ["Star", "Hurt", "Home"],
            "minutes": [30.0, None, 25.0],
            "did_not_play": [False, True, False],
            "reason": [None, "RIGHT GROIN", None],
        }
    )
    players = build_visitor_players(box, games)
    assert list(players["player"]) == ["Hurt", "Star"]
    assert list(players["played"]) == [False, True]
