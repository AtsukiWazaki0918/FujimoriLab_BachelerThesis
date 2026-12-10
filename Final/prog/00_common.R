# =============================================================================
# 00_common.R : 最終報告 第4章の図の共通設定（すべての図スクリプトの冒頭で source する。2026-12-08）
#   中間報告（Interim/prog/00_common.R）と同じ体裁：枠なし・背景白・図内タイトルなし・軸に名前と単位・
#   Times 系フォント・英語のラベル。本文幅 16 cm の実寸で出力する（R のポイント数 = Word のポイント数）。
#   作業ディレクトリを Final/prog/ にして実行する。数値は ../data（00_calc_all.py の出力）、図は ../output。
# =============================================================================
for (p in c("dplyr", "tidyr", "ggplot2", "scales", "sf", "patchwork"))
  suppressPackageStartupMessages(library(p, character.only = TRUE))
sf_use_s2(FALSE)
args <- commandArgs(trailingOnly = FALSE); .f <- sub("--file=", "", args[grep("--file=", args)])
if (length(.f)) setwd(dirname(normalizePath(.f)))
CSV <- "../data"; FIGDIR <- "../output"; DEF <- "../define"
dir.create(FIGDIR, showWarnings = FALSE)

# --- フォント（Windows では Times New Roman が選ばれる）-----------------------
pick_font <- function() {
  cand <- c("Times New Roman", "TeX Gyre Termes", "Liberation Serif", "serif")
  fams <- tryCatch(unique(systemfonts::system_fonts()$family), error = function(e) NULL)
  if (is.null(fams)) return("serif")
  hit <- cand[cand %in% fams]; if (length(hit)) hit[1] else "serif"
}
FONT <- pick_font()

theme_rep <- function(base_size = 8) {
  theme_bw(base_size = base_size, base_family = FONT) +
    theme(panel.border = element_blank(), panel.background = element_blank(),
          plot.background = element_blank(), panel.grid = element_blank(),
          axis.line = element_line(colour = "black", linewidth = 0.3),
          axis.ticks = element_line(colour = "black", linewidth = 0.3),
          strip.background = element_blank(),
          strip.text = element_text(size = base_size, colour = "black"),
          axis.text = element_text(colour = "black", size = base_size - 1),
          axis.title = element_text(colour = "black", size = base_size),
          legend.title = element_text(size = base_size), legend.text = element_text(size = base_size - 1),
          legend.key.size = unit(base_size * 1.2, "pt"), legend.background = element_blank())
}
theme_map <- function(base_size = 8) {
  theme_void(base_size = base_size, base_family = FONT) +
    theme(plot.title = element_text(size = base_size, hjust = 0.5, margin = margin(b = 2)),
          legend.title = element_text(size = base_size), legend.text = element_text(size = base_size - 1),
          legend.key.size = unit(base_size * 1.1, "pt"))
}
save_fig <- function(p, name, w_cm, h_cm) {
  ggsave(file.path(FIGDIR, paste0(name, ".png")), p, width = w_cm / 2.54, height = h_cm / 2.54,
         dpi = 600, bg = "white")
  message("saved: ", name, " (", w_cm, " x ", h_cm, " cm)")
}

# --- 地域・作物 ---------------------------------------------------------------
REG13 <- c("USA", "CAN", "BRA", "OSA", "EUR", "FSU", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ")
REG13_LAB <- c(USA = "USA", CAN = "Canada", BRA = "Brazil", OSA = "Other Americas", EUR = "Europe",
               FSU = "Former Soviet Union", MEN = "Middle East & N. Africa", SSA = "Sub-Saharan Africa",
               CHN = "China", IND = "India", SEA = "Southeast Asia", OAS = "Other Asia",
               ANZ = "Australia & New Zealand")
CROP7 <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
CROP7_LAB <- c(WHT = "Wheat", RIC = "Rice", CGR = "Coarse grains", OSD = "Oilseeds", SGC = "Sugar crops",
               VFN = "Roots, pulses, nuts, vegetables & fruits", OCR = "Other crops (stimulants & spices)")
CROP_COL <- c(WHT = "#E5C494", RIC = "#B3CDE3", CGR = "#CCEBC5", OSD = "#FFED6F", SGC = "#FBB4AE",
              VFN = "#DECBE4", OCR = "#BC9B7A")   # 2026-12-08：指標の色（VAR_COL、濃い色）と区別するため、作物は淡い色にした
SC_COL <- c(Baseline = "black", "RCP7.0" = "#D6604D")

# --- 地図（赤 = 減少、青 = 増加。12/2 の図と同じ色）----------------------------
PAL12 <- c("#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7", "#FFF5F0",
           "#F0F5FF", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061")
make_lab <- function(b) {  # b = 正の側の区切り（例 c(1,2,5,10,20)）
  f <- function(x) format(x, trim = TRUE, drop0trailing = TRUE)
  n <- c(paste0("< -", f(rev(b))[1]),
         paste0("-", f(rev(b)[-length(b)]), " to -", f(rev(b)[-1])), paste0("-", f(b[1]), " to 0"),
         paste0("0 to ", f(b[1])), paste0(f(b[-length(b)]), " to ", f(b[-1])), paste0("> ", f(b[length(b)])))
  n
}
classify <- function(x, b) {
  brk <- c(-Inf, -rev(b), 0, b, Inf)
  v <- make_lab(b)[cut(x, brk, labels = FALSE, right = FALSE)]
  v[is.na(v)] <- "No data"
  factor(v, levels = c(make_lab(b), "No data"))
}
BB <- c(xmin = -170, xmax = 180, ymin = -58, ymax = 80)
SHP <- st_read(file.path(DEF, "Basin_Boundary", "Basin_Boundary", "Basin_Boundary.shp"), quiet = TRUE)
SHP <- suppressWarnings(st_simplify(SHP, dTolerance = 0.05, preserveTopology = TRUE))
map_panel <- function(df, value, b, title = NULL, legend_title = "Change (%)") {
  m <- left_join(SHP, df, by = c("ISO_A3" = "cty", "Basin" = "bas"))
  m$cls <- classify(m[[value]], b)
  pal <- setNames(c(PAL12, "grey85"), c(make_lab(b), "No data"))
  ggplot(m) + geom_sf(aes(fill = cls), colour = "grey50", linewidth = 0.03) +
    scale_fill_manual(values = pal, drop = FALSE,
                      name = legend_title) +
    coord_sf(xlim = BB[c("xmin", "xmax")], ylim = BB[c("ymin", "ymax")], expand = FALSE, datum = NA) +
    labs(title = title) + theme_map()
}

# ---- 年次推移の図（図4.1〜4.3）：色 = 指標、線種・点の形 = シナリオ（2026-12-08）
VAR_COL <- c(YEXO = "#009E73", PRICE = "#D55E00", AREA = "#0072B2", PROD = "#7B3294", CONS = "#B8860B",
             YTOT = "#1B5E20", TRSH = "#CC79A7")   # 2026-12-08：最終収量（濃い緑）と純輸入量（桃）を追加。4.1.2 以降の図にも同じ色を使う
SC_LT  <- c(Baseline = "solid", "RCP7.0" = "22")
SC_SHP <- c(Baseline = 16, "RCP7.0" = 2)
# 年次推移の図（図4.1〜4.3）：Baseline は黒、RCP7.0 は指標ごとの色（VAR_COL）。シナリオは点の形でも区別（Baseline = ●、RCP7.0 = △）（2026-12-08）
ts_scales <- function(v) list(
  scale_colour_manual(values = c(Baseline = "black", "RCP7.0" = unname(VAR_COL[[v]])), guide = "none"),
  scale_shape_manual(values = SC_SHP, name = NULL),
  guides(shape = guide_legend(override.aes = list(colour = c("black", "grey50"), linetype = "solid"))))
sc_scales <- function() list(
  scale_linetype_manual(values = SC_LT, name = NULL), scale_shape_manual(values = SC_SHP, name = NULL),
  guides(linetype = guide_legend(override.aes = list(colour = "grey25")), shape = guide_legend(override.aes = list(colour = "grey25"))))
