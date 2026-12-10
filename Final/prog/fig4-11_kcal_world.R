# fig4-11_kcal_world.R : 図4.13 気候変動による作物由来の一人当たりカロリー摂取量の変化量（作物 7 区分の積み上げ、世界全体と AgMIP 13 地域、2015〜2050 年）
#   2026-12-08 変更：RCP7.0 の総量の積み上げから、一人当たりの RCP7.0 − Baseline の差の積み上げにした
#   2026-12-09 変更：地域別のパネルを追加（縦軸は全パネル共通）
#   入力 : ../data/fig3_kcal_world_pc.csv、../data/fig3_kcal_reg_pc.csv（00_calc_all.py。一人当たり = カロリー摂取量の和 / 人口 / 365 [kcal/人/日]、
#          人口 = カロリーが出力されている国の cal_load × 10^6 / calPc_load の和、年ごと、Baseline）
#   棒 = 作物区分別の差（正は 0 より上、負は 0 より下に積み上げ）、点 = 全作物合計の差
#   出力 : ../output/fig4-11_kcal_world.png（16 × 14 cm）
source("00_common.R")
REG_SHORT <- REG13_LAB; REG_SHORT["MEN"] <- "Middle East &\nN. Africa"; REG_SHORT["FSU"] <- "Former\nSoviet Union"
REG_SHORT["SSA"] <- "Sub-Saharan\nAfrica"; REG_SHORT["ANZ"] <- "Australia &\nNew Zealand"; REG_SHORT["OSA"] <- "Other\nAmericas"; REG_SHORT["SEA"] <- "Southeast\nAsia"
w <- read.csv(file.path(CSV, "fig3_kcal_world_pc.csv")) %>% mutate(reg = "World")
r <- read.csv(file.path(CSV, "fig3_kcal_reg_pc.csv"))
d <- bind_rows(w, r) %>% tidyr::pivot_wider(names_from = Scenario, values_from = value) %>%
  mutate(D = `RCP7.0` - Baseline, D = ifelse(is.na(D), 0, D))
lev <- c("World", REG13); lab <- c(World = "World", REG_SHORT)
d$reg <- factor(d$reg, lev, lab[lev]); d$crop <- factor(d$crop, levels = rev(CROP7))
tot <- d %>% group_by(reg, Year) %>% summarise(D = sum(D), .groups = "drop")
p <- ggplot(d, aes(Year, D)) +
  geom_col(aes(fill = crop), width = 3.5, colour = "grey35", linewidth = 0.1) +
  geom_hline(yintercept = 0, colour = "grey30", linewidth = 0.25) +
  geom_point(data = tot, aes(shape = "Total"), size = 1, fill = "white", stroke = 0.45) +
  facet_wrap(~reg, ncol = 5) +
  scale_fill_manual(values = CROP_COL, labels = CROP7_LAB, name = NULL, breaks = CROP7) +
  scale_shape_manual(values = 21, name = NULL) +
  scale_x_continuous(breaks = c(2015, 2030, 2050)) +
  labs(x = "Year", y = "Difference in calorie intake from crops (RCP7.0 - Baseline, kcal/person/day)") +
  theme_rep(7) + theme(legend.position = "bottom", panel.spacing = unit(4, "pt")) +
  guides(fill = guide_legend(order = 1, nrow = 2), shape = guide_legend(order = 2))
save_fig(p, "fig4-11_kcal_world", 16, 14)
