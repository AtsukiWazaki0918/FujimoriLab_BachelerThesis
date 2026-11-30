# tab_response_type.R : 地域（列）× 作物区分（行）の経済応答の型を、色分けした表の図にする
#   入力 : ../data/tab_response_type.csv（tab_response_type_calc.py の出力。列 Type2, Near, Ok3）
#   出力 : ../output/tab_response_type.png
#   文字 = 型（Type2）：1 国内完結・収量増、2 国内完結・収量減、3 輸入で補う、A 輸出で出す、B 収量↑でも輸入が増える、
#        4 その他、- 生産なし。3 で回帰の切片で根拠を示せないマス（Ok3 = FALSE）は「3*」。
#        E（しきい値の境目）は似ている型（Near）を「(1)」のように括弧付きで書く
#   出力（2 つ目）: ../output/tab_response_type_mix.png（収量 = 緑、純輸入 = 青を混ぜた版。末尾を参照）
#   色 = 収量の増減（青系 = YEXO ≥ 0、橙系 = YEXO < 0）× 純輸入の変化（薄い = 減、中間 = ほぼ変わらない、濃い = 増）
#        純輸入の変化は型から決める：1・2 = ほぼ変わらない、3・B = 増、A = 減、E は Near の型と同じ。
#        4 は TRSH としきい値 S で決める（TRSH ≥ S = 増、TRSH ≤ −S = 減、それ以外 = ほぼ変わらない）。生産なしは灰色
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/tab_response_type.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type2 = "character", Near = "character"))
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
regs  <- c("CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ")
pal <- c(up_dn = "#DCE6F2", up_st = "#9DB8D8", up_up = "#2E5C8A",
         dn_dn = "#FBE5D6", dn_st = "#F4B183", dn_up = "#C55A11")
d$Ok3 <- toupper(as.character(d$Ok3)) == "TRUE"
d$lab <- d$Type2
d$lab[d$Type2 == "3" & !d$Ok3] <- "3*"
d$lab[d$Type2 == "F"] <- "-"
d$lab[d$Type2 == "E"] <- paste0("(", d$Near[d$Type2 == "E"], ")")
tt <- ifelse(d$Type2 == "E", d$Near, d$Type2)
d$imp <- ifelse(tt %in% c("1", "2"), "st", ifelse(tt %in% c("3", "B"), "up", ifelse(tt == "A", "dn",
         ifelse(d$TRSH >= d$S, "up", ifelse(d$TRSH <= -d$S, "dn", "st")))))
d$key <- paste0(ifelse(d$YEXO >= 0, "up", "dn"), "_", d$imp)

draw <- function(file, P, tc_dark, rn) {
  d$col <- ifelse(d$Type2 == "F", "grey80", ifelse(d$Type2 == "4", "#FFFFFF", P[d$key]))   # 4 その他 = 白（2026-11-27）
  d$tc  <- ifelse(d$key %in% tc_dark & !(d$Type2 %in% c("F", "4")), "white", "black")
  png(file, width = 3300, height = 2000, res = 300, family = "Noto Sans CJK JP")
  par(mar = c(9.5, 4, 3, 1))
  nc <- length(regs); nr <- length(crops)
  plot(NA, xlim = c(0, nc), ylim = c(0, nr), axes = FALSE, xlab = "", ylab = "", xaxs = "i", yaxs = "i")
  for (i in seq_along(regs)) for (j in seq_along(crops)) {
    q <- d[d$Region == regs[i] & d$Crop == crops[j], ]
    rect(i - 1, nr - j, i, nr - j + 1, col = q$col, border = "grey40")
    text(i - 0.5, nr - j + 0.5, q$lab, cex = 1.0, col = q$tc)
  }
  axis(3, at = seq_along(regs) - 0.5, labels = regs, tick = FALSE, line = -0.8, cex.axis = 0.95)
  axis(2, at = nr - seq_along(crops) + 0.5, labels = crops, tick = FALSE, las = 1, line = -0.8, cex.axis = 0.95)
  par(xpd = NA)
  # 凡例 1：色（収量 × 純輸入の 2 × 3 のマス）
  cx <- c(0, 1.1, 2.2); hx <- 0.9
  text(-0.1, -0.55, "色", adj = c(1, 0.5), cex = 0.75)
  cn <- c("純輸入 減", "ほぼ変わらない", "純輸入 増")
  for (k in 1:3) text(cx[k] + hx / 2, -0.55, cn[k], cex = 0.62)
  for (r in seq_along(rn)) {
    y0 <- -0.75 - (r - 1) * 0.42
    text(-0.1, y0 - 0.17, rn[[r]], adj = c(1, 0.5), cex = 0.7)
    for (k in 1:3) rect(cx[k], y0 - 0.34, cx[k] + hx, y0, border = "grey40",
                        col = P[[paste0(names(rn)[r], "_", c("dn", "st", "up")[k])]])
  }
  rect(cx[1], -1.98, cx[1] + 0.3, -1.68, col = "grey80", border = "grey40")
  text(cx[1] + 0.38, -1.83, "生産なし（-）", adj = 0, cex = 0.65)
  # 凡例 2：文字（型）
  labs <- c("1 国内完結（収量↑・面積↓・価格↓）", "2 国内完結（収量↓・面積↑・価格↑）",
            "3 輸入で補う（収量↓・面積↓/維持・生産↓・TRSH↑）", "A 輸出で出す（収量↑・生産↑・TRSH↓）",
            "B 収量↑でも輸入が増える（収量↑・面積↓・TRSH↑）", "4 その他",
            "(1) など = しきい値の境目（括弧の中は似ている型）")
  for (k in seq_along(labs)) text(4.0 + (k > 4) * 4.6, -0.6 - ((k - 1) %% 4) * 0.36, labs[k], adj = 0, cex = 0.65)
  text(3.85, -0.6, "文字", adj = c(1, 0.5), cex = 0.75)
  text(0, -2.3, paste0("3* = 回帰の切片で根拠を示せない（国が 1 つ、点が足りない、または切片が有意でない）　",
                       "AIM-ALPHA、2050 年、RCP7.0（O3 なし）− NoCC（O3 なし）"), adj = 0, cex = 0.62)
  dev.off()
}


# 版 1：収量 = 色の系統（青系 / 橙系）、純輸入 = 濃さ
draw("../output/tab_response_type.png", pal, c("up_up", "dn_up"), c(up = "収量↑", dn = "収量↓"))

# 版 2（2026-11-27）：収量 = 緑、純輸入 = 青。2 つの色を掛け合わせて（乗算）混ぜる
#   緑：収量↓ = 赤み（#F4A582。2026-11-27 に白から変更）、収量↑ = 緑。青：純輸入 減 = 黄（#FFE680。2026-11-27 に白から変更）、ほぼ変わらない = 薄い青、増 = 青
mix <- function(a, b) { x <- col2rgb(a) * col2rgb(b) / 255; rgb(x[1], x[2], x[3], maxColorValue = 255) }
gr <- c(dn = "#F4A582", up = "#9BD17C"); bl <- c(dn = "#FFE680", st = "#A9CBE8", up = "#3B7DC4")
pal2 <- setNames(unlist(lapply(names(gr), function(g) sapply(names(bl), function(b) mix(gr[[g]], bl[[b]])))),
                 as.vector(outer(names(bl), names(gr), function(b, g) paste0(g, "_", b))))
draw("../output/tab_response_type_mix.png", pal2, c("up_up", "dn_up"), c(up = "収量↑", dn = "収量↓"))
