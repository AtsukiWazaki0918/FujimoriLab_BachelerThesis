# map_basin_indicator.R : 作物区分ごとに、指標別（YEXO と Nelson の 6 指標）の変化を国 × 流域の世界地図に塗る（2026-11-27）
#   入力 : ../data/tab_response_type_basin.csv（fig3_basin_calc.py の出力。2050 年、RCP7.0 − NoCC、オゾンなし [%]）
#            YEXO, YTOT, AREA, PROD = 流域の値、TRSH, CONS, PRICE = 国の値（同じ国の流域は同じ色）
#          ../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp（AIM-ALPHA の国 × 流域、400 単位）
#   出力 : ../output/map_basin/map_basin_<作物区分>.png（7 枚。1 枚に 7 指標 + 凡例）
#   色   : 赤 = 減少、青 = 増加（Jägermeyr et al. 2021 と同じ向き。2026-11-29 に変更）。区切りは全ての作物・指標で共通：±1, ±2, ±5, ±10, ±20 [%]（TRSH は %ポイント）。
#          ±20 の外は端の色。灰色 = 生産なし・データなし
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")
suppressMessages(library(sf))
sf_use_s2(FALSE)

shp <- st_read("../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp", quiet = TRUE)
d <- read.csv("../data/tab_response_type_basin.csv", fileEncoding = "UTF-8-BOM")
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
cname <- c(WHT = "小麦", RIC = "米", CGR = "粗粒穀物", OSD = "油糧種子",
           SGC = "甘味資源作物（サトウキビ・テンサイ）", VFN = "イモ類・豆類・ナッツ類・野菜・果物", OCR = "その他の作物（嗜好作物・香辛料）")
vars <- c("YEXO", "YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE")
vname <- c(YEXO = "外生収量", YTOT = "最終収量", AREA = "収穫面積", PROD = "生産量",
           TRSH = "純輸入量（生産量比、%ポイント）", CONS = "消費量", PRICE = "生産者価格")
brk <- c(-Inf, -20, -10, -5, -2, -1, 0, 1, 2, 5, 10, 20, Inf)
pal <- c("#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#FFF5F0",
         "#F0F5FF", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061")
blab <- c("< −20", "−20〜−10", "−10〜−5", "−5〜−2", "−2〜−1", "−1〜0", "0〜1", "1〜2", "2〜5", "5〜10", "10〜20", "> 20")
bb <- c(-170, -58, 180, 80)

for (cr in crops) {
  m <- merge(shp, d[d$Crop == cr, c("Country", "Basin", vars)], by.x = c("ISO_A3", "Basin"),
             by.y = c("Country", "Basin"), all.x = TRUE)
  png(sprintf("../資料に使用/作物別地図/map_basin_%s.png", cr), width = 3300, height = 3000, res = 300,
      family = "Noto Sans CJK JP")
  par(mfrow = c(4, 2), mar = c(0.2, 0.2, 1.8, 0.2), oma = c(0, 0, 0, 0))
  for (v in vars) {
    x <- m[[v]]
    col <- ifelse(is.na(x), "grey85", pal[cut(x, brk, labels = FALSE, right = FALSE)])
    plot(st_geometry(m), col = col, border = "grey50", lwd = 0.12, xlim = bb[c(1, 3)], ylim = bb[c(2, 4)])
    title(main = vname[[v]], cex.main = 1.35, line = 0.3)   # 2026-11-30：文字を大きくした
  }
  plot.new()
  legend("center", legend = c(blab, "生産なし・データなし"), fill = c(pal, "grey85"), border = "grey50", bty = "n",
         ncol = 2, cex = 1.2, title = "2050 年の変化 [%]（赤 = 減少、青 = 増加）")
  # 図内タイトルは付けない（スライドの図の説明に書く。2026-11-29）
  dev.off()
}
