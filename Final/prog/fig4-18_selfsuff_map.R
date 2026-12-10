# fig4-18_selfsuff_map.R : 図4.18 気候変動による国別のカロリー自給率の変化（2050 年、RCP7.0 − Baseline、%ポイント）（2026-12-09）
#   入力 : ../data/fig18_selfsuff_cty.csv（07_calc_selfsuff_consprice.py）
#   パネル : 作物合計（甘味資源作物を除く 12 品目）と作物 6 区分（甘味資源作物は一次作物として貿易されないため除く）
#   区切り : ±1, 2, 5, 10, 20 [%ポイント]（赤 = 自給率の低下、青 = 上昇）
#   出力 : ../output/fig4-18_selfsuff_map.png（16 × 18.5 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig18_selfsuff_cty.csv"))
b <- c(1, 2, 5, 10, 20)
PAN <- c(TOT = "All crops (excl. sugar crops)", CROP7_LAB[c("WHT", "RIC", "CGR", "OSD", "VFN", "OCR")])
pal <- setNames(c(PAL12, "grey85"), c(make_lab(b), "No data"))
one <- function(k) {
  m <- left_join(SHP, filter(d, crop == k), by = c("ISO_A3" = "cty")); m$cls <- classify(m$dSS, b)
  ggplot(m) + geom_sf(aes(fill = cls), colour = "grey50", linewidth = 0.02) +
    scale_fill_manual(values = pal, drop = FALSE, name = "Change in calorie\nself-sufficiency\n(percentage points)") +
    coord_sf(xlim = BB[c("xmin", "xmax")], ylim = BB[c("ymin", "ymax")], expand = FALSE, datum = NA) +
    labs(title = PAN[[k]]) + theme_map(8)
}
p <- wrap_plots(c(lapply(names(PAN), one), list(guide_area())), ncol = 2) + plot_layout(guides = "collect")
save_fig(p, "fig4-18_selfsuff_map", 16, 18.5)
