# fig_area_capbind.R : 耕地の上限の制約（CroCapEq）が効いている流域の、作物区分別の収穫面積の差（RCP7.0 − NoCC）
#   入力 : ../data/fig_area_capbind.csv（fig_area_capbind_calc.py の出力）
#   出力 : ../output/fig_area_capbind.png
#   パネル：エジプト・ナイル川流域（EGY, NILE）、パキスタン・インダス川流域（PAK, SABA）。差が大きい 2 つ
#   棒 = 作物区分の差（正は上へ・負は下へ積む）、黒の点と線 = CRP（収穫面積の合計）の差、
#   赤の破線 = 耕地（QLCro）の差。耕地が上限に達しているので 0。PAK は休耕地を減らして収穫面積を増やしている
#   縦軸の範囲はパネルごとに決める
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d0 <- read.csv("../data/fig_area_capbind.csv", fileEncoding = "UTF-8-BOM")
d0 <- d0[d0$Scenario == "diff", ]
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
ccol  <- c(WHT = "#E69F00", RIC = "#56B4E9", CGR = "#009E73", OSD = "#8C7A00", SGC = "#0072B2", VFN = "#D55E00",
           OCR = "#CC79A7")
pan <- list(c("EGY", "NILE", "Egypt, Nile basin"), c("PAK", "SABA", "Pakistan, Indus basin (SABA)"))
years <- sort(unique(d0$Year)); years <- years[years >= 2020]

png("../output/fig_area_capbind.png", width = 3300, height = 1700, res = 300)
par(oma = c(0, 0, 1.6, 0))
layout(matrix(1:3, 1), widths = c(1, 1, 0.42))
par(mar = c(4, 4.5, 3, 0.5), mgp = c(2.6, 0.7, 0))
for (p in pan) {
  d <- d0[d0$Country == p[1] & d0$Basin == p[2], ]
  val <- function(v, cr, y) { x <- d$value[d$Variable == v & d$Crop == cr & d$Year == y]; if (length(x)) x else 0 }
  rng <- c(0, 0)
  for (y in years) { v <- sapply(crops, function(cr) val("AREA", cr, y)); rng <- range(rng, sum(v[v > 0]), sum(v[v < 0])) }
  rng <- rng * 1.1
  plot(NA, xlim = c(0.5, length(years) + 0.5), ylim = rng, xaxt = "n", xlab = "Year",
       ylab = "Difference from NoCC [1000 ha]", main = p[3], las = 1)
  axis(1, at = seq_along(years), labels = years)
  abline(h = 0, col = "grey40")
  for (i in seq_along(years)) {
    pos <- 0; neg <- 0
    for (cr in crops) {
      v <- val("AREA", cr, years[i])
      if (v > 0) { rect(i - 0.35, pos, i + 0.35, pos + v, col = ccol[[cr]], border = "white", lwd = 0.5); pos <- pos + v }
      if (v < 0) { rect(i - 0.35, neg + v, i + 0.35, neg, col = ccol[[cr]], border = "white", lwd = 0.5); neg <- neg + v }
    }
  }
  cro <- sapply(years, function(y) val("CRO", "-", y))
  lines(seq_along(years), cro, lwd = 2, lty = 2, col = "red")
  net <- sapply(years, function(y) val("AREA", "CRP", y))
  lines(seq_along(years), net, lwd = 1.5); points(seq_along(years), net, pch = 16)
  mtext(sprintf("2050: harvested %+.0f, cropland %+.0f", net[length(net)], cro[length(cro)]), side = 3, line = 0.1,
        cex = 0.7)
}
par(mar = c(4, 0, 3, 0)); plot.new()
legend("topleft", legend = c(crops, "Harvested area (net)", "Cropland"), col = c(ccol[crops], "black", "red"),
       pch = c(rep(15, 7), 16, NA), pt.cex = c(rep(2, 7), 1, NA), lty = c(rep(NA, 7), 1, 2),
       lwd = c(rep(NA, 7), 1.5, 2), bty = "n", cex = 1.0)
mtext("Basins where the cropland cap binds (AIM-ALPHA): RCP7.0 w/o O3 minus NoCC w/o O3", side = 3, line = 0.3,
      outer = TRUE, cex = 0.9, font = 2, adj = 0.02)
dev.off()
