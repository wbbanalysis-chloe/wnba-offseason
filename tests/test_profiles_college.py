"""Tests for player_profiles/college.py: totals, unknown minutes, and ID linking."""

import math

import pandas as pd

from player_profiles import college


def _box(rows):
    base = {"season": 2024, "team_id": 1, "team_location": "Iowa", "did_not_play": False,
            "minutes": 30.0, **{v: 1.0 for v in college.STATS.values()}}
    return pd.DataFrame([{**base, **r} for r in rows])


def test_aggregate_drops_dnp_and_keeps_unknown_minutes_empty():
    box = _box([
        {"game_id": 1, "athlete_id": 7, "athlete_display_name": "A"},
        {"game_id": 2, "athlete_id": 7, "athlete_display_name": "A"},
        {"game_id": 3, "athlete_id": 7, "athlete_display_name": "A", "did_not_play": True},
        {"game_id": 1, "athlete_id": 8, "athlete_display_name": "B"},
        {"game_id": 2, "athlete_id": 8, "athlete_display_name": "B", "minutes": None},
    ])
    out = college.aggregate(box).set_index("athlete_id")
    assert out.loc[7, "games"] == 2 and out.loc[7, "minutes"] == 60 and out.loc[7, "points"] == 2
    assert out.loc[8, "games"] == 2 and math.isnan(out.loc[8, "minutes"])


def _career(rows):
    return pd.DataFrame(rows, columns=["athlete_id", "player_name", "season"])


def test_link_same_id_name_change_and_reused_legacy_id():
    c = _career([
        (4433403, "Caitlin Clark", 2024),       # same modern ID
        (3054590, "Nia Coffey", 2017),          # modern ID, name changed since
        (1053, "Eva Moldre", 2007),             # legacy pro ID reused in college
    ])
    w = pd.DataFrame({"athlete_id": [4433403, 3054590, 1053],
                      "player_name": ["Caitlin Clark", "Nia Brodie", "Glory Johnson"],
                      "first_wnba": [2024, 2017, 2016]})
    links, review = college.link_ids(c, w)
    assert links[4433403] == 4433403 and links[3054590] == 3054590
    assert 1053 not in links
    assert review["status"].tolist() == ["dropped_reused_id"]


def test_name_link_needs_one_candidate_in_the_window():
    c = _career([
        (17464, "Breanna Stewart", 2016),       # old separate college ID
        (100, "Jasmine Thomas", 2011),          # two college players, same name
        (101, "Jasmine Thomas", 2013),
        (200, "Old Player", 2006),              # same name but too long before debut
    ])
    w = pd.DataFrame({"athlete_id": [2998928, 1008, 3000000],
                      "player_name": ["Breanna Stewart", "Jasmine Thomas", "Old Player"],
                      "first_wnba": [2016, 2015, 2020]})
    links, review = college.link_ids(c, w)
    assert links == {17464: 2998928}
    assert set(review["college_id"]) == {100, 101}
    assert (review["status"] == "ambiguous_name_not_linked").all()
