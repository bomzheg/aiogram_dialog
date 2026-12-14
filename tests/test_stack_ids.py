from unittest.mock import patch

from aiogram_dialog.api.entities.stack import new_id


def test_ids_unique_within_same_second():
    with patch("time.time", return_value=1_700_000_000.5):
        ids = [new_id() for _ in range(10_000)]
    assert len(set(ids)) == len(ids)


def test_id_length():
    with patch("time.time", return_value=1_799_999_999.5):
        ids = [new_id() for _ in range(10_000)]
    assert max(len(id_) for id_ in ids) <= 7
