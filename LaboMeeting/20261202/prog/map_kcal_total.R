# map_kcal_total.R : 補足資料。カロリー摂取量の変化の世界地図 2 枚（作物由来の合計、全品目の合計）（2026-11-30）
#   入力 : ../data/calpc_crop_cty.csv（group = CRP：一次作物 13 品目由来のカロリー摂取量、国の値、変化率 [%]）
#          ../data/foodcal_cty.csv（foodCal_load：1 人 1 日あたりのカロリー摂取量、全品目の合計（畜産物・加工品を含む）、国の値、変化率 [%]）
#          ../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp
#   出力 : ../資料に使用/作物別地図/map_kcal_total.png（2 × 1 の地図 + 右に凡例。図内タイトルなし）
#   色   : 赤 = 減少、青 = 増加。区切りは map_crop_main.R のカロリー摂取量と同じ ±0.25, 0.5, 1, 2, 5 [%]
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")
suppressMessages(library(sf))
sf_use_s2(FALSE)
shp <- st_read("../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp", quiet = TRUE)
k1 <- read.csv("../data/calpc_crop_cty.csv"); k1 <- k1[k1$group == "CRP", ]
k2 <- read.csv("../data/foodcal_cty.csv")
pal <- c("#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#FFF5F0",
         "#F0F5FF", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061")
kbrk <- c(-Inf, -5, -2, -1, -0.5, -0.25, 0, 0.25, 0.5, 1, 2, 5, Inf)
klab <- c("< −5", "−5〜−2", "−2〜−1", "−1〜−0.5", "−0.5〜−0.25", "−0.25〜0", "0〜0.25", "0.25〜0.5", "0.5〜1", "1〜2", "2〜5", "> 5")
m <- merge(shp, data.frame(ISO_A3 = k1$cty, CRP = k1$pct), by = "ISO_A3", all.x = TRUE)
m <- merge(m, data.frame(ISO_A3 = k2$cty, TOT = k2$pct), by = "ISO_A3", all.x = TRUE)
bb <- c(-170, -58, 180, 80)
png("../資料に使用/作物別地図/map_kcal_total.png", width = 3000, height = 2700, res = 300, family = "Noto Sans CJK JP")
layout(matrix(c(1, 3, 2, 3), 2, byrow = TRUE), widths = c(1, 0.3))
par(mar = c(0.1, 0.1, 1.9, 0.1))
for (v in c("CRP", "TOT")) {
  x <- m[[v]]
  col <- ifelse(is.na(x), "grey85", pal[cut(x, kbrk, labels = FALSE, right = FALSE)])
  plot(st_geometry(m), col = col, border = "grey50", lwd = 0.12, xlim = bb[c(1, 3)], ylim = bb[c(2, 4)])
  title(main = c(CRP = "作物由来（一次作物13品目の合計）", TOT = "全品目の合計（畜産物・加工品を含む）")[[v]], cex.main = 1.5, line = 0.4)
}
par(mar = c(0, 0, 0, 0)); plot.new()
legend("center", legend = c(rev(klab), "データなし"), fill = c(rev(pal), "grey85"), border = "grey50", bty = "n",
       cex = 1.2, title = "変化 [%]", y.intersp = 1.0)
dev.off()
