# scatter_yexo_item_basin.R : AIM-ALPHA の国 × 流域 × 品目（13 品目）の、YEXO に対する 6 指標の散布図と回帰（Nelson Fig. 3 と同じ考え方。2026-11-27）
#   入力 : ../data/nelson_item_basin.csv（nelson_item_basin_calc.py の出力）
#   出力 : ../資料に使用/02_scatter_yexo_item_basin.png（2 行 × 3 列。YTOT, AREA, PROD / TRSH, CONS, PRICE）
#   回帰 : 指標 = a + b × YEXO（最小二乗）。全ての点で計算（2026-11-29 に変更。以前は YEXO・指標の上下 5% を除いていた）
#          （fig3_basin と同じ除き方）。除いた点は灰色の白抜きの丸、線分は残った点の YEXO の範囲
#   各パネルは正方形で原点が中心。横軸・縦軸とも ±Lx（YEXO の 2〜98% 点の絶対値の最大 × 1.1）で、縦横の目盛りの比は 1:1（2026-11-29 変更）。
#   範囲の外の点は描かない（回帰には含めるかどうかは上の 5〜95% の規則による）
#   パネル内の数字 = 傾き b、切片 a、R²、相関係数 r（* = p < 0.05）、n（回帰に使った点 / 全ての点）
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/nelson_item_basin.csv", fileEncoding = "UTF-8-BOM")
vars <- c("YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE")
jp <- c(YTOT = "最終収量", AREA = "収穫面積", PROD = "生産量", TRSH = "純輸入量", CONS = "消費量", PRICE = "生産者価格")
Lx <- 1.1 * max(abs(quantile(d$YEXO, c(0.02, 0.98))))
star <- function(p) if (p < 0.05) "*" else ""
res <- list()

png("../資料に使用/02_scatter_yexo_item_basin.png", width = 3000, height = 2150, res = 420, family = "Noto Sans CJK JP")
par(mfrow = c(2, 3), pty = "s", mar = c(3, 3.2, 0.5, 0.5), oma = c(0.3, 0.5, 0.3, 0.5), mgp = c(1.8, 0.5, 0), tcl = -0.25)
for (v in vars) {
  q <- d[!is.na(d[[v]]), c("YEXO", v)]; y <- q[[v]]; x <- q$YEXO
  Ly <- Lx   # 2026-11-29：縦軸も横軸と同じ範囲にし、縦横の目盛りの比を 1:1 にそろえる
  keep <- rep(TRUE, length(x))   # 2026-11-29：全ての点で回帰する（点を除く根拠を用意できないため。Nelson et al. 2014 と同じ）
  fit <- lm(y[keep] ~ x[keep]); sm <- summary(fit)$coefficients
  b <- sm[2, 1]; a <- sm[1, 1]; r2 <- summary(fit)$r.squared; r <- cor(x[keep], y[keep])
  res[[v]] <- c(n_all = length(y), n = sum(keep), a = a, b = b, p_a = sm[1, 4], p_b = sm[2, 4], r2 = r2, r = r)
  plot(NA, xlim = c(-Lx, Lx), ylim = c(-Ly, Ly), xaxs = "i", yaxs = "i", las = 1, xlab = "外生収量 [%]", ylab = paste0(jp[[v]], if (v == "TRSH") " [%ポイント]" else " [%]"))
  abline(h = 0, v = 0, col = "grey60", lty = 3)
  if (v == "YTOT") abline(0, 1, col = "grey60", lty = 2)
  points(x[!keep], y[!keep], pch = 1, col = "grey65", cex = 0.4, lwd = 0.5)
  points(x[keep], y[keep], pch = 16, col = adjustcolor("#2E5C8A", 0.35), cex = 0.45)
  xs <- c(-Lx, Lx); segments(xs[1], a + b * xs[1], xs[2], a + b * xs[2], lwd = 2.2, col = "#1F3864")
  # 2026-11-30：パネル上の指標名は消した（縦軸に書いてあるため）。文字を大きくするため res を 420 に上げた
  legend(if (b > 0) "topleft" else "topright", bty = "n", cex = 0.8, bg = "white",
         legend = c(sprintf("傾き = %.2f%s", b, star(sm[2, 4])), sprintf("切片 = %.2f%s", a, star(sm[1, 4])),
                    sprintf("R² = %.2f", r2), sprintf("n = %d", length(y))))
}
# 図内の注記は付けない（スライドの図の説明に書く。2026-11-29）
dev.off()
out <- do.call(rbind, res); write.csv(data.frame(Variable = rownames(out), round(out, 4)), "../data/scatter_yexo_item_basin_regression.csv",
                                      row.names = FALSE, fileEncoding = "UTF-8")
print(round(out, 3))
