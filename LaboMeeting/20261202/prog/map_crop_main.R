# map_crop_main.R : 発表用。作物ごとに外生収量・生産者価格・収穫面積・カロリー摂取量の 4 枚を大きく描いた世界地図（2026-11-30）
#   map_wheat_main.R を作物を選べるようにし、純輸入量の地図をカロリー摂取量の地図に替えたもの（戸竹さんのコメント）
#   入力 : ../data/tab_response_type_basin.csv（2050 年、RCP7.0 − Baseline、オゾン濃度の変化なし [%]）
#          ../data/calpc_crop_cty.csv（calPc_load：1 人あたりのカロリー摂取量の作物由来の分、国の値。pct = 変化率 [%]）
#            作成：all_scenario_World.gdx の calPc_load、2050 年、SSP2_BaU_CS_RCP70_woO3 / SSP2_BaU_CS_NoCC_woO3 − 1
#            group：WHT = wht、CGR = mze + crl、CRP = 一次作物 13 品目の合計（2026-11-30：全品目の合計から作物由来に変更）
#          ../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp
#   出力 : ../資料に使用/作物別地図/map_main_<作物>.png（2 × 2 の地図 + 右に凡例 2 つ。図内タイトルなし）
#   色   : 赤 = 減少、青 = 増加。外生収量・生産者価格・収穫面積は ±1, 2, 5, 10, 20 [%]、カロリー摂取量は変化が小さいので ±0.25, 0.5, 1, 2, 5 [%]
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")
suppressMessages(library(sf))
sf_use_s2(FALSE)
shp <- st_read("../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp", quiet = TRUE)
d <- read.csv("../data/tab_response_type_basin.csv", fileEncoding = "UTF-8-BOM")
k <- read.csv("../data/calpc_crop_cty.csv")
pal <- c("#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#FFF5F0",
         "#F0F5FF", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061")
brk <- c(-Inf, -20, -10, -5, -2, -1, 0, 1, 2, 5, 10, 20, Inf)
blab <- c("< −20", "−20〜−10", "−10〜−5", "−5〜−2", "−2〜−1", "−1〜0", "0〜1", "1〜2", "2〜5", "5〜10", "10〜20", "> 20")
kbrk <- c(-Inf, -5, -2, -1, -0.5, -0.25, 0, 0.25, 0.5, 1, 2, 5, Inf)
klab <- c("< −5", "−5〜−2", "−2〜−1", "−1〜−0.5", "−0.5〜−0.25", "−0.25〜0", "0〜0.25", "0.25〜0.5", "0.5〜1", "1〜2", "2〜5", "> 5")
vname <- c(YEXO = "外生収量", PRICE = "生産者価格（国の値）", AREA = "収穫面積", KCAL = "")
cnm <- c(WHT = "小麦", CGR = "粗粒穀物")
bb <- c(-170, -58, 180, 80)
for (cr in c("WHT", "CGR")) {
  m <- merge(shp, d[d$Crop == cr, c("Country", "Basin", "YEXO", "PRICE", "AREA")], by.x = c("ISO_A3", "Basin"),
             by.y = c("Country", "Basin"), all.x = TRUE)
  kk <- k[k$group == cr, ]
  m <- merge(m, data.frame(ISO_A3 = kk$cty, KCAL = kk$pct), by = "ISO_A3", all.x = TRUE)
  vname["KCAL"] <- sprintf("%s由来のカロリー摂取量（国の値）", cnm[[cr]])
  png(sprintf("../資料に使用/作物別地図/map_main_%s.png", cr), width = 3000, height = 1420, res = 300, family = "Noto Sans CJK JP")
  layout(matrix(c(1, 2, 5, 3, 4, 6), 2, byrow = TRUE), widths = c(1, 1, 0.5))
  par(mar = c(0.1, 0.1, 1.9, 0.1))
  for (v in c("YEXO", "PRICE", "AREA", "KCAL")) {
    x <- m[[v]]
    b <- if (v == "KCAL") kbrk else brk
    col <- ifelse(is.na(x), "grey85", pal[cut(x, b, labels = FALSE, right = FALSE)])
    plot(st_geometry(m), col = col, border = "grey50", lwd = 0.12, xlim = bb[c(1, 3)], ylim = bb[c(2, 4)])
    title(main = vname[[v]], cex.main = 1.4, line = 0.35)
  }
  par(mar = c(0, 0, 0, 0))
  plot.new()
  legend("center", legend = c(rev(blab), "生産なし"), fill = c(rev(pal), "grey85"), border = "grey50", bty = "n",
         cex = 1.05, title = "変化 [%]（上段・左下）", y.intersp = 0.95)
  plot.new()
  legend("center", legend = c(rev(klab), "データなし"), fill = c(rev(pal), "grey85"), border = "grey50", bty = "n",
         cex = 1.05, title = "変化 [%]（右下）", y.intersp = 0.95)
  dev.off()
}
