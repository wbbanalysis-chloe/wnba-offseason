import pandas as pd
import pytest

from pipeline import build
from tests.helpers import box, box_row


def merges(*pairs):
    return pd.DataFrame(pairs, columns=["old_athlete_id", "new_athlete_id"])


def test_old_id_is_rewritten_to_current_id():
    b = box(
        box_row(1, 99, "Sparks", "2022-06-01"),
        box_row(2, 10, "Sparks", "2024-06-01"),
        box_row(3, 11, "Sparks", "2024-06-01"),
    )

    out = build.apply_id_merges(b, merges((99, 10)))

    assert list(out["athlete_id"]) == [10, 10, 11]
    assert list(b["athlete_id"]) == [99, 10, 11]  # input frame left untouched


def test_merged_player_aggregates_as_one_player_across_seasons():
    b = box(
        box_row(1, 99, "Sparks", "2022-06-01"),
        box_row(2, 10, "Sparks", "2024-06-01"),
    )

    out = build.aggregate_player_seasons(build.apply_id_merges(b, merges((99, 10))))

    assert sorted(zip(out["season"], out["athlete_id"])) == [(2022, 10), (2024, 10)]


def test_chained_merge_is_rejected():
    with pytest.raises(ValueError, match="themselves merged"):
        build.apply_id_merges(box(box_row(1, 1, "Sparks")), merges((1, 2), (2, 3)))


def test_merge_file_ids_are_unique_and_final():
    m = pd.read_csv(build.ID_MERGES_PATH)
    assert m["old_athlete_id"].is_unique
    assert not set(m["new_athlete_id"]) & set(m["old_athlete_id"])
