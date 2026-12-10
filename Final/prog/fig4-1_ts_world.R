# fig4-1_ts_world.R : 図4.1 世界の 5 指標（外生収量・生産者価格・収穫面積・生産量・消費量）の推移（2026-12-08）
#   入力 : ../data/fig1_ts_world.csv（00_calc_all.py）。13 品目（作物 7 区分）の合計、2015〜2050 年の 5 年ごと
#          （GDX の出力は 5 年ごとなので 1 年ごとの線は描けない）
#   外生収量は 2015 年・Baseline の収穫面積で、生産者価格はその年・そのシナリオの生産量で重み付けた平均
#   2026-12-08：Baseline は黒、RCP7.0 は指標ごとの色（VAR_COL）。シナリオは点の形でも区別（Baseline = ●、RCP7.0 = △）
#   出力 : ../output/fig4-1_ts_world.png（5 面を横に並べる、16 × 5.5 cm）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig1_ts_world.csv"))
VAR <- c(YEXO = "Exogenous yield (t/ha)", PRICE = "Producer price (USD/t)", AREA = "Harvested area (Mha)",
         PROD = "Production (Mt)", CONS = "Consumption (Mt)")
d <- d %>% mutate(value = ifelse(Var %in% c("AREA", "PROD", "CONS"), value / 1000, value))
ps <- lapply(names(VAR), function(v) {
  ggplot(filter(d, Var == v), aes(Year, value, colour = Scenario, shape = Scenario)) +
    geom_line(linewidth = 0.4) + geom_point(size = 0.7) + ts_scales(v) +
    scale_x_continuous(breaks = c(2015, 2030, 2050)) +
    labs(x = "Year", y = VAR[[v]]) + theme_rep(7)
})
p <- wrap_plots(ps, nrow = 1, guides = "collect") & theme(legend.position = "bottom")
save_fig(p, "fig4-1_ts_world", 16, 5.5)
