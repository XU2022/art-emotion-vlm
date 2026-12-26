"""絵から感じた感情（12 項目の 0/1）を、感情価と複雑さ 5 指標に変換する。

感情語の尺度、選択確率、感情空間は、参加者全員のデータから求める。
"""
import numpy as np
import pandas as pd

from common.dataset import EMOTIONS

FEATURE_JA = {"valence": "感情価", "surprisal": "意外性", "variety": "多様性", "conflict": "葛藤",
              "subjective_complexity": "主観的複雑さ", "span": "感情空間の広がり"}


def classical_mds(d, k=5):
    """距離の表から、k 次元の座標を求める（加法定数つき。R の cmdscale(add = TRUE) と同じ）。"""
    n = len(d)
    centre = np.eye(n) - 1 / n
    gram = lambda m: -centre @ m @ centre / 2
    # 距離が空間に収まるように足す定数を求める
    block = np.block([[np.zeros((n, n)), 2 * gram(d ** 2)], [-np.eye(n), -4 * gram(d)]])
    shifted = d + np.linalg.eigvals(block).real.max() * (1 - np.eye(n))
    # 固有値の大きい順に k 個の軸を選び、座標にする
    w, v = np.linalg.eigh(gram(shifted ** 2))
    top = np.argsort(w)[::-1][:k]
    return v[:, top] * np.sqrt(np.maximum(w[top], 0))


def emotion_distances(ratings):
    """感情どうしの距離。一緒に選ばれにくい感情ほど遠い。"""
    # 絵ごとの共起率を平均し、距離に変えて、5 次元の感情空間に置く
    co = np.mean([g.T @ g / len(g) for g in (g[EMOTIONS].to_numpy(float) for _, g in ratings.groupby("art_id"))], axis=0)
    d = 1 - co
    np.fill_diagonal(d, 0)
    xy = classical_mds(d)
    return np.linalg.norm(xy[:, None] - xy[None], axis=-1)


def emotion_features(ratings, scales):
    """1 行 = 1 評価。感情を 1 つも選ばなかった評価は、意外性が 0、感情価・葛藤・主観的複雑さ・広がりが欠損になる。"""
    x = ratings[EMOTIONS].to_numpy(float)                 # 評価 × 感情（選んだ = 1）
    n = x.sum(axis=1)                                     # 選んだ感情の数
    some = n > 0
    scale = scales.groupby("emotion")[["valence", "complexity"]].mean().loc[EMOTIONS]     # 感情語の尺度（全員の平均）
    valence, complexity = scale.valence.to_numpy(), scale.complexity.to_numpy()
    # 感情ごとの意外性：−log2(選択確率)。めったに選ばれないほど大きい（1e-6 は、確率 0 の計算エラーを防ぐ下限）
    bits = -np.log2(np.maximum(x.sum(axis=0) / x.sum(), 1e-6))

    out = pd.DataFrame(index=ratings.index)
    out["valence"] = np.where(some, x @ valence, np.nan)
    out["surprisal"] = x @ bits / np.maximum(n, 1)
    # 多様性：同じ絵を見た他の人が選んだ感情の数の平均 / 感情の種類
    by_art = pd.Series(n, ratings.index).groupby(ratings.art_id)
    out["variety"] = (by_art.transform("sum") - n) / (by_art.transform("size") - 1) / len(EMOTIONS)
    # 葛藤：選んだ感情の感情価の最大 − 最小
    chosen = pd.DataFrame(np.where(x == 1, valence, np.nan), index=ratings.index)
    out["conflict"] = chosen.max(axis=1) - chosen.min(axis=1)
    out["subjective_complexity"] = np.where(some, x @ complexity, np.nan)
    # 広がり：選んだ感情の全ての組の、平均距離（感情が 1 つなら 0）
    total = ((x @ emotion_distances(ratings)) * x).sum(axis=1)
    out["span"] = np.where(some, total / np.maximum(n * (n - 1), 1), np.nan)
    return out
