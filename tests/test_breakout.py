"""Checks on the breakout definition, using tiny hand-built player-seasons."""

import numpy as np
import pandas as pd

from analysis import breakout as b


def season_row(season, athlete_id, gs, games=40, team_games=40, minutes=800.0, **kw):
    row = {"season": season, "athlete_id": athlete_id, "player_name": f"P{athlete_id}",
           "gs": gs, "gs40": 40 * gs / minutes, "games_played": games,
           "team_games_share": games / team_games, "minutes": minutes,
           "team_minutes_share": 0.05, "age_at_season_start": 24.0, "ts_pct": 0.55}
    row.update(kw)
    return row


def test_game_score_per_team_game_uses_team_games_not_games_played():
    # 20 games played out of 40 team games: per-team-game counts the 20 missed games.
    df = b.add_history(pd.DataFrame([season_row(2025, 1, gs=200, games=20, team_games=40)]))
    assert df.gs_per_team_game.iloc[0] == 5.0


def test_next_season_outcome_only_links_consecutive_seasons():
    df = b.add_history(pd.DataFrame([season_row(2023, 1, gs=100), season_row(2025, 1, gs=500)]))
    assert df.set_index("season").jump.isna().all()   # 2023 -> 2025 skips a year


def test_former_star_is_not_a_breakout():
    # Player 1 was #1 in 2023, dropped (injury), then jumped back: a comeback, not a breakout.
    # Player 2 jumps from the bottom into the top: a breakout.
    rows = [season_row(2023, 1, gs=800), season_row(2023, 2, gs=10),
            season_row(2024, 1, gs=10), season_row(2024, 2, gs=20),
            season_row(2025, 1, gs=800), season_row(2025, 2, gs=900)]
    # 25 steady middle-of-the-pack players so players 1 and 2 start outside the top 20.
    rows += [season_row(s, 100 + i, gs=300) for s in (2023, 2024, 2025) for i in range(25)]
    df, _ = b.label_breakouts(b.add_history(pd.DataFrame(rows)))
    flagged = df[df.breakout].set_index("athlete_id").season
    assert flagged.to_dict() == {2: 2024}   # flagged on the season BEFORE the breakout


def test_checklist_excludes_big_roles_and_older_players():
    df = pd.DataFrame({"gs40": [15.0, 15.0, 15.0],
                       "team_minutes_share": [0.05, 0.15, 0.05],
                       "age_at_season_start": [24.0, 24.0, 31.0]})
    score = b.checklist_score(df)
    assert score.iloc[0] == 15.0 and np.isneginf(score.iloc[1:]).all()


def _hits(metric):
    df, _ = b.label_breakouts(b.add_history(b.load(metric)))
    return set(zip(df[df.breakout].name, df[df.breakout].season + 1))


def test_real_data_examples_wnba_game_score():
    """Spot checks against the real parquet (main metric): Chloe's examples."""
    hits = _hits("wnba")
    assert {("Veronica Burton", 2025), ("Gabby Williams", 2025)} <= hits
    assert ("Caitlin Clark", 2026) not in hits        # comeback from injury
    assert ("Gabby Williams", 2026) not in hits       # her 2026 Game Score per team game fell
    # Shepard ranked 18th in 2023, but in 2025 she played 40 of 44 games in a small role,
    # so she is not a "former star" and her 2026 MIP season counts.
    assert ("Jessica Shepard", 2026) in hits
    assert ("Breanna Stewart", 2026) not in hits


def test_real_data_examples_hollinger():
    hits = _hits("hollinger")
    assert {("Veronica Burton", 2025), ("Gabby Williams", 2025), ("Jessica Shepard", 2026)} <= hits
    assert ("Caitlin Clark", 2026) not in hits
    assert ("Breanna Stewart", 2026) not in hits


def test_healthy_top20_player_in_small_role_can_break_out():
    df = pd.DataFrame({"best_rank_so_far": [18, 18, 8], "team_games_share": [0.9, 0.3, 0.9]})
    assert b.former_star(df).tolist() == [False, True, True]


def test_exclusions_only_touch_the_named_season():
    now = pd.DataFrame({"athlete_id": [4280892, 1]})
    assert b.drop_exclusions(now, 2027).athlete_id.tolist() == [1]
    assert b.drop_exclusions(now, 2026).athlete_id.tolist() == [4280892, 1]
