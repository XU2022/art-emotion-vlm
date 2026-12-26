"""データの読み込み。以降の行列はすべて「絵 100 枚 × 感情 12 語」で、並び順も共通。"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, RESULTS = ROOT / "data", ROOT / "results"
# 12 の感情（英語の列名 → 実験で使った日本語）
EMOTION_JA = {"fear": "怖さ", "anger": "怒り", "sadness": "悲しみ", "surprise": "驚き", "happiness": "喜び",
              "love": "愛", "moved": "感動", "trust": "信頼", "disgust": "おぞましさ", "awe": "畏敬",
              "anxiety": "不安", "nostalgia": "懐かしさ"}
EMOTIONS = list(EMOTION_JA)
# 比べる 5 つの AI（データ上の名前 → 表示名）
MODELS = {"gpt-4.1": "GPT-4.1", "gpt-5.5": "GPT-5.5", "claude-sonnet-5": "Claude Sonnet 5",
          "gemini-3.8-flash": "Gemini 3.8 Flash", "deepseek-flash": "DeepSeek Flash"}


# ---------- 人のデータ ----------
# 1 行 = 1 人が 1 枚の絵に答えた結果
def load_ratings():
    return pd.read_csv(DATA / "ratings.csv")


def human_labels(ratings):
    """各感情を「感じた」と答えた人の割合。"""
    return ratings.groupby("art_id")[EMOTIONS].mean()


# 絵ごとの、好み（1〜5）の平均
def human_liking(ratings):
    return ratings.groupby("art_id").preference.mean()


# ---------- AI のデータ ----------
def ai_labels():
    """モデル名 → 「Yes」の確率の行列。GPT は logprob、他は 10 回の割合。"""
    d = pd.read_csv(DATA / "vlm_emotions.csv")
    # モデルごとに、分析に使う読み取り方の行だけを残す
    d = d[(d.readout == "logprob") == d.model.str.startswith("gpt")]
    # モデルごとに「絵 × 感情」の表に並べ替える
    return {name: d[d.model == m].pivot(index="art_id", columns="emotion", values="p_yes")[EMOTIONS] for m, name in MODELS.items()}


# 絵ごとの、AI の好み（1〜5）。列 = モデル
def ai_liking():
    d = pd.read_csv(DATA / "vlm_liking.csv")
    return d.pivot(index="art_id", columns="model", values="liking")[list(MODELS)].rename(columns=MODELS)


# ---------- 画像特徴と、交差検証の分け方 ----------
def image_features():
    """CLIP ViT-B/16 の画像特徴（512 次元、長さ 1 に正規化済み）。"""
    f = np.load(DATA / "clip_features.npz")
    return pd.DataFrame(f["features"].astype(float), index=f["art_id"])


def folds():
    """20 通りの 10 分割。列 = 繰り返し、値 = 分割番号。"""
    return pd.read_csv(DATA / "cv_folds.csv", index_col="art_id")
