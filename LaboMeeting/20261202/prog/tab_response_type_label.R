# tab_response_type_label.R : 地域（列）× 作物区分（行）の経済応答の型を、マスに型の名前を書き、型ごとの色で塗った表の図にする
#   入力 : ../data/tab_response_type.csv（tab_response_type_calc.py の出力。列 Type2, Near, Ok3）
#   出力 : ../output/tab_response_type_label.png
#   マスの文字 = 列 Label の 3 文字（収量 増/減 ＋ 面積 広/狭/- ＋ 純輸入 入/出/-。2026-11-27 に 2 文字から変更）
#   色 = 型（Type2。2026-11-27 に変更）：赤 → 青のグラデーション。輸出（A）と国内完結・収量↑（1）が赤系、
#        輸入が絡む型と国内完結・収量↓が青系。順に A 濃い赤、1 薄い赤、B 薄い青、2 やや薄い青、M 中間の青、3 濃い青。
#        4 白、F 灰色（「なし」）
#   3 で回帰の切片で根拠を示せないマス（Ok3 = FALSE）は文字の後ろに「*」
#   E（しきい値の境目）は似ている型（Near）の色で塗り、文字を括弧で囲む（2026-11-27 の改定 2 で E は無くなった）
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/tab_response_type.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type2 = "character", Near = "character", Label = "character"))
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
regs  <- c("CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ")
tcol <- c("A" = "#B2182B", "1" = "#F4A582", "B" = "#D1E5F0", "2" = "#92C5DE", "M" = "#4393C3", "3" = "#2166AC", "4" = "#FFFFFF",
          "F" = "grey80")
white_txt <- c("3", "A", "M")
d$Ok3 <- toupper(as.character(d$Ok3)) == "TRUE"
tt <- ifelse(d$Type2 == "E", d$Near, d$Type2)
d$lab <- d$Label
d$lab[tt == "3" & !d$Ok3 & d$Type2 != "E"] <- paste0(d$lab[tt == "3" & !d$Ok3 & d$Type2 != "E"], "*")
d$lab[d$Type2 == "E"] <- paste0("(", d$lab[d$Type2 == "E"], ")")
d$col <- tcol[tt]
d$tc  <- ifelse(tt %in% white_txt, "white", "black")

png("../output/tab_response_type_label.png", width = 3300, height = 2000, res = 300, family = "Noto Sans CJK JP")
par(mar = c(9, 4, 3, 1))
nc <- length(regs); nr <- length(crops)
plot(NA, xlim = c(0, nc), ylim = c(0, nr), axes = FALSE, xlab = "", ylab = "", xaxs = "i", yaxs = "i")
for (i in seq_along(regs)) for (j in seq_along(crops)) {
  q <- d[d$Region == regs[i] & d$Crop == crops[j], ]
  rect(i - 1, nr - j, i, nr - j + 1, col = q$col, border = "grey40")
  text(i - 0.5, nr - j + 0.5, q$lab, cex = 0.95, col = q$tc)
}
axis(3, at = seq_along(regs) - 0.5, labels = regs, tick = FALSE, line = -0.8, cex.axis = 0.95)
axis(2, at = nr - seq_along(crops) + 0.5, labels = crops, tick = FALSE, las = 1, line = -0.8, cex.axis = 0.95)
par(xpd = NA)
leg <- list(c("A", "増狭出 = 収量↑・純輸入↓（輸出↑）"), c("1", "増狭- = 収量↑・純輸入ほぼ変わらない・面積↓・価格↓（国内完結）"),
            c("B", "増狭入 = 収量↑・純輸入↑"), c("2", "減広- = 収量↓・純輸入ほぼ変わらない・面積↑・価格↑（国内完結）"),
            c("M", "減広入 = 収量↓・純輸入↑・面積↑（②と③の混合）"), c("3", "減狭入 = 収量↓・純輸入↑・面積↓（輸入で補う）"),
            c("4", "その他"))
for (k in seq_along(leg)) {
  x0 <- if (k <= 4) 0 else 6.8; y0 <- -0.6 - ((k - 1) %% 4) * 0.38
  rect(x0, y0 - 0.15, x0 + 0.3, y0 + 0.15, col = tcol[[leg[[k]][1]]], border = "grey40")
  text(x0 + 0.38, y0, leg[[k]][2], adj = 0, cex = 0.7)
}
text(0, -2.2, paste0("文字：1 字目 収量 増/減、2 字目 面積 広（増）/狭（減）、3 字目 純輸入 入/出/-（±1%ポイント）　* = 回帰の切片で根拠を示せない　なし = 生産なし\n",
                      "AIM-ALPHA、2050 年、RCP7.0（O3 なし）− NoCC（O3 なし）"), adj = 0, cex = 0.6)
dev.off()
