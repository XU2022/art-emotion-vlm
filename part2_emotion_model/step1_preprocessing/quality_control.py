"""オンライン実験データの品質管理（QC）。

ルール1: 回答の一貫性 … 「より複雑」「より単純」の両ブロックから求めた Cronbach's alpha >= 0.70
ルール2: 速すぎる回答 … 反応時間 0.4 秒未満の試行が 20% 以下（選好課題・感情課題の両方）
"""
import numpy as np
import pandas as pd

# 除外の基準
ALPHA_MIN = 0.70
FAST_RATE_MAX = 0.20
COMPARISONS_PER_WORD = 11   # 12 語の総当たりなので、各語は 1 ブロックで 11 回比較される


def cronbach_alpha(items: pd.DataFrame) -> float:
    """行 = 感情語、列 = 測定（2 ブロック）の Cronbach's alpha。"""
    # k = 測定の数（ここでは「複雑」「単純」の 2 つ）
    k = items.shape[1]
    # 2 つの測定を足した得点のばらつき
    total_var = items.sum(axis=1).var(ddof=1)
    # 語が足りない、または全員同じ得点なら計算できない
    if len(items) < 2 or not total_var > 0:
        return np.nan
    # 2 つの測定がそろって動くほど 1 に近づく
    return k / (k - 1) * (1 - items.var(ddof=1).sum() / total_var)


def consistency_alpha(counts: pd.DataFrame) -> float:
    """1 人分の選択回数から alpha を計算する。

    「単純」として選ばれた回数は反転させ、「複雑」側と向きをそろえる。
    元の分析と同じく、両ブロックで 1 回以上選ばれた語だけを使う。
    """
    # 一度も選ばれなかった語を除く
    used = counts[(counts.chosen_as_complex > 0) & (counts.chosen_as_simple > 0)]
    # 11 回中「単純」に x 回選ばれた語は、「複雑」側では 11 - x 回に相当する
    return cronbach_alpha(pd.DataFrame({
        "complex": used.chosen_as_complex,
        "simple_reversed": COMPARISONS_PER_WORD - used.chosen_as_simple,
    }))


def qc_table(word_counts: pd.DataFrame, response_times: pd.DataFrame) -> pd.DataFrame:
    """参加者ごとの QC 指標と合否をまとめる。"""
    # 1. 参加者ごとに一貫性（alpha）を計算する
    alpha = pd.Series({qc_id: consistency_alpha(g) for qc_id, g in word_counts.groupby("qc_id")}, name="alpha")
    # 2. 反応時間の表に alpha を結合する
    qc = response_times.set_index("qc_id").join(alpha)
    # 3. 2 つのルールで合否を決め、両方を満たした人だけを残す
    qc["pass_alpha"] = qc.alpha >= ALPHA_MIN
    qc["pass_rt"] = (qc.fast_rate_preference <= FAST_RATE_MAX) & (qc.fast_rate_emotion <= FAST_RATE_MAX)
    qc["keep"] = qc.pass_alpha & qc.pass_rt
    return qc
