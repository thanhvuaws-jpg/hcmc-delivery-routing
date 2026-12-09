"""fit_tiet_kiem (mo_hinh/thu_dich_mat_mat.py) phải cho mô hình GIỐNG HỆT m.fit(X, y): tách kiểm định trước bằng đúng
chỉ số HistGradientBoosting tự tách, chỉ để bớt bộ nhớ (08/12, lần train giữa kỳ hết bộ nhớ)."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mo_hinh'))


def bang_gia(n=30_000, seed=0):
    g = np.random.default_rng(seed)
    X = pd.DataFrame({'a': g.normal(size=n), 'b': g.uniform(size=n), 'loai': g.integers(0, 5, n).astype(np.float32),
                      'c': g.normal(size=n)}).astype(np.float32)
    X.loc[g.uniform(size=n) < 0.1, 'b'] = np.nan                  # có ô trống như dữ liệu thật
    y = (X['a'] * 0.3 + np.nan_to_num(X['b']) - 0.2 * X['loai'] + g.normal(scale=0.1, size=n)).to_numpy()
    return X, y


@pytest.mark.parametrize('loss', ['absolute_error', 'squared_error'])
def test_giong_het_fit_thuong(loss):
    from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
    X, y = bang_gia()
    cot_loai = list(X.columns).index('loai')
    m1 = tao_gbm(loss, cot_loai).fit(X, y)
    m2 = tao_gbm(loss, cot_loai)
    fit_tiet_kiem(m2, [X.copy()], y)
    Xm, _ = bang_gia(5_000, seed=1)
    assert m1.n_iter_ == m2.n_iter_
    assert np.array_equal(m1.predict(Xm), m2.predict(Xm))
    assert list(m2.feature_names_in_) == list(X.columns)


def test_it_dong_thi_fit_thuong():
    from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
    X, y = bang_gia(5_000)
    m = fit_tiet_kiem(tao_gbm('absolute_error', 2), [X], y)
    assert m.n_iter_ > 0
