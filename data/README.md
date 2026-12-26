# データ

| ファイル | 単位 | 内容 |
|---|---|---|
| `ratings.csv` | 参加者 × 絵 | 感情 12 項目（0/1）、好み（1〜5） |
| `emotion_scales.csv` | 参加者 × 感情語 | 複雑さ、感情価（一対比較から推定） |
| `qc_word_counts.csv` | 参加者 × 感情語 | 「より複雑」「より単純」に選ばれた回数 |
| `qc_response_times.csv` | 参加者 | 反応時間 < 400 ms の試行の割合 |
| `vlm_emotions.csv` | モデル × 絵 × 感情 | AI の「Yes」の確率 |
| `vlm_liking.csv` | モデル × 絵 | AI の好み（1〜5） |
| `artworks.csv` | 絵 | 作品名、作者、年、様式 |
| `clip_features.npz` | 絵 | CLIP ViT-B/16 の画像特徴（512 次元） |
| `cv_folds.csv` | 絵 | 交差検証の分割（10 分割 × 20 回） |

## AI のモデル（2026 年 9〜11 月に取得）

| モデル | バージョン | 確率の求め方 |
|---|---|---|
| GPT-4.1 | gpt-4.1-2025-04-14 | logprob |
| GPT-5.5 | gpt-5.5-2026-04-23 | logprob |
| Claude Sonnet 5 | claude-sonnet-5 | 10 回の割合 |
| Gemini 3.8 Flash | gemini-3.8-flash | 10 回の割合 |
| DeepSeek Flash | deepseek-flash | 10 回の割合 |

## 注意

- `subject_id` と `qc_id` は対応しない（匿名化のため）
- 年齢・性別、生データ、絵の画像は含まない
