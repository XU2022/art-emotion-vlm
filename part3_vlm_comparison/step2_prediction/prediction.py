"""絵の平均の好みを、画像特徴と感情ラベルから予測する（scikit-learn）。"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeCV
from sklearn.metrics import r2_score
from sklearn.model_selection import GridSearchCV, KFold, PredefinedSplit, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from common.dataset import human_labels, human_liking

ALPHAS = np.logspace(-3, 5, 25)                 # リッジ回帰の正則化の強さの候補
N_COMPONENTS = [5, 10, 20, 30]                  # 画像特徴の主成分の数の候補
SEED = 20261115


def make_model(labels, image):
    """標準化（画像特徴は主成分分析も）→ リッジ回帰。"""
    # 左側の n 列 = 感情ラベル、残りの列 = 画像特徴。それぞれ別に前処理する
    n = 0 if labels is None else labels.shape[1]
    steps = []
    if labels is not None:
        steps.append(("labels", StandardScaler(), slice(0, n)))
    if image is not None:
        steps.append(("image", Pipeline([("scale", StandardScaler()), ("pca", PCA(whiten=True, svd_solver="full"))]), slice(n, None)))
    model = Pipeline([("prepare", ColumnTransformer(steps)), ("ridge", RidgeCV(alphas=ALPHAS))])
    if image is None:
        return model
    # 主成分の数は、学習データの中の 5 分割交差検証で選ぶ
    return GridSearchCV(model, {"prepare__image__pca__n_components": N_COMPONENTS},
                        cv=KFold(5, shuffle=True, random_state=SEED), scoring="neg_mean_squared_error")


def cross_validate(feature_sets, y, folds, n_jobs=8):
    """feature_sets: 名前 → (感情ラベル or None, 画像特徴 or None)。戻り値: 名前 → 予測（繰り返し × 絵）。"""
    y, folds, preds = np.asarray(y), np.asarray(folds), {}
    for name, (labels, image) in feature_sets.items():
        x = np.hstack([np.asarray(f) for f in (labels, image) if f is not None])
        # 分け方を変えながら、学習に使っていない絵を予測する
        preds[name] = np.array([cross_val_predict(make_model(labels, image), x, y, cv=PredefinedSplit(fold), n_jobs=n_jobs)
                                for fold in folds.T])
    return preds


def mean_r2(pred, y):
    """繰り返しごとに R² を計算し、平均する。"""
    return r2_score(np.tile(y, (len(pred), 1)).T, pred.T)


def compare(preds, y, name, reference=None, n_boot=2000):
    """R²（reference があれば、R² の差）と 95% 区間。区間は、絵を選び直すブートストラップで求める。"""
    y, rng = np.asarray(y), np.random.default_rng(SEED)

    def value(i):
        r2 = mean_r2(preds[name][:, i], y[i])
        return r2 if reference is None else r2 - mean_r2(preds[reference][:, i], y[i])
    boot = [value(rng.choice(len(y), len(y))) for _ in range(n_boot)]
    low, high = np.percentile(boot, [2.5, 97.5])
    return {"value": value(np.arange(len(y))), "low": low, "high": high}


def split_half_check(ratings, image, folds, n_jobs=8):
    """参加者を半分に分け、好みを答えた人とは別の人の感情ラベルでも、予測が良くなるかを調べる。"""
    rows = []
    for rep in folds:
        # 見た絵のセット（50 枚ずつ 2 種類）ごとに、半分の参加者を選ぶ
        people = ratings.groupby("subject_id").art_id.min().reset_index()
        half = people.groupby("art_id").subject_id.sample(frac=0.5, random_state=len(rows))
        a, b = ratings[ratings.subject_id.isin(half)], ratings[~ratings.subject_id.isin(half)]
        # 半分 B の好みを、画像だけ・同じ人（B）のラベル・別の人（A）のラベルで予測する
        y = human_liking(b)
        preds = cross_validate({"image": (None, image), "same": (human_labels(b), image), "other": (human_labels(a), image)},
                               y, folds[[rep]], n_jobs)
        r2 = {name: mean_r2(p, y) for name, p in preds.items()}
        rows.append({"same": r2["same"] - r2["image"], "other": r2["other"] - r2["image"]})
    return pd.DataFrame(rows)
