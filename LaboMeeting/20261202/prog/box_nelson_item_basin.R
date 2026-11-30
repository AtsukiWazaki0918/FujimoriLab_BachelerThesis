# box_nelson_item_basin.R : AIM-ALPHA の国 × 流域 × 品目（13 品目）の Nelson の 7 指標の箱ひげ図（Nelson et al. 2014 Fig. 2 と同じ作り方。2026-11-27）
#   入力 : ../data/nelson_item_basin.csv（nelson_item_basin_calc.py の出力。2050 年、RCP7.0 − NoCC、オゾンなし [%]）
#   出力 : ../資料に使用/01_box_nelson_item_basin.png
#   指標の順番は Nelson の Fig. 2 と同じ：YEXO, YTOT, AREA, PROD, TRSH, CONS, PRICE（図の表記は日本語。2026-11-29 変更）
#   箱 = 第 1〜第 3 四分位、ひげ = 5〜95%、黒の太線 = 中央値、赤の点線 = 平均。ひげの外の点は描かない（Nelson と同じ）
#   下の数字 = 点の数 n、平均、標準偏差（全ての点で計算）
#   注意：重みは付けていない。TRSH・CONS・PRICE は国の値なので、同じ国の流域は同じ値で数える
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/nelson_item_basin.csv", fileEncoding = "UTF-8-BOM")
vars <- c("YEXO", "YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE")
st <- lapply(vars, function(v) { x <- d[[v]][!is.na(d[[v]])]
  c(quantile(x, c(0.05, 0.25, 0.5, 0.75, 0.95)), mean = mean(x), sd = sd(x), n = length(x)) })
names(st) <- vars
jp <- c(YEXO = "外生収量", YTOT = "最終収量", AREA = "収穫面積", PROD = "生産量", TRSH = "純輸入量", CONS = "消費量", PRICE = "生産者価格")
yl <- c(-30, 30)

png("../資料に使用/01_box_nelson_item_basin.png", width = 2400, height = 1800, res = 400, family = "Noto Sans CJK JP")
par(mar = c(7.6, 4.6, 0.6, 0.6), mgp = c(2.6, 0.7, 0))   # 2026-11-30：文字を大きくするため res を 400 に上げた
plot(NA, xlim = c(0.5, 7.5), ylim = yl, xaxt = "n", xlab = "", ylab = "変化率 [%]（純輸入量は %ポイント）", las = 1)
abline(h = seq(-30, 30, 10), col = "grey90"); abline(h = 0, col = "grey50")
for (i in seq_along(vars)) {
  s <- st[[vars[i]]]
  segments(i, s[1], i, s[2]); segments(i, s[4], i, s[5])
  segments(i - 0.12, s[1], i + 0.12, s[1]); segments(i - 0.12, s[5], i + 0.12, s[5])
  rect(i - 0.3, s[2], i + 0.3, s[4], col = "#9DB8D8", border = "#1F3864")
  segments(i - 0.3, s[3], i + 0.3, s[3], lwd = 3)
  segments(i - 0.3, s["mean"], i + 0.3, s["mean"], col = "red", lty = 3, lwd = 2)
}
axis(1, at = 1:7, labels = FALSE)
mtext(jp[vars], side = 1, line = 0.9, at = 1:7, font = 2, cex = 0.78)
par(xpd = NA)
yt <- yl[1] - c(0.235, 0.31, 0.385) * diff(yl)
text(-0.35, yt, c("n", "平均", "標準偏差"), adj = 0, cex = 0.75)
for (i in seq_along(vars)) {
  s <- st[[vars[i]]]
  text(i, yt, c(s["n"], sprintf("%.2f", s["mean"]), sprintf("(%.2f)", s["sd"])), cex = 0.75)
}
# 図内タイトルは付けない（スライドの図の説明に書く。2026-11-29）
dev.off()
