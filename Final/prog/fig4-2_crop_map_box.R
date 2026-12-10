# fig4-2_crop_map_box.R : 図4.2〜4.8 作物 7 区分ごとの気候変動影響（2050 年、RCP7.0 / Baseline − 1）（2026-12-08）
#   入力 : ../data/fig2_crop_basin_country.csv（00_calc_all.py）
#   上段 : 外生収量の変化率を国 × 流域（400 単位）の地図に塗る。区切り ±1, 2, 5, 10, 20 [%]、赤 = 減少、青 = 増加
#   下段 : 5 指標の箱ひげ図（AgMIP 13 地域ごと、重みなし）。収穫面積・生産量は流域の値、生産者価格・消費量・
#          純輸入量は国の値（国の値しか無いため国を 1 点とする）。純輸入量は基準の生産量に対する %ポイント
#          箱 = 四分位範囲、ひげ = 1.5 × 四分位範囲、点 = 各流域・各国。横軸は全点の 2〜98% 点の範囲で切る
#   甘味資源作物（SGC）は砂糖に加工されて加工品として貿易されるため、純輸入量の箱ひげ図を描かない（2026-12-08）
#   2026-12-08：箱ひげ図は黒のまま、裏の点を指標ごとの色（VAR_COL、図4.1〜4.3 と同じ）の薄い色にした
#   出力 : ../output/fig4-2_crop_<作物>.png（16 × 14 cm、7 枚）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig2_crop_basin_country.csv"))
d$Region <- factor(d$Region, levels = rev(REG13), labels = REG13_LAB[rev(REG13)])
BOXV <- c(PRICE = "Producer price (%)", AREA = "Harvested area (%)", PROD = "Production (%)",
          CONS = "Consumption (%)", TRSH = "Net imports (% points)")
for (cr in CROP7) {
  x <- filter(d, crop == cr)
  pm <- map_panel(filter(x, Var == "YEXO"), "value", c(1, 2, 5, 10, 20),
                  legend_title = "Exogenous yield\nchange (%)") +
    guides(fill = guide_legend(ncol = 1))
  vv <- if (cr == "SGC") setdiff(names(BOXV), "TRSH") else names(BOXV)   # 甘味資源作物は砂糖に加工されて加工品として貿易されるため、一次作物の純輸入量は全ての国で 0。図に示さない
  bx <- lapply(seq_along(vv), function(i) {
    v <- vv[i]; y <- filter(x, Var == v)
    lim <- quantile(y$value, c(0.02, 0.98), na.rm = TRUE); lim <- range(c(lim, 0)) + c(-1, 1) * 0.05 * diff(range(c(lim, 0)))
    p <- ggplot(y, aes(value, Region)) +
      geom_vline(xintercept = 0, colour = "grey60", linewidth = 0.25) +
      geom_jitter(height = 0.15, width = 0, size = 0.2, colour = VAR_COL[[v]], alpha = 0.25) +
      geom_boxplot(outlier.shape = NA, fill = NA, linewidth = 0.25, width = 0.6) +
      coord_cartesian(xlim = lim) + scale_y_discrete(drop = FALSE) +
      labs(x = BOXV[[v]], y = NULL) + theme_rep(7)
    if (i > 1) p <- p + theme(axis.text.y = element_blank())
    p
  })
  p <- pm / wrap_plots(c(bx, if (length(bx) < 5) list(plot_spacer()) else NULL), nrow = 1) + plot_layout(heights = c(0.75, 1))
  save_fig(p, paste0("fig4-2_crop_", cr), 16, 14)
}
