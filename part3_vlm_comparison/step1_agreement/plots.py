"""3-1 一致度の図。"""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from common.dataset import EMOTION_JA
from common.style import BLUE, GREY, INK, ORANGE


def emotion_heatmap(table):
    """感情（行）× モデル（列）の相関。"""
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    # 相関が高いほど、濃い青で塗る
    cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#7fb2ec"])
    ax.imshow(table, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    # 各マスに相関の値を書く
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            ax.text(j, i, f"{table.iloc[i, j]:.2f}", ha="center", va="center", fontsize=10)
    ax.set_xticks(range(table.shape[1])); ax.set_xticklabels([c.replace(" ", "\n", 1) for c in table.columns], color=INK)
    ax.set_yticks(range(table.shape[0])); ax.set_yticklabels([EMOTION_JA[e] for e in table.index], color=INK)
    # マスの間に白い線を引く
    ax.set_xticks(np.arange(table.shape[1] + 1) - 0.5, minor=True); ax.set_yticks(np.arange(table.shape[0] + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("一致しやすい感情と、しにくい感情がある")
    return fig


def label_rates(human, ai):
    """感情ごとの「感じる」の割合。人と AI（5 モデル平均）。"""
    # 人と AI の差が小さい順に並べる
    order = (ai - human).sort_values().index
    y = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    # 灰色の線で、人と AI の差をつなぐ
    ax.hlines(y, np.minimum(human[order], ai[order]), np.maximum(human[order], ai[order]), color=GREY, lw=2)
    ax.scatter(human[order], y, s=60, color=ORANGE, marker="s", edgecolor="white", lw=1.2, zorder=3, label="人")
    ax.scatter(ai[order], y, s=65, color=BLUE, edgecolor="white", lw=1.2, zorder=3, label="AI（5 モデルの平均）")
    ax.set_yticks(y); ax.set_yticklabels([EMOTION_JA[e] for e in order], color=INK)
    ax.set(xlim=(0, 0.6), xlabel="「感じる」の割合（100 枚の平均）")
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.grid(axis="x"); ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.5))
    return fig
