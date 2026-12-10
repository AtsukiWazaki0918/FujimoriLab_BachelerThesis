# fig4-2_ts_region_crop.R : 図4.2・図4.3 地域別・作物別の生産者価格と収穫面積の推移（Baseline、RCP7.0、2015〜2050 年の 5 年ごと）（2026-12-08）
#   入力 : ../data/fig1b_ts_region.csv（AgMIP 13 地域、13 品目の合計）、../data/fig1c_ts_crop.csv（世界、作物 7 区分）（03_calc_ts_region_crop.py）
#   生産者価格は生産量で重み付けた平均（式(3.4)）、収穫面積は和
#   2026-12-08：左上に世界全体（World）・全作物（All crops）のパネルを加えた（fig1_ts_world.csv、図4.1 と同じ値）
#   上段 = 生産者価格、下段 = 収穫面積。各パネルの縦軸は自由
#   2026-12-08：Baseline は黒、RCP7.0 は指標ごとの色（VAR_COL：生産者価格 = 橙、収穫面積 = 青、生産量 = 紫、消費量 = 黄土）。点の形でもシナリオを区別
#   2026-12-08：地域別の図（図4.2）に生産量と消費量の段（3 段目、Mt）を加えた。生産量は実線、消費量は破線。作物別の図（図4.3）は生産者価格と収穫面積のまま
#   2026-12-08：地域別・作物別とも 4 段（外生収量、生産者価格、収穫面積、生産量と消費量）にした。地域別は 1 段 7 列
#   出力 : ../output/fig4-2_ts_region.png（16 × 20.5 cm）、../output/fig4-3_ts_crop.png（16 × 20.5 cm）
source("00_common.R")
CROP_SHORT <- c(WHT = "Wheat", RIC = "Rice", CGR = "Coarse grains", OSD = "Oilseeds", SGC = "Sugar crops",
                VFN = "Roots, pulses, nuts,\nvegetables & fruits", OCR = "Other crops")
block <- function(d, v, lev, lab, ylab, ncol) {
  x <- filter(d, Var == v) %>% mutate(value = ifelse(Var %in% c("AREA", "PROD", "CONS"), value / 1000, value),
                                      Unit = factor(Unit, lev, lab[lev]))
  ggplot(x, aes(Year, value, colour = Scenario, shape = Scenario)) +
    geom_line(linewidth = 0.35) + geom_point(size = 0.5) +
    facet_wrap(~Unit, ncol = ncol, scales = "free_y") + ts_scales(v) + scale_x_continuous(breaks = c(2015, 2030, 2050)) +
    labs(x = "Year", y = ylab) + theme_rep(7) + theme(panel.spacing = unit(4, "pt"))
}
# 生産量と消費量を同じパネルに描く（Baseline = 黒、RCP7.0 = 指標の色、線種 = 指標、点の形 = シナリオ）
block_pc <- function(d, lev, lab, ncol) {
  x <- filter(d, Var %in% c("PROD", "CONS")) %>%
    mutate(value = value / 1000, Unit = factor(Unit, lev, lab[lev]),
           k = factor(paste(Scenario, Var), c("Baseline PROD", "Baseline CONS", "RCP7.0 PROD", "RCP7.0 CONS")),
           Var = factor(Var, c("PROD", "CONS"), c("Production", "Consumption")))
  ggplot(x, aes(Year, value, colour = k, shape = Scenario, linetype = Var, group = k)) + geom_line(linewidth = 0.35) + geom_point(size = 0.5) +
    facet_wrap(~Unit, ncol = ncol, scales = "free_y") +
    scale_colour_manual(values = c("Baseline PROD" = "black", "Baseline CONS" = "black",
                                   "RCP7.0 PROD" = unname(VAR_COL[["PROD"]]), "RCP7.0 CONS" = unname(VAR_COL[["CONS"]])), guide = "none") +
    scale_shape_manual(values = SC_SHP, name = NULL) +
    scale_linetype_manual(values = c(Production = "solid", Consumption = "22"), name = NULL) +
    guides(shape = guide_legend(override.aes = list(colour = c("black", "grey50"), linetype = "solid")),
           linetype = guide_legend(override.aes = list(shape = NA, colour = "grey30"))) +
    scale_x_continuous(breaks = c(2015, 2030, 2050)) +
    labs(x = "Year", y = "Production and consumption (Mt)") + theme_rep(7) + theme(panel.spacing = unit(4, "pt"))
}
W <- read.csv(file.path(CSV, "fig1_ts_world.csv")) %>% filter(Var %in% c("YEXO", "PRICE", "AREA", "PROD", "CONS"))   # 世界全体・全作物（図4.1 と同じ値）
# 2026-12-08：並べ方を変更。行 = 地域・作物区分、列 = 指標（外生収量、生産者価格、収穫面積、生産量と消費量）
#   作物別は 8 行 × 4 列。地域別は 14 地域を 2 組（7 地域ずつ）に分け、7 行 × 8 列（左 4 列 = 前半、右 4 列 = 後半）
IND <- c(YEXO = "Exogenous yield\n(t/ha)", PRICE = "Producer price\n(USD/t)", AREA = "Harvested area\n(Mha)", PC = "Production & \nconsumption (Mt)")
cell <- function(d, u, v, ulab, top, left, bottom, bs) {
  if (v == "PC") {
    x <- filter(d, Unit == u, Var %in% c("PROD", "CONS")) %>%
      mutate(value = value / 1000, k = factor(paste(Scenario, Var), c("Baseline PROD", "Baseline CONS", "RCP7.0 PROD", "RCP7.0 CONS")),
             Var = factor(Var, c("PROD", "CONS"), c("Production", "Consumption")))
    g <- ggplot(x, aes(Year, value, colour = k, shape = Scenario, linetype = Var, group = k)) +
      geom_line(linewidth = 0.3) + geom_point(size = 0.35) +
      scale_colour_manual(values = c("Baseline PROD" = "black", "Baseline CONS" = "black",
                                     "RCP7.0 PROD" = unname(VAR_COL[["PROD"]]), "RCP7.0 CONS" = unname(VAR_COL[["CONS"]])), guide = "none") +
      scale_shape_manual(values = SC_SHP, name = NULL) +
      scale_linetype_manual(values = c(Production = "solid", Consumption = "22"), name = NULL) +
      guides(shape = guide_legend(override.aes = list(colour = c("black", "grey50"), linetype = "solid")),
             linetype = guide_legend(override.aes = list(shape = NA, colour = "grey30")))
  } else {
    x <- filter(d, Unit == u, Var == v) %>% mutate(value = ifelse(Var == "AREA", value / 1000, value))
    g <- ggplot(x, aes(Year, value, colour = Scenario, shape = Scenario)) + geom_line(linewidth = 0.3) + geom_point(size = 0.35) + ts_scales(v)
  }
  g + scale_x_continuous(breaks = c(2015, 2030, 2050), labels = if (bottom) waiver() else NULL) +
    labs(x = NULL, y = if (left) ulab else NULL, title = if (top) IND[[v]] else NULL) + theme_rep(bs) +
    theme(plot.title = element_text(size = bs, hjust = 0.5, face = "plain"), axis.title.y = element_text(size = bs),
          plot.margin = margin(1, 2, 1, 1))
}
make <- function(f, units, lab, groups, name, w, h, bs) {
  d <- bind_rows(read.csv(file.path(CSV, f)), W %>% mutate(Unit = units[1]) %>% select(Var, Unit, Scenario, Year, value))
  per <- ceiling(length(units) / groups); ps <- list()
  for (r in seq_len(per)) for (gi in seq_len(groups)) {
    k <- (gi - 1) * per + r
    for (v in names(IND)) {
      if (k > length(units)) { ps[[length(ps) + 1]] <- plot_spacer(); next }
      last <- (r == per) || ((gi - 1) * per + r + 1 > length(units))
      ps[[length(ps) + 1]] <- cell(d, units[k], v, lab[[units[k]]], r == 1, v == "YEXO", last, bs)
    }
  }
  p <- wrap_plots(ps, ncol = 4 * groups, guides = "collect") & theme(legend.position = "bottom")
  save_fig(p, name, w, h)
}
REG_SHORT <- REG13_LAB; REG_SHORT["MEN"] <- "Middle East &\nN. Africa"; REG_SHORT["ANZ"] <- "Australia &\nNew Zealand"; REG_SHORT["SSA"] <- "Sub-Saharan\nAfrica"; REG_SHORT["FSU"] <- "Former\nSoviet Union"; REG_SHORT["OSA"] <- "Other\nAmericas"; REG_SHORT["SEA"] <- "Southeast\nAsia"
make("fig1b_ts_region.csv", c("World", REG13), c(World = "World", REG_SHORT), 2, "fig4-2_ts_region", 16, 20.5, 5.5)
make("fig1c_ts_crop.csv", c("CRP", CROP7), c(CRP = "All crops", CROP_SHORT), 1, "fig4-3_ts_crop", 16, 20.5, 7)
