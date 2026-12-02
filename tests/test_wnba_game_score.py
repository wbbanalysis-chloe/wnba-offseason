"""Tests for pipeline/wnba_game_score.py (docs/decisions.md 2026-12-02)."""

import numpy as np
import pandas as pd
import pytest

from pipeline import wnba_game_score as wgs


def test_shot_weights_follow_possession_math():
    # A league worth exactly 1 point per possession, offense rebounding 25% of misses.
    w = wgs.shot_weights(ppp=1.0, orb_pct=0.25)
    assert w["fg2m"] == pytest.approx(1.0)
    assert w["fg3m"] == pytest.approx(2.0)
    assert w["ftm"] == pytest.approx(0.56)
    assert w["fg_miss"] == pytest.approx(-0.75)
    assert w["ft_miss"] == pytest.approx(-0.44)


def test_made_shots_lose_value_when_possessions_are_worth_more():
    low, high = wgs.shot_weights(0.97, 0.25), wgs.shot_weights(1.06, 0.25)
    assert high["fg2m"] < low["fg2m"]
    assert high["fg_miss"] < low["fg_miss"]


def test_league_constants_from_team_box():
    team_box = pd.DataFrame({
        "season": [2025, 2025],
        "field_goals_attempted": [70, 70], "offensive_rebounds": [10, 10], "defensive_rebounds": [30, 30],
        "turnovers": [15, 15], "free_throws_attempted": [25, 25], "team_score": [80, 90],
    })
    c = wgs.league_constants(team_box).loc[2025]
    possessions = 2 * (70 - 10 + 15 + 0.44 * 25)
    assert c["ppp"] == pytest.approx(170 / possessions)
    assert c["orb_pct"] == pytest.approx(0.25)


def test_formula_counts_split_twos_and_threes():
    box = pd.DataFrame({
        "field_goals_made": [5], "field_goals_attempted": [12], "three_point_field_goals_made": [2],
        "free_throws_made": [3], "free_throws_attempted": [4],
        "offensive_rebounds": [1], "defensive_rebounds": [4], "assists": [6], "steals": [2],
        "blocks": [0], "turnovers": [3], "fouls": [2],
    })
    d = wgs.add_formula_counts(box).iloc[0]
    assert (d["fg2m"], d["fg3m"], d["fg_miss"], d["ftm"], d["ft_miss"]) == (3, 2, 7, 3, 1)
    assert (d["ast"], d["tov"], d["pf"]) == (6, 3, 2)


def test_each_season_uses_its_own_shot_values():
    fixed = {s: 0.0 for s in wgs.FIXED_STATS}
    seasons = pd.DataFrame({"season": [2015, 2026], "minutes": [40.0, 40.0],
                            **{s: [0, 0] for s in wgs.STATS}})
    seasons["fg2m"] = 1  # one made 2 each
    constants = pd.DataFrame({"ppp": [0.9, 1.1], "orb_pct": [0.25, 0.25]}, index=[2015, 2026])
    out = wgs.score_player_seasons(seasons, constants, fixed)
    assert out["wnba_game_score"].tolist() == pytest.approx([1.1, 0.9])
    assert out["wnba_game_score_per40"].tolist() == pytest.approx([1.1, 0.9])


def test_zero_minutes_gives_null_per40():
    fixed = {s: 1.0 for s in wgs.FIXED_STATS}
    seasons = pd.DataFrame({"season": [2025], "minutes": [0.0], **{s: [0] for s in wgs.STATS}})
    constants = pd.DataFrame({"ppp": [1.0], "orb_pct": [0.25]}, index=[2025])
    out = wgs.score_player_seasons(seasons, constants, fixed)
    assert pd.isna(out["wnba_game_score_per40"].iloc[0])


def test_committed_v1_weights_are_complete():
    w = wgs.load_fixed_weights()
    assert set(wgs.FIXED_STATS) <= set(w)
    # Possession-sized stats should be near one point, as the 2026-12-02 decision describes.
    assert w["stl"] == pytest.approx(1.0, abs=0.1)
    assert w["tov"] == pytest.approx(-1.0, abs=0.1)


def test_regression_recovers_known_weights():
    """Simulate player-games where plus/minus truly = 1.0*ast - 1.0*tov + team strength + noise.
    The fit should find those weights and ignore team strength (fixed effects)."""
    rng = np.random.default_rng(0)
    n = 4000
    d = pd.DataFrame({
        "game_id": rng.integers(0, 400, n), "season": 2025, "team_id": rng.integers(0, 10, n),
        "minutes": rng.uniform(5, 35, n),
        **{s: rng.poisson(2, n) for s in wgs.STATS},
    })
    team_strength = d["team_id"] * 3.0  # big differences between teams
    d["plus_minus"] = 1.0 * d["ast"] - 1.0 * d["tov"] + team_strength + rng.normal(0, 2, n)
    fit = wgs.fit_weights(d)
    assert fit.params["ast"] == pytest.approx(1.0, abs=0.1)
    assert fit.params["tov"] == pytest.approx(-1.0, abs=0.1)
    assert fit.params["stl"] == pytest.approx(0.0, abs=0.1)
