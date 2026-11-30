# fig_area_region.R : 13 地域それぞれの作物区分別の収穫面積の差（RCP7.0 − NoCC、灌漑 + 天水）を、年ごとの積み上げ棒で描く
#   入力 : ../data/fig_area_region.csv（fig_area_region_calc.py の出力）
#   出力 : ../output/area_region/fig_area_region_<地域>.png（13 枚）
#   描き方は fig_area_IND_total.R と同じ（棒 = 作物区分の差、正は上へ・負は下へ積む。黒の点と線 = CRP の差）
#   縦軸の範囲は地域ごとに決める（地域によって面積の大きさが違うため）
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d0 <- read.csv("../data/fig_area_region.csv", fileEncoding = "UTF-8-BOM")
d0 <- d0[d0$Scenario == "diff" & d0$Water == "Total", ]
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
ccol  <- c(WHT = "#E69F00", RIC = "#56B4E9", CGR = "#009E73", OSD = "#8C7A00", SGC = "#0072B2", VFN = "#D55E00",
           OCR = "#CC79A7")
rname <- c(CAN = "Canada", USA = "United States", BRA = "Brazil", OSA = "Other South America", FSU = "Former Soviet Union",
           EUR = "Europe", MEN = "Middle East and North Africa", SSA = "Sub-Saharan Africa", CHN = "China", IND = "India",
           SEA = "Southeast Asia", OAS = "Other Asia", ANZ = "Australia and New Zealand")
years <- sort(unique(d0$Year)); years <- years[years >= 2020]
dir.create("../output/area_region", showWarnings = FALSE)

for (r in names(rname)) {
  d <- d0[d0$Region == r, ]
  val <- function(cr, y) { v <- d$area[d$Crop == cr & d$Year == y]; if (length(v)) v else 0 }
  rng <- c(0, 0)
  for (y in years) { v <- sapply(crops, function(cr) val(cr, y)); rng <- range(rng, sum(v[v > 0]), sum(v[v < 0])) }
  rng <- rng * 1.08
  png(sprintf("../output/area_region/fig_area_region_%s.png", r), width = 2400, height = 1800, res = 300)
  par(oma = c(0, 0, 1.6, 0))
  layout(matrix(1:2, 1), widths = c(1, 0.38))
  par(mar = c(4, 4.5, 3, 0.5), mgp = c(2.6, 0.7, 0))
  plot(NA, xlim = c(0.5, length(years) + 0.5), ylim = rng, xaxt = "n", xlab = "Year",
       ylab = "Difference from NoCC [1000 ha]", main = "Harvested area (irrigated + rainfed)", las = 1)
  axis(1, at = seq_along(years), labels = years)
  abline(h = 0, col = "grey40")
  for (i in seq_along(years)) {
    pos <- 0; neg <- 0
    for (cr in crops) {
      v <- val(cr, years[i])
      if (v > 0) { rect(i - 0.35, pos, i + 0.35, pos + v, col = ccol[[cr]], border = "white", lwd = 0.5); pos <- pos + v }
      if (v < 0) { rect(i - 0.35, neg + v, i + 0.35, neg, col = ccol[[cr]], border = "white", lwd = 0.5); neg <- neg + v }
    }
  }
  net <- sapply(years, function(y) val("CRP", y))
  lines(seq_along(years), net, lwd = 1.5); points(seq_along(years), net, pch = 16)
  mtext(sprintf("2050 net: %+.0f", net[length(net)]), side = 3, line = 0.1, cex = 0.7)
  par(mar = c(4, 0, 3, 0)); plot.new()
  legend("topleft", legend = c(crops, "CRP (net)"), col = c(ccol[crops], "black"), pch = c(rep(15, 7), 16),
         pt.cex = c(rep(2, 7), 1), lty = c(rep(NA, 7), 1), lwd = c(rep(NA, 7), 1.5), bty = "n", cex = 1.0)
  mtext(sprintf("%s: %s (AIM-ALPHA): RCP7.0 w/o O3 minus NoCC w/o O3", r, rname[[r]]), side = 3, line = 0.3,
        outer = TRUE, cex = 0.9, font = 2, adj = 0.02)
  dev.off()
}
