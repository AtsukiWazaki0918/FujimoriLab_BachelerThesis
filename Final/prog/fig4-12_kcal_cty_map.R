# fig4-12_kcal_cty_map.R : 図4.14 気候変動による国別の一人当たりカロリー摂取量（作物由来）の変化量（2050 年、RCP7.0 − Baseline）
#   2026-12-08 変更：変化率 [%] から変化量 [kcal/人/日] にした（図4.13 にそろえる）
#   入力 : ../data/fig4_kcal_cty.csv（calPc_load の 13 品目の和。pct = 変化率 [%]、kcal_ref_day = Baseline の値 [kcal/人/日]）
#   変化量 = kcal_ref_day × pct / 100 = RCP7.0 − Baseline [kcal/人/日]
#   区切り : ±2, 5, 10, 20, 40 [kcal/人/日]
#   出力 : ../output/fig4-12_kcal_cty_map.png（16 × 7.5 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig4_kcal_cty.csv")) %>% mutate(dk = kcal_ref_day * pct / 100)
b <- c(2, 5, 10, 20, 40)
m <- left_join(SHP, d, by = c("ISO_A3" = "cty")); m$cls <- classify(m$dk, b)
p <- ggplot(m) + geom_sf(aes(fill = cls), colour = "grey50", linewidth = 0.03) +
  scale_fill_manual(values = setNames(c(PAL12, "grey85"), c(make_lab(b), "No data")), drop = FALSE,
                    name = "Change\n(kcal/person/day)") +
  coord_sf(xlim = BB[c("xmin", "xmax")], ylim = BB[c("ymin", "ymax")], expand = FALSE, datum = NA) +
  theme_map(8)
save_fig(p, "fig4-12_kcal_cty_map", 16, 7.5)
