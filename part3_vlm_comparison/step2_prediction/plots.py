"""3-2 予測の図。"""
import matplotlib.pyplot as plt
import numpy as np

from common.style import INK


def increment_forest(table):
    """画像特徴に感情ラベルを足したときの R² の増分と 95% 区間。"""
    t = table.iloc[::-1]
    y = np.arange(len(t))
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    # 0 の線。区間がこの線をまたぐ場合は、改善を確認できたとは言えない
    ax.axvline(0, color=INK, lw=1)
    # 点 = 増分、横線 = 95% 区間
    ax.hlines(y, t.low.to_numpy(float), t.high.to_numpy(float), color=t.colour, lw=2.5)
    ax.scatter(t.value.to_numpy(float), y, s=65, color=t.colour, edgecolor="white", lw=1.2, zorder=3)
    for yi, (v, h) in enumerate(zip(t.value, t.high)):
        ax.text(h + 0.006, yi, f"{v:+.3f}".replace("-", "−"), va="center")
    ax.set_yticks(y); ax.set_yticklabels(t.index, color=INK)
    ax.set(xlim=(-0.1, 0.23), xlabel="R² の増分（画像特徴だけの予測に対して）")
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.grid(axis="x")
    return fig
