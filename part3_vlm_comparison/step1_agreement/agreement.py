"""AI の感情ラベルは人とどれくらい似ているか。

一致度 = 感情ごとに「100 枚の絵の間の相関」を求め、12 感情で平均したもの。
"""
import numpy as np
import pandas as pd

from common.dataset import EMOTIONS

# 乱数の種。固定しておくと、何度実行しても同じ結果になる
SEED = 20261117


def word_correlations(x, y):
    """感情ごとの相関（長さ 12）。全ての絵で同じ値の感情は NaN。"""
    # ピアソンの相関係数を、12 感情まとめて計算する
    a, b = x - x.mean(axis=0), y - y.mean(axis=0)
    den = np.sqrt((a ** 2).sum(axis=0) * (b ** 2).sum(axis=0))
    # ばらつきが 0 の感情は割り算ができないので、NaN のままにする
    return np.divide((a * b).sum(axis=0), den, out=np.full(den.shape, np.nan), where=den > 1e-12)


def agreement(ai, human, n_boot=2000):
    """平均一致度と、絵を再抽出した 95% 信頼区間。"""
    x, y = np.asarray(ai), np.asarray(human)
    rng = np.random.default_rng(SEED)
    boot = []
    # 100 枚の絵を重複ありで選び直し、一致度のばらつきを調べる（ブートストラップ）
    for _ in range(n_boot):
        i = rng.choice(len(x), len(x))
        boot.append(np.nanmean(word_correlations(x[i], y[i])))
    return {"r": np.nanmean(word_correlations(x, y)), "low": np.percentile(boot, 2.5), "high": np.percentile(boot, 97.5)}


def crowd_size_curve(ratings, sizes=(1, 2, 5, 10, 20, 50), n_reference=90, n_repeat=200):
    """n 人の回答を平均すると、別の 90 人の平均とどれくらい一致するか。

    参加者は 100 枚のうち 50 枚だけを見ている（2 群）ので、群ごとに n 人を選ぶ。
    戻り値: 曲線の表と、基準に使った「90 人の平均」（n_repeat 通り）。
    """
    rng = np.random.default_rng(SEED + 1)
    # 1. 参加者を、見た 50 枚の組ごとに 2 群に分ける
    arts = sorted(ratings.art_id.unique())
    groups = {}
    for _, d in ratings.sort_values("art_id").groupby("subject_id"):
        groups.setdefault(tuple(d.art_id), []).append(d[EMOTIONS].to_numpy(float))
    if len(groups) != 2:
        raise ValueError("絵の組は 2 種類のはず")
    # (絵の行番号, 参加者 × 絵 × 感情 の回答) の形にまとめる
    groups = [(np.searchsorted(arts, k), np.stack(v)) for k, v in groups.items()]
    r, references = {n: [] for n in sizes}, []
    # 2. 「基準の 90 人」と「それとは別の n 人」を選んで比べる。これを n_repeat 回くり返す
    for _ in range(n_repeat):
        reference, sample = np.zeros((len(arts), 12)), {n: np.zeros((len(arts), 12)) for n in sizes}
        for rows, answers in groups:
            # 参加者の順番を混ぜ、先頭の 90 人を基準、その次の n 人を比べる側にする
            order = rng.permutation(len(answers))
            reference[rows] = answers[order[:n_reference]].mean(axis=0)
            for n in sizes:
                sample[n][rows] = answers[order[n_reference:n_reference + n]].mean(axis=0)
        references.append(reference)
        # n 人の平均が、基準の平均とどれくらい一致したか
        for n in sizes:
            r[n].append(np.nanmean(word_correlations(sample[n], reference)))
    # 3. 人数ごとに、一致度の平均と 95% の範囲をまとめる
    curve = pd.DataFrame({"n": list(sizes), "r": [np.mean(r[n]) for n in sizes],
                         "low": [np.percentile(r[n], 2.5) for n in sizes], "high": [np.percentile(r[n], 97.5) for n in sizes]})
    return curve, references


def equivalent_people(ai, curve, references):
    """AI の一致度は何人分の平均に相当するか（同じ「90 人の平均」を基準に、人数の対数で線形補間）。"""
    # 1. AI と「90 人の平均」の一致度
    r = np.mean([np.nanmean(word_correlations(np.asarray(ai), ref)) for ref in references])
    # 2. 同じ一致度になる人数を、曲線から読み取る
    return float(np.exp(np.interp(r, curve.r, np.log(curve.n))))
