# 2. 感情の指標とモデル分析

オンライン実験のデータ（377 名、18,850 評価）から感情の指標を計算し、絵の好みを説明できるかを調べています。

| 手順 | 内容 | プログラム |
|---|---|---|
| [2-1 前処理](step1_preprocessing/preprocessing.ipynb) | 回答の一貫性と反応時間で参加者を除外 | `quality_control.py` |
| [2-2 指標の計算](step2_indicators/indicators.ipynb) | 感情 12 項目から、感情価と複雑さ 5 指標を計算 | `indicators.py` |
| [2-3 モデル分析](step3_modeling/modeling.ipynb) | ベイズ混合効果モデル（brms） | `bayesian_models.R` |

## R の実行（リポジトリの一番上で）

```bash
Rscript part2_emotion_model/step3_modeling/bayesian_models.R         # 数時間
Rscript part2_emotion_model/step3_modeling/bayesian_models.R 200 20  # 動作確認
```
