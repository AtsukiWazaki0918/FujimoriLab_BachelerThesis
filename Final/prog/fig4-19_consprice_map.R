# fig4-19_consprice_map.R : 図4.19 気候変動による国別の消費量の変化率と生産者価格の変化率の比（2050 年、RCP7.0 の Baseline に対する変化率）（2026-12-09）
#   入力 : ../data/fig19_consprice_cty.csv（07_calc_selfsuff_consprice.py）
#   比 = 消費量の変化率 / 生産者価格の変化率。生産者価格の変化率の絶対値が 0.5% 未満の国は灰色
#   区切り : ±0.1, 0.2, 0.5, 1, 2 [-]（赤 = 負：価格と逆向きに消費量が変化、青 = 正）
#   出力 : ../output/fig4-19_consprice_map.png（16 × 18.5 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig19_consprice_cty.csv"))
b <- c(0.1, 0.2, 0.5, 1, 2)
lev <- c(make_lab(b), "No data / |price change| < 0.5%")
pal <- setNames(c(PAL12, "grey85"), lev)
one <- function(k) {
  m <- left_join(SHP, filter(d, crop == k), by = c("ISO_A3" = "cty"))
  cl <- as.character(classify(m$ratio, b)); cl[cl == "No data"] <- lev[length(lev)]
  m$cls <- factor(cl, levels = lev)
  ggplot(m) + geom_sf(aes(fill = cls), colour = "grey50", linewidth = 0.02) +
    scale_fill_manual(values = pal, drop = FALSE,
                      name = "Change in consumption /\nchange in producer price (-)") +
    coord_sf(xlim = BB[c("xmin", "xmax")], ylim = BB[c("ymin", "ymax")], expand = FALSE, datum = NA) +
    labs(title = CROP7_LAB[[k]]) + theme_map(8)
}
p <- wrap_plots(c(lapply(CROP7, one), list(guide_area())), ncol = 2) + plot_layout(guides = "collect")
save_fig(p, "fig4-19_consprice_map", 16, 18.5)
