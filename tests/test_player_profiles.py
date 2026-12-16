"""Tests for player_profiles/build_profiles.py: name matching, unknown-vs-zero,
rates, and that the real build lines up with its sources."""

import math

import pandas as pd
import pytest

from player_profiles import build_profiles as bp


def test_name_key_strips_accents_and_punctuation():
    assert bp.name_key("Azurá Stevens") == bp.name_key("Azura Stevens")
    assert bp.name_key("N’dea Jones") == "ndea jones"
    assert bp.name_key("Desi-Rae Young") == "desi rae young"
    # Not fuzzy: a different first name must not match.
    assert bp.name_key("Danni McCray") != bp.name_key("Danielle McCray")


def _frame(names, league="athletes_unlimited", ids=None):
    f = pd.DataFrame({"player_name": names, "league": league,
                      "source_key": [bp.slugify(n) for n in names]})
    if ids is not None:
        f["athlete_id"] = pd.array(ids, dtype="Int64")
    return f


def test_link_precedence_override_then_id_then_name():
    index = {"jane doe": 1, "kiki herbert harrigan": 2}
    overrides = pd.DataFrame({
        "league": ["athletes_unlimited", "athletes_unlimited"],
        "source_name": ["Kiki Harrigan", "Pending Person"],
        "athlete_id": pd.array([2, 3], dtype="Int64"),
        "evidence": ["", ""],
        "approved_on": ["2026-12-16", None],
    })
    f = _frame(["Kiki Harrigan", "Jane Doe", "Pending Person", "Nobody Here"])
    out = bp.link_players(f, index, overrides, "au")
    assert list(out["profile_id"]) == ["2", "1", "au:pending-person", "au:nobody-here"]
    assert list(out["match_method"]) == ["override_approved", "name_match",
                                          "pending_review", "no_wnba_match"]


def test_espn_id_in_source_beats_name():
    f = _frame(["Jane Doe"], league="overseas", ids=[99])
    out = bp.link_players(f, {"jane doe": 1}, bp.load_overrides(path=bp.HERE / "missing.csv"), "ovs")
    assert out["profile_id"].iloc[0] == "99"


def test_rates_leave_unknown_minutes_empty_not_zero():
    df = pd.DataFrame({
        "league": ["wnba", "overseas", "unrivaled"],
        "games": [10, float("nan"), 10],
        "minutes": [200, float("nan"), 200],
        "points": [100, float("nan"), 100],
        "rebounds": [50, float("nan"), 50],
        "assists": [20, float("nan"), 20],
        "fga": [80, float("nan"), 80],
        "fta": [20, float("nan"), 20],
        "ts_pct": [float("nan")] * 3,
    })
    out = bp.add_rates(df)
    assert out.loc[0, "pts_per40"] == pytest.approx(20.0)
    assert out.loc[0, "ppg"] == pytest.approx(10.0)
    assert out.loc[0, "ts_pct"] == pytest.approx(100 / (2 * (80 + 0.44 * 20)))
    assert math.isnan(out.loc[1, "pts_per40"]) and math.isnan(out.loc[1, "mpg"])
    # Unrivaled free throws can be worth 1-3 points: never compute TS%.
    assert math.isnan(out.loc[2, "ts_pct"])


def test_overseas_merges_li_yueru_ids_and_keeps_unknowns_empty():
    o = bp.load_overseas(merges={4422426: 4336633})
    li = o[o["player_name"].str.contains("Li Yueru|Yueru", regex=True)]
    assert set(li["athlete_id"].dropna()) == {4336633}
    raw = pd.read_csv(bp.OVERSEAS_CSV)
    unknown = ~raw["stats_status"].isin(["collected", "collected_eurobasket"])
    assert o.loc[unknown.values, "minutes"].isna().all()
    assert o.loc[unknown.values, "games"].isna().all()


@pytest.fixture(scope="module")
def built():
    if not bp.WNBA_PARQUET.exists():
        pytest.skip("run python pipeline/build.py first")
    return bp.build(write=False, with_college=False)


def test_build_keeps_every_source_row(built):
    seasons, players, crosswalk = built
    counts = seasons["league"].value_counts()
    assert counts["wnba"] == len(pd.read_parquet(bp.WNBA_PARQUET))
    assert counts["unrivaled"] == len(pd.read_csv(bp.UNRIVALED_CSV))
    assert counts["athletes_unlimited"] == len(pd.read_csv(bp.AU_CSV))
    assert counts["overseas"] == len(pd.read_csv(bp.OVERSEAS_CSV))
    assert players["profile_id"].is_unique
    assert set(seasons["profile_id"]) == set(players["profile_id"])


def test_build_wnba_totals_unchanged(built):
    seasons, _, _ = built
    w = pd.read_parquet(bp.WNBA_PARQUET)
    s = seasons[seasons["league"] == "wnba"]
    assert s["points"].sum() == pytest.approx(w["points"].sum())
    assert s["minutes"].sum() == pytest.approx(w["minutes"].sum())


def test_known_players_link_across_leagues(built):
    seasons, players, _ = built
    stewart = players.loc[players["player_name"] == "Breanna Stewart", "profile_id"].item()
    leagues = set(seasons.loc[seasons["profile_id"] == stewart, "league"])
    assert {"wnba", "unrivaled", "overseas"} <= leagues
    # Accent-only difference still links to her WNBA ID.
    stevens = players.loc[players["player_name"] == "Azura Stevens", "profile_id"].item()
    assert "unrivaled" in set(seasons.loc[seasons["profile_id"] == stevens, "league"])
