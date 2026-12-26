# 複雑さの指標が、感情価だけでは説明できない「絵の好み」の違いを説明するかを調べる
# ベイズ混合効果・順序ロジスティック回帰（brms + cmdstanr）で M1 と M2 を比べる
# 実行（リポジトリ直下で）: Rscript part2_emotion_model/step3_modeling/bayesian_models.R          （数時間）
# 動作確認だけなら:         Rscript part2_emotion_model/step3_modeling/bayesian_models.R 200 20   （反復数, 参加者数）
suppressPackageStartupMessages({ library(brms); library(cmdstanr) })

# 1. 設定: 引数があれば短い動作確認、なければ本番
args   <- as.integer(commandArgs(trailingOnly = TRUE))
CHECK  <- length(args) == 2
OUT    <- if (CHECK) "results/part2_emotion_model/check" else "results/part2_emotion_model"
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
save_csv <- function(x, name) write.csv(x, file.path(OUT, name), row.names = FALSE)

# 2. 2-2 の指標を読み込む。全評価で標準化してから、感情を 1 つも選ばなかった評価（欠損）を除く
d <- read.csv("results/part2_emotion_model/model_features.csv")
if (CHECK) d <- d[d$subject_id %in% head(unique(d$subject_id), args[2]), ]
x <- c("valence", "surprisal", "variety", "conflict", "subjective_complexity", "span")
d[x] <- scale(d[x])
d <- na.omit(d)
d$preference <- factor(d$preference, levels = 1:5, ordered = TRUE)

# 3. モデル: 参加者ごと、絵ごとの差はランダム効果
# cs() = しきい値ごとに係数を変える項（比例オッズの仮定が成り立たなかった指標に使う）
f1 <- preference ~ valence + (1 | subject_id) + (1 | art_id)
f2 <- preference ~ valence + cs(surprisal) + cs(variety) + cs(conflict) + cs(subjective_complexity) + cs(span) +
  (1 | subject_id) + (1 | art_id)
# M2 の事前分布: 極端な値になりにくくする弱い仮定（M1 は brms の既定値）
prior2 <- c(prior(normal(0, 2), class = "b"), prior(normal(0, 3), class = "Intercept"), prior(exponential(1), class = "sd"))

# 4. 推定
fit <- function(formula, prior, iter) {
  brm(formula, data = d, family = cumulative("logit"), prior = prior, chains = 4, cores = 4,
      iter = if (CHECK) args[1] else iter, seed = 2025, init = "0",
      control = list(adapt_delta = 0.95), backend = "cmdstanr", silent = 2, refresh = 0)
}
M1 <- fit(f1, NULL, 4000)
M2 <- fit(f2, prior2, 6000)

# 5. 収束の確認
converge <- function(m) data.frame(rhat_max = max(summary(m)$fixed$Rhat), ess_min = min(summary(m)$fixed$Bulk_ESS),
                                   divergences = sum(subset(nuts_params(m), Parameter == "divergent__")$Value))
save_csv(cbind(model = c("M1", "M2"), rbind(converge(M1), converge(M2))), "step3_convergence.csv")

# 6. M1 と M2 の比較: LOO（予測の良さ）と、固定効果だけの R²
loos <- loo_compare(list(M1 = loo(M1), M2 = loo(M2)))
save_csv(data.frame(model = rownames(loos), loos[, c("elpd_diff", "se_diff")]), "step3_loo.csv")
r2 <- rbind(bayes_R2(M1, re_formula = NA), bayes_R2(M2, re_formula = NA))
save_csv(data.frame(model = c("M1", "M2"), value = r2[, "Estimate"], low = r2[, "Q2.5"], high = r2[, "Q97.5"]), "step3_r2.csv")

# 7. M2 の効果の大きさ: 指標を 1 SD 増やしたとき、好みの期待値（1〜5）が何点変わるか
set.seed(2025)
ids <- sort(sample(ndraws(M2), min(500, ndraws(M2))))
expected <- function(data) {
  p <- posterior_epred(M2, newdata = data, draw_ids = ids, re_formula = NA)   # 事後標本 × 評価 × 5 段階の確率
  Reduce(`+`, lapply(1:5, function(k) k * p[, , k]))
}
base <- expected(d)
effect <- function(name) {
  up <- d
  up[[name]] <- up[[name]] + 1
  diff <- rowMeans(expected(up) - base)
  data.frame(term = name, value = mean(diff), low = quantile(diff, .025), high = quantile(diff, .975))
}
save_csv(do.call(rbind, lapply(x, effect)), "step3_effects.csv")
