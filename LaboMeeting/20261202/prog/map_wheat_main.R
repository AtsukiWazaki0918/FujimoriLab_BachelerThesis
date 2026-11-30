# map_wheat_main.R : 発表用。小麦の4指標（外生収量・生産者価格・収穫面積・純輸入量）だけを大きく描いた世界地図（2026-11-29）
#   入力 : ../data/tab_response_type_basin.csv（2050 年、RCP7.0 − Baseline、オゾン濃度の変化なし [%]）
#          ../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp
#   出力 : ../資料に使用/作物別地図/map_wheat_main.png（2 × 2 の地図 + 右に凡例。図内タイトルなし）
#   色・区切りは map_basin_indicator.R と同じ（赤 = 減少、青 = 増加。Jägermeyr et al. 2021 と同じ向き）
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")
suppressMessages(library(sf))
sf_use_s2(FALSE)
shp <- st_read("../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp", quiet = TRUE)
d <- read.csv("../data/tab_response_type_basin.csv", fileEncoding = "UTF-8-BOM")
vars <- c("YEXO", "PRICE", "AREA", "TRSH")
vname <- c(YEXO = "外生収量", PRICE = "生産者価格（国の値）", AREA = "収穫面積", TRSH = "純輸入量（国の値、生産量比 %ポイント）")
brk <- c(-Inf, -20, -10, -5, -2, -1, 0, 1, 2, 5, 10, 20, Inf)
pal <- c("#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#FFF5F0",
         "#F0F5FF", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061")
blab <- c("< −20", "−20〜−10", "−10〜−5", "−5〜−2", "−2〜−1", "−1〜0", "0〜1", "1〜2", "2〜5", "5〜10", "10〜20", "> 20")
bb <- c(-170, -58, 180, 80)
m <- merge(shp, d[d$Crop == "WHT", c("Country", "Basin", vars)], by.x = c("ISO_A3", "Basin"),
           by.y = c("Country", "Basin"), all.x = TRUE)
png("../資料に使用/作物別地図/map_wheat_main.png", width = 3600, height = 1650, res = 300, family = "Noto Sans CJK JP")
layout(matrix(c(1, 2, 5, 3, 4, 5), 2, byrow = TRUE), widths = c(1, 1, 0.36))
par(mar = c(0.1, 0.1, 1.5, 0.1))
for (v in vars) {
  x <- m[[v]]
  col <- ifelse(is.na(x), "grey85", pal[cut(x, brk, labels = FALSE, right = FALSE)])
  plot(st_geometry(m), col = col, border = "grey50", lwd = 0.12, xlim = bb[c(1, 3)], ylim = bb[c(2, 4)])
  title(main = vname[[v]], cex.main = 1.15, line = 0.3)
}
par(mar = c(0, 0, 0, 0))
plot.new()
legend("center", legend = c(rev(blab), "生産なし"), fill = c(rev(pal), "grey85"), border = "grey50", bty = "n",
       cex = 1.05, title = "変化 [%]", y.intersp = 1.1)
dev.off()
