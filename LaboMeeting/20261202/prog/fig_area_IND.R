# fig_area_IND.R : インドの作物区分別の収穫面積の差（RCP7.0 − NoCC）を、年ごとの積み上げ棒で描く
#   入力 : ../data/fig_area_IND.csv（fig_area_IND_calc.py の出力。Scenario, Water, Crop, Year, area[1000 ha]）
#   出力 : ../output/fig_area_IND.png
#   3 つのパネル：Total（灌漑 + 天水）、Irrigation（灌漑）、Rainfed（天水）。縦軸の範囲は 3 つで同じ
#   棒：作物区分（7 区分）の差。正は 0 から上へ、負は 0 から下へ積む（WHT, RIC, CGR, OSD, SGC, VFN, OCR の順）
#   黒の点と線：CRP（13 品目の和）の差 = 棒の正と負の合計
#   色：OneTime/20261125 の fig3_alpha_region.R と同じ
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/fig_area_IND.csv", fileEncoding = "UTF-8-BOM")
d <- d[d$Scenario == "diff", ]
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
ccol  <- c(WHT = "#E69F00", RIC = "#56B4E9", CGR = "#009E73", OSD = "#8C7A00", SGC = "#0072B2", VFN = "#D55E00",
           OCR = "#CC79A7")
years <- sort(unique(d$Year)); years <- years[years >= 2020]
waters <- c(Total = "Total (irrigated + rainfed)", Irrigation = "Irrigated", Rainfed = "Rainfed")

val <- function(w, cr, y) { v <- d$area[d$Water == w & d$Crop == cr & d$Year == y]; if (length(v)) v else 0 }
rng <- c(0, 0)
for (w in names(waters)) for (y in years) {
  v <- sapply(crops, function(cr) val(w, cr, y))
  rng <- range(rng, sum(v[v > 0]), sum(v[v < 0]))
}
rng <- rng * 1.08

png("../output/fig_area_IND.png", width = 3600, height = 1500, res = 300)
par(oma = c(0, 0, 1.6, 0))
layout(matrix(1:4, 1), widths = c(1, 1, 1, 0.45))
par(mar = c(4, 4.5, 3, 0.5), mgp = c(2.6, 0.7, 0))
for (w in names(waters)) {
  plot(NA, xlim = c(0.5, length(years) + 0.5), ylim = rng, xaxt = "n", xlab = "Year",
       ylab = "Difference from NoCC [1000 ha]", main = waters[[w]], las = 1)
  axis(1, at = seq_along(years), labels = years)
  abline(h = 0, col = "grey40")
  for (i in seq_along(years)) {
    pos <- 0; neg <- 0
    for (cr in crops) {
      v <- val(w, cr, years[i])
      if (v > 0) { rect(i - 0.35, pos, i + 0.35, pos + v, col = ccol[[cr]], border = "white", lwd = 0.5); pos <- pos + v }
      if (v < 0) { rect(i - 0.35, neg + v, i + 0.35, neg, col = ccol[[cr]], border = "white", lwd = 0.5); neg <- neg + v }
    }
  }
  net <- sapply(years, function(y) val(w, "CRP", y))
  lines(seq_along(years), net, lwd = 1.5); points(seq_along(years), net, pch = 16)
  mtext(sprintf("2050 net: %+.0f", net[length(net)]), side = 3, line = 0.1, cex = 0.7)
}
par(mar = c(4, 0, 3, 0)); plot.new()
legend("topleft", legend = c(crops, "CRP (net)"), col = c(ccol[crops], "black"), pch = c(rep(15, 7), 16),
       pt.cex = c(rep(2, 7), 1), lty = c(rep(NA, 7), 1), lwd = c(rep(NA, 7), 1.5), bty = "n", cex = 1.0)
mtext("IND (AIM-ALPHA): harvested area, RCP7.0 w/o O3 minus NoCC w/o O3", side = 3, line = 0.3, outer = TRUE,
      cex = 0.9, font = 2, adj = 0.02)
dev.off()
