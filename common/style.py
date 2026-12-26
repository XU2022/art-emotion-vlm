"""図の共通の見た目（色・日本語フォント）。"""
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 文字、補助の文字、目盛り線、軸の色
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#c2c2c2"      # AI = 青、人 = オレンジ、画像 = 灰


def use_style():
    # パソコンに入っている日本語フォントを探す（文字化けを防ぐ）
    installed = {f.name for f in font_manager.fontManager.ttflist}
    japanese = [f for f in ("Yu Gothic", "Meiryo", "Hiragino Sans", "Noto Sans CJK JP", "IPAexGothic") if f in installed]
    # 全ての図に共通の設定
    plt.rcParams.update({
        "font.family": japanese[:1] or ["DejaVu Sans"], "font.size": 10.5, "axes.unicode_minus": False,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": AXIS,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 12,
        "axes.axisbelow": True, "grid.color": GRID, "legend.frameon": False,
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight", "figure.facecolor": "white",
    })
