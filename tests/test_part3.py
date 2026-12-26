"""一致度と予測のテスト。"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import dataset
from part3_vlm_comparison.step1_agreement.agreement import equivalent_people, word_correlations
from part3_vlm_comparison.step2_prediction.prediction import cross_validate, mean_r2


# 全ての表で、絵と感情の並び順がそろっているか
def test_tables_share_the_same_order():
    human, ai = dataset.human_labels(dataset.load_ratings()), dataset.ai_labels()
    for x in [*ai.values(), dataset.ai_liking(), dataset.image_features(), dataset.folds()]:
        assert list(x.index) == list(human.index)
    for x in ai.values():
        assert list(x.columns) == list(human.columns) and x.notna().all().all()
    assert all((dataset.folds()[c].value_counts() == 10).all() for c in dataset.folds())


# 相関が、手計算の答え（1 と -1）になるか
def test_word_correlations():
    x = np.array([[0., 1., 1.], [1., 0., 1.], [2., -1., 1.]])
    y = np.array([[1., 1., 0.], [2., 2., 1.], [3., 3., 5.]])
    assert word_correlations(x, y)[:2] == pytest.approx([1, -1])
    assert np.isnan(word_correlations(x, y)[2])                  # 全て同じ値なら計算できない


# 人数の読み取り（対数での補間）が正しいか
def test_equivalent_people_interpolates_on_log_scale():
    y = np.random.default_rng(0).normal(size=(30, 12))
    curve = pd.DataFrame({"n": [1, 100], "r": [0.0, 2.0]})
    assert equivalent_people(y, curve, [y]) == pytest.approx(10)  # r = 1 はちょうど中間


# テスト用の絵の答えを変えても、予測が変わらないか（= 情報漏れがない）
def test_prediction_does_not_use_test_answers():
    rng = np.random.default_rng(0)
    image, labels, y = rng.normal(size=(60, 40)), rng.normal(size=(60, 3)), rng.normal(size=60)
    folds = np.arange(60).reshape(-1, 1) % 5
    test = folds[:, 0] == 0
    changed = y.copy()
    changed[test] += 100
    a, b = (cross_validate({"x": (labels, image)}, t, folds, n_jobs=1)["x"][0] for t in (y, changed))
    assert np.array_equal(a[test], b[test])


# 関係のある特徴量では当たり、でたらめな特徴量では当たらないか
def test_signal_is_found_and_noise_is_not():
    rng = np.random.default_rng(0)
    signal, noise = rng.normal(size=(60, 3)), rng.normal(size=(60, 3))
    y = signal.sum(axis=1) + rng.normal(scale=0.1, size=60)
    folds = np.column_stack([rng.permutation(np.arange(60) % 5) for _ in range(2)])
    preds = cross_validate({"signal": (signal, None), "noise": (noise, None)}, y, folds, n_jobs=1)
    assert mean_r2(preds["signal"], y) > 0.95
    assert mean_r2(preds["noise"], y) < 0.2
