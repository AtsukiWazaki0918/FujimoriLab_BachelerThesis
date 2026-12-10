# fig4-13_ozone_yexo_map.R : 図4.13 オゾン濃度変化の考慮の有無による外生収量の変化率（2050 年、作物 5 区分 × 流域）（2026-12-08）
#   入力 : ../data/figO1_yexo_basin.csv（00_calc_all.py）
#   値 : (RCP7.0_ozone / Baseline_ozone − 1) − (RCP7.0 / Baseline − 1) [%ポイント]（区切り ±0.1, 0.5, 1, 2, 5）
#        2026-12-08：差の列だけを残した（作物 5 区分を 3 行 × 2 列に並べ、右下に凡例）
#   VFN・OCR はオゾンの収量損失関数が無いため差が 0 で、描かない
#   出力 : ../output/fig4-13_ozone_yexo_map.png（16 × 12 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "figO1_yexo_basin.csv"))
C5 <- c("WHT", "RIC", "CGR", "OSD", "SGC")
ps <- lapply(C5, function(cr)
  map_panel(filter(d, crop == cr), "diff", c(0.1, 0.5, 1, 2, 5), title = CROP7_LAB[[cr]],
            legend_title = "Difference in exogenous\nyield change (% points)"))
p <- wrap_plots(c(ps, list(guide_area())), ncol = 2, guides = "collect") &
  guides(fill = guide_legend(ncol = 2))
save_fig(p, "fig4-13_ozone_yexo_map", 16, 12)
