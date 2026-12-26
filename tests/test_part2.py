"""手計算できる小さな例で、特徴量・QC の計算を確かめる。"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from part2_emotion_model.step2_indicators.indicators import EMOTIONS, classical_mds, emotion_features
from part2_emotion_model.step1_preprocessing.quality_control import consistency_alpha


# ---------- テスト用の小さなデータ ----------
def make_ratings(subject, *felt):
    rows = [{"subject_id": subject, "art_id": f"A{i}", **{e: int(e in f) for e in EMOTIONS},
             "preference": 3} for i, f in enumerate(felt)]
    return pd.DataFrame(rows)


def make_scales(subject, valence, complexity):
    return pd.DataFrame({"subject_id": subject, "emotion": EMOTIONS,
                         "valence": [valence.get(e, 0.0) for e in EMOTIONS],
                         "complexity": [complexity.get(e, 0.0) for e in EMOTIONS]})


# ---------- テスト ----------

# 指標が、手計算の答えと一致するか
def test_emotion_features_by_hand():
    r = pd.concat([make_ratings("S1", ["love", "fear"], ["love"], []), make_ratings("S2", ["love"], ["love", "fear"], ["love"])],
                  ignore_index=True)
    s = pd.concat([make_scales("S1", {"love": 3.0, "fear": -1.0}, {"love": 1.0, "fear": 0.5}),
                   make_scales("S2", {"love": 1.0, "fear": -2.0}, {"love": 1.0, "fear": 0.5})])
    f = emotion_features(r, s)                                     # 尺度の平均: 愛 2.0、怖さ −1.5
    assert f.valence[0] == pytest.approx(0.5)
    assert f.conflict[0] == pytest.approx(3.5)
    assert f.subjective_complexity[0] == pytest.approx(1.5)
    assert f.surprisal[0] == pytest.approx((-np.log2(5 / 7) - np.log2(2 / 7)) / 2)     # 7 回のうち愛 5 回、怖さ 2 回
    assert f.variety[0] == pytest.approx(1 / 12)                   # 他の人（S2）は 1 個 / 12 感情
    assert f.conflict[1] == 0 and f.span[1] == 0                   # 感情が 1 つなら葛藤も広がりもなし
    assert np.isnan(f.valence[2]) and f.surprisal[2] == 0          # 感情が 0 個


# 座標から作った距離を、MDS で元どおりに復元できるか
def test_classical_mds_recovers_distances():
    pts = np.array([[0, 0], [3, 0], [0, 4], [3, 4.0]])
    d = np.linalg.norm(pts[:, None] - pts[None], axis=-1)
    x = classical_mds(d, k=2)
    assert np.linalg.norm(x[:, None] - x[None], axis=-1) == pytest.approx(d, abs=1e-6)


# 2 つのブロックの答えが完全に対応していれば、alpha は 1 になるか
def test_alpha_is_one_when_answers_are_perfectly_consistent():
    c = np.arange(1, 11)
    counts = pd.DataFrame({"chosen_as_complex": c, "chosen_as_simple": 11 - c})
    assert consistency_alpha(counts) == pytest.approx(1.0)
