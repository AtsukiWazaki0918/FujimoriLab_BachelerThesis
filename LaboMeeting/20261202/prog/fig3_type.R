# fig3_type.R : 経済応答の型（色）ごとの Nelson et al. (2014) Fig. 3 型の散布図と回帰を 1 枚にまとめる
#   入力 : ../data/fig3_type.csv、../data/fig3_type_regression.csv（fig3_type_calc.py の出力）
#   出力 : ../output/fig3_type.png
#   行 = 型（上から A 増狭出、1 増狭-、B 増狭入、2 減広-、M 減広入、3 減狭入。tab_response_type_label.R と同じ色）
#   列 = 指標（YTOT, AREA, PROD, TRSH, CONS, PRICE）。横軸 = YEXO [%]（行ごとに同じ範囲）、縦軸 = 指標 [%]（列ごとに同じ範囲）
#   各パネルは正方形で、原点が中心（横軸 −Lx〜Lx、縦軸 −Ly〜Ly。2026-11-27 に変更）
#   回帰直線は、縦軸の範囲の外の点（外れ値）を除いた点の YEXO の最小〜最大の線分で描く（傾き・切片の計算には外れ値も含む）
#   点が最も多い象限を、型の色で薄く塗る（値がちょうど 0 の点は数えない。同数の象限はすべて塗る）
#   点 = 地域 × 作物区分（2050 年）、線 = 回帰直線、パネル内の数字 = 傾き b、切片 a、R²（* = p < 0.05）
#   縦軸の範囲は列のすべての点の 2〜98% 点で決める。範囲の外の点は縁に三角で描く（回帰には含む）
#   B（増狭入）の TRSH のパネルに、外れ値 ANZ・OCR（TRSH +304%、生産量 約 2 千 t）の注釈を付ける（2026-11-27）
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/fig3_type.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type2 = "character"))
r <- read.csv("../data/fig3_type_regression.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type2 = "character"))
types <- c("A", "1", "B", "2", "M", "3")
tname <- c("A" = "増狭出", "1" = "増狭-", "B" = "増狭入", "2" = "減広-", "M" = "減広入", "3" = "減狭入")
tcol  <- c("A" = "#B2182B", "1" = "#F4A582", "B" = "#D1E5F0", "2" = "#92C5DE", "M" = "#4393C3", "3" = "#2166AC")
vars  <- c("YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE")
yr <- lapply(setNames(vars, vars), function(v) {
  L <- max(abs(quantile(d$value[d$Variable == v], c(0.02, 0.98)))); c(-1, 1) * 1.1 * L })
xr <- lapply(setNames(types, types), function(t) c(-1, 1) * 1.1 * max(abs(d$YEXO[d$Type2 == t])))
star <- function(p) if (p < 0.05) "*" else ""

png("../output/fig3_type.png", width = 3300, height = 3300, res = 300, family = "Noto Sans CJK JP")
par(mfrow = c(6, 6), pty = "s", mar = c(1.6, 1.8, 0.4, 0.3), oma = c(4.8, 5.5, 2.5, 0.5), mgp = c(1.5, 0.35, 0), tcl = -0.2,
    cex.axis = 0.7)
for (t in types) for (v in vars) {
  q <- d[d$Type2 == t & d$Variable == v, ]
  plot(NA, xlim = xr[[t]], ylim = yr[[v]], xlab = "", ylab = "", las = 1, xaxs = "i", yaxs = "i")
  # 点が最も多い象限を薄く塗る
  sx <- sign(q$YEXO); sy <- sign(q$value); k <- sx != 0 & sy != 0
  if (any(k)) {
    cnt <- table(factor(paste(sx[k], sy[k]), levels = c("1 1", "-1 1", "-1 -1", "1 -1")))
    for (z in names(cnt)[cnt == max(cnt)]) {
      ss <- as.numeric(strsplit(z, " ")[[1]])
      rect(0, 0, ss[1] * xr[[t]][2], ss[2] * yr[[v]][2], col = adjustcolor(tcol[[t]], 0.22), border = NA)
    }
  }
  abline(h = 0, v = 0, col = "grey60", lty = 3)
  if (v == "YTOT") abline(0, 1, col = "grey70", lty = 2)
  y <- pmin(pmax(q$value, yr[[v]][1]), yr[[v]][2]); out <- q$value != y
  points(q$YEXO[!out], y[!out], pch = 21, bg = tcol[[t]], col = "grey30", cex = 1.1)
  if (any(out)) points(q$YEXO[out], y[out], pch = 24, bg = tcol[[t]], col = "grey30", cex = 1.0)
  g <- r[r$Type2 == t & r$Variable == v, ]
  xs <- range(q$YEXO[!out])   # 線分の範囲 = 外れ値を除いた点の YEXO の最小〜最大
  ys <- g$intercept + g$slope * xs
  segments(xs[1], ys[1], xs[2], ys[2], lwd = 1.8)
  qx <- c(topright = sum(q$YEXO > 0 & y > 0), topleft = sum(q$YEXO < 0 & y > 0),
          bottomleft = sum(q$YEXO < 0 & y < 0), bottomright = sum(q$YEXO > 0 & y < 0))
  pos <- names(sort(qx[c("topleft", "bottomright", "topright", "bottomleft")]))[1]
  # 回帰の数字は点が最も少ない象限の角に書く
  legend(pos, bty = "n", cex = 0.62, inset = if (grepl("left", pos)) c(-0.03, -0.02) else c(0.01, -0.02),
         legend = c(sprintf("b = %.2f%s", g$slope, star(g$p_slope)), sprintf("a = %.2f%s", g$intercept, star(g$p_intercept)),
                    sprintf("R² = %.2f", g$r2)))
  if (t == "B" && v == "TRSH") {   # 外れ値の注釈（2026-11-27）
    o <- q[q$Region == "ANZ" & q$Crop == "OCR", ]
    tx <- xr[[t]][1] + 0.03 * diff(xr[[t]]); ty <- yr[[v]][1] + 0.04 * diff(yr[[v]])
    text(tx, ty, sprintf("▲ = ANZ・OCR\nTRSH +%.0f%%\n（生産量 約2千t）", o$value), adj = c(0, 0), cex = 0.5, col = "grey20")
  }
  if (t == types[1]) mtext(v, side = 3, line = 0.6, font = 2, cex = 0.85)
  if (v == vars[1]) mtext(sprintf("%s\n%s（n = %d）", t, tname[[t]], nrow(q)), side = 2, line = 2.2, cex = 0.7)
}
mtext("YEXO（外生的な収量の変化）[%]", side = 1, line = 1.5, outer = TRUE, cex = 0.8)
mtext("AIM-ALPHA、2050 年、RCP7.0（O3 なし）− NoCC（O3 なし）。点 = 地域 × 作物区分、線分 = 回帰（▲ を除いた点の範囲。計算には ▲ も含む）、* = p < 0.05\n▲ = 縦軸の範囲の外、色の付いた象限 = 点が最も多い象限、破線（YTOT）= 45 度線",
      side = 1, line = 3.2, outer = TRUE, cex = 0.55)
dev.off()
