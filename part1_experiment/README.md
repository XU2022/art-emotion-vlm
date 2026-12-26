# 1. 実験プログラム

オンライン実験を、実験室用に PsychoPy（2024.2.4）で書き直したものです。課題の内容は[トップの README](../README.md) にあります。

| ファイル | 内容 |
|---|---|
| `exp2_inlab_simple.py` | 課題 1〜3 とアンケートを行うプログラム |
| `stimuli/emotion_word.csv` | 感情語 12 語 |
| `stimuli/word_pairings.csv` | 課題 1 の感情語の組み合わせ（66 ペア） |
| `stimuli/task_conditions.csv` | 課題 1 の質問文 |
| `stimuli/pattern1.csv`、`pattern2.csv` | 課題 2、3 の絵のリスト（50 枚ずつ） |
| `stimuli/demo.csv`、`demo_art/` | デモ用の絵 6 枚と出典（パブリックドメイン） |

## 実行

`exp2_inlab_simple.py` を実行し、モードを選択。

- `test`：デモ（3 語、6 枚）。そのまま動きます
- `formal`：本番（12 語、50 枚）。画像は著作権のため含めていません。`pattern1.csv`、`pattern2.csv` のファイル名で `stimuli/art/` に置く必要があります
