"""Tests for the validation block used to choose model and depth without the test rows (review item 1.10)."""
import numpy as np
import pandas as pd

from grid_history_extended import val_block_mask


def _train_rows():
    # user 1: 20 rows, user 2: 10 rows, deliberately out of step order
    u1 = pd.DataFrame({'user_id': 1, 'step_index': np.arange(20)[::-1]})
    u2 = pd.DataFrame({'user_id': 2, 'step_index': np.arange(10)})
    return pd.concat([u1, u2]).set_index(pd.Index(np.arange(100, 130)))


def test_val_block_is_last_tenth_of_each_user_by_step():
    trf = _train_rows()
    m = val_block_mask(trf)
    assert m.sum() == 3                       # 2 of 20 and 1 of 10
    sel = trf[m]
    assert sorted(sel.loc[sel.user_id == 1, 'step_index']) == [18, 19]
    assert list(sel.loc[sel.user_id == 2, 'step_index']) == [9]


def test_user_with_fewer_than_ten_rows_has_no_validation_rows():
    trf = pd.DataFrame({'user_id': [5] * 9, 'step_index': np.arange(9)})
    assert not val_block_mask(trf).any()
