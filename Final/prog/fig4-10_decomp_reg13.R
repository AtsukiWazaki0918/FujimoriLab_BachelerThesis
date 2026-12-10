# fig4-10_decomp_reg13.R : 図4.10 生産量変化の要因分解（藤武さんの中間報告の図4d と同じ形、AgMIP 13 地域と世界）（2026-12-08）
#   入力 : ../data/fig6_decomp_reg13.csv（2050 年、RCP7.0 − Baseline、小麦・米・粗粒穀物・油糧種子の重量の合計）
#   左 : 生産量の変化 = 最終収量の寄与 + 収穫面積の寄与（LMDI、Baseline の生産量に対する %、× = 生産量の変化）
#   右 : 消費量の変化 = 生産量の変化 + 純輸入量の変化（Baseline の消費量に対する %、○ = 消費量の変化）
#   2026-12-08：棒の色を指標ごとの色（VAR_COL）にした。生産量の変化は白抜きの ×（黒い縁）、消費量の変化は白抜きの ○
#   出力 : ../output/fig4-10_decomp_reg13.png（16 × 9 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig6_decomp_reg13.csv"))
lv <- rev(c("World", REG13)); lab <- c(World = "World", REG13_LAB)[lv]
d$Region <- factor(d$Region, levels = lv, labels = lab)
L <- bind_rows(
  d %>% transmute(Region, side = "Supply side: production", comp = "Final yield", v = Y_contrib),
  d %>% transmute(Region, side = "Supply side: production", comp = "Harvested area", v = A_contrib),
  d %>% transmute(Region, side = "Demand side: consumption", comp = "Production", v = P_contrib_D),
  d %>% transmute(Region, side = "Demand side: consumption", comp = "Net imports", v = M_contrib_D))
T <- bind_rows(d %>% transmute(Region, side = "Supply side: production", tot = dP_pct, what = "Production"),
               d %>% transmute(Region, side = "Demand side: consumption", tot = dD_pct, what = "Consumption"))
lev <- c("Supply side: production", "Demand side: consumption")
L$side <- factor(L$side, lev); T$side <- factor(T$side, lev)
L$comp <- factor(L$comp, c("Final yield", "Harvested area", "Production", "Net imports"))
p <- ggplot(L, aes(v, Region)) + geom_vline(xintercept = 0, colour = "grey40", linewidth = 0.25) +
  geom_col(aes(fill = comp), width = 0.65) +
  geom_point(data = filter(T, what == "Production"), aes(tot, Region), shape = 4, size = 1.8, stroke = 1.5, colour = "black") +   # 白抜きの × の縁
  geom_point(data = T, aes(tot, Region, shape = what, colour = what), size = 1.8, stroke = 0.7, fill = "white") +
  scale_colour_manual(values = c(Production = "white", Consumption = "black"), guide = "none") +
  scale_fill_manual(values = c("Final yield" = unname(VAR_COL[["YTOT"]]), "Harvested area" = unname(VAR_COL[["AREA"]]),
                               "Production" = unname(VAR_COL[["PROD"]]), "Net imports" = unname(VAR_COL[["TRSH"]])), name = "Contribution") +
  scale_shape_manual(values = c(Production = 4, Consumption = 21), name = "Total change") +
  guides(shape = guide_legend(override.aes = list(colour = "black", stroke = 0.7))) +
  facet_wrap(~side, nrow = 1, scales = "free_x") +
  labs(x = "Change relative to Baseline (%)", y = NULL) + theme_rep(8) +
  theme(legend.position = "bottom", legend.box = "vertical", legend.margin = margin(0, 0, 0, 0))
save_fig(p, "fig4-10_decomp_reg13", 16, 10)
