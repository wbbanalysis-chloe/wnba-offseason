from pipeline.first_ten_games import first_n_games
from tests.helpers import box, box_row, dnp_row


def test_keeps_only_first_n_games_in_date_order():
    b = box(
        box_row(3, 10, "Lynx", "2025-06-05", minutes=10.0, points=30.0),
        box_row(1, 10, "Lynx", "2025-06-01", minutes=20.0, points=10.0),
        box_row(2, 10, "Lynx", "2025-06-03", minutes=20.0, points=6.0),
    )
    out = first_n_games(b, n=2).iloc[0]
    assert out["games"] == 2
    assert out["minutes"] == 40.0
    assert out["game_score_per40"] == 16.0  # (10 + 6) points over 40 minutes


def test_dnp_does_not_count_as_a_game():
    b = box(
        dnp_row(1, 10, "Lynx", "2025-06-01"),
        box_row(2, 10, "Lynx", "2025-06-03", minutes=20.0, points=8.0),
        box_row(3, 10, "Lynx", "2025-06-05", minutes=20.0, points=4.0),
    )
    out = first_n_games(b, n=1).iloc[0]
    assert out["games"] == 1
    assert out["game_score_per40"] == 16.0


def test_counts_each_season_separately():
    b = box(
        box_row(1, 10, "Lynx", "2024-06-01"),
        box_row(2, 10, "Lynx", "2025-06-01"),
        box_row(3, 10, "Lynx", "2025-06-03"),
    )
    out = first_n_games(b, n=10)
    assert dict(zip(out["season"], out["games"])) == {2024: 1, 2025: 2}
