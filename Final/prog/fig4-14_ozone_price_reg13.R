# fig4-14_ozone_price_reg13.R : 図4.14 オゾン濃度変化の考慮による生産者価格の変化率の差（2050 年、AgMIP 13 地域 × 作物 5 区分）（2026-12-08）
#   入力 : ../data/figO2_price_reg13.csv
#   値 : (RCP7.0_ozone / Baseline_ozone − 1) − (RCP7.0 / Baseline − 1) [%ポイント]
#        地域の生産者価格 = 国の pp をそのシナリオの生産量 qs で重み付けた平均
#   出力 : ../output/fig4-14_ozone_price_reg13.png（16 × 7 cm）
# 2026-12-08：作物の色を淡い色（CROP_COL）にし、棒に灰色の縁を付けた
source("00_common.R")
d <- read.csv(file.path(CSV, "figO2_price_reg13.csv"))
C5 <- c("WHT", "RIC", "CGR", "OSD", "SGC")
d$reg <- factor(d$reg, REG13, REG13_LAB[REG13]); d$crop <- factor(d$crop, C5)
p <- ggplot(d, aes(reg, diff, fill = crop)) + geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.25) +
  geom_col(position = position_dodge(width = 0.8), width = 0.75, colour = "grey35", linewidth = 0.15) +
  scale_fill_manual(values = CROP_COL[C5], labels = CROP7_LAB[C5], name = NULL) +
  labs(x = NULL, y = "Difference in producer price\nchange (% points)") + theme_rep(8) +
  theme(axis.text.x = element_text(angle = 40, hjust = 1), legend.position = "top")
save_fig(p, "fig4-14_ozone_price_reg13", 16, 7.5)
