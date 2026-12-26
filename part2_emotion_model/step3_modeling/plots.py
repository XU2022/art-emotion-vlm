"""2-3 モデル分析の図。"""
import matplotlib.pyplot as plt

from common.style import BLUE, INK

from ..step2_indicators.indicators import FEATURE_JA


def effect_forest(effects):
    """指標を 1 SD 増やしたときの好みの変化と、95% 区間。"""
    t = effects.set_index("term").loc[list(FEATURE_JA)[::-1]]      # 横棒は下から描かれるので、逆順にする
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    # 0 の線。区間がこの線をまたがなければ、効果があると考える
    ax.axvline(0, color=INK, lw=1)
    ax.hlines(range(len(t)), t.low, t.high, color=BLUE, lw=2.5)
    ax.scatter(t.value, range(len(t)), s=60, color=BLUE, edgecolor="white", lw=1.2, zorder=3)
    for y, (v, h) in enumerate(zip(t.value, t.high)):
        ax.text(h + 0.01, y, f"{v:+.2f}".replace("-", "−"), va="center")
    ax.set_yticks(range(len(t))); ax.set_yticklabels([FEATURE_JA[f] for f in t.index], color=INK)
    ax.set(xlabel="好み（1〜5）の変化と 95% 区間", xlim=(-0.15, 0.56))
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.grid(axis="x")
    return fig
