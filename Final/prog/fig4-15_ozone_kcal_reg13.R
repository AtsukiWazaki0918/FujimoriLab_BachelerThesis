# fig4-15_ozone_kcal_reg13.R : 図4.17 地表オゾン濃度の変化を考慮した場合と考慮しない場合の、気候変動による一人当たりカロリー摂取量（作物由来）の
#   変化量の差（2050 年、AgMIP 13 地域）（2026-12-08：変化率の差から変化量の差 [kcal/人/日] に変更）
#   入力 : ../data/figO3_kcal_reg13.csv（00_calc_all.py）
#   値 : D = (RCP7.0_ozone − Baseline_ozone) − (RCP7.0 − Baseline) [kcal/人/日]（式(4.9)）
#        一人当たり = 地域の作物由来カロリー摂取量の合計 / 地域の人口 / 365
#   2026-12-08：棒の色を消費量の色（VAR_COL）にした
#   出力 : ../output/fig4-15_ozone_kcal_reg13.png（12 × 6.5 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "figO3_kcal_reg13.csv"))
d$reg <- factor(d$reg, REG13, REG13_LAB[REG13])
p <- ggplot(d, aes(reg, D)) + geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.25) +
  geom_col(width = 0.6, fill = VAR_COL[["CONS"]]) +
  labs(x = NULL, y = "Difference in calorie intake\nchange (kcal/person/day)") + theme_rep(8) +
  theme(axis.text.x = element_text(angle = 40, hjust = 1))
save_fig(p, "fig4-15_ozone_kcal_reg13", 12, 6.5)
