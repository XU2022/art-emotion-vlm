"""2-2 指標の図。"""
import matplotlib.pyplot as plt

from common.dataset import EMOTION_JA
from common.style import AXIS, BLUE


def emotion_map(scales):
    # 参加者全員の平均を求める
    m = scales.groupby("emotion")[["valence", "complexity"]].mean()
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.axhline(0, color=AXIS, lw=1); ax.axvline(0, color=AXIS, lw=1)
    # 1 つの点 = 1 つの感情
    ax.scatter(m.valence, m.complexity, s=60, color=BLUE, edgecolor="white", lw=1.5, zorder=3)
    # 文字が重ならないように、位置を調整する感情
    offset = {"fear": (-4, -17), "happiness": (0, -15), "anger": (0, -15), "sadness": (0, 9)}
    for e, row in m.iterrows():
        ax.annotate(EMOTION_JA[e], row, xytext=offset.get(e, (0, 9)), textcoords="offset points", ha="center", fontsize=10)
    ax.margins(0.12)
    ax.set(xlabel="← ネガティブ　　感情価　　ポジティブ →", ylabel="← 単純　　複雑 →",
           title="感情語の尺度値")
    ax.grid(True)
    return fig
