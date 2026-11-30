# fig3_basin.R : 国 × 流域 × 作物区分の単位で分類し直した経済応答の型ごとの Fig. 3 型の散布図と回帰（fig3_type.R の流域版。2026-11-27）
#   入力 : ../data/fig3_basin.csv、../data/fig3_basin_regression.csv（fig3_basin_calc.py の出力）
#   出力 : ../output/fig3_basin.png
#   回帰は型 × 指標ごとに YEXO・指標の 5〜95% 点の外の点を除いて行う（fig3_basin_calc.py。2026-11-27）。
#   除いた点は灰色の白抜きの丸で描き、線分は残った点の YEXO の最小〜最大で描く
#   点 = 国 × 流域 × 作物区分。YTOT・AREA・PROD は流域の値、TRSH・CONS・PRICE は国の値（同じ国の流域は同じ値）
#   行 = 型（上から A 増狭出、1 増狭-、B 増狭入、2 減広-、M 減広入、3 減狭入。tab_response_type_label.R と同じ色）
#   列 = 指標（YTOT, AREA, PROD, TRSH, CONS, PRICE）。横軸 = YEXO [%]（行ごとに同じ範囲）、縦軸 = 指標 [%]（列ごとに同じ範囲）
#   各パネルは正方形で、原点が中心（横軸 −Lx〜Lx、縦軸 −Ly〜Ly。2026-11-27 に変更）
#   回帰直線は、縦軸の範囲の外の点（外れ値）を除いた点の YEXO の最小〜最大の線分で描く（傾き・切片の計算には外れ値も含む）
#   点が最も多い象限を、型の色で薄く塗る（値がちょうど 0 の点は数えない。同数の象限はすべて塗る）
#   点 = 地域 × 作物区分（2050 年）、線 = 回帰直線、パネル内の数字 = 傾き b、切片 a、R²（* = p < 0.05）
#   縦軸の範囲は列のすべての点の 2〜98% 点で決める。範囲の外の点は縁に三角で描く（回帰には含む）
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")

d <- read.csv("../data/fig3_basin.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type = "character"))
r <- read.csv("../data/fig3_basin_regression.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type = "character"))
types <- c("A", "1", "B", "2", "M", "3")
tname <- c("A" = "増狭出", "1" = "増狭-", "B" = "増狭入", "2" = "減広-", "M" = "減広入", "3" = "減狭入")
tcol  <- c("A" = "#B2182B", "1" = "#F4A582", "B" = "#D1E5F0", "2" = "#92C5DE", "M" = "#4393C3", "3" = "#2166AC")
vars  <- c("YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE")
yr <- lapply(setNames(vars, vars), function(v) {
  L <- max(abs(quantile(d$value[d$Variable == v], c(0.02, 0.98)))); c(-1, 1) * 1.1 * L })
xr <- lapply(setNames(types, types), function(t) c(-1, 1) * 1.1 * max(abs(d$YEXO[d$Type == t])))
star <- function(p) if (p < 0.05) "*" else ""

png("../output/fig3_basin.png", width = 3300, height = 3300, res = 300, family = "Noto Sans CJK JP")
par(mfrow = c(6, 6), pty = "s", mar = c(1.6, 1.8, 0.4, 0.3), oma = c(4.8, 5.5, 2.5, 0.5), mgp = c(1.5, 0.35, 0), tcl = -0.2,
    cex.axis = 0.7)
for (t in types) for (v in vars) {
  q <- d[d$Type == t & d$Variable == v, ]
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
  tr <- toupper(as.character(q$Trim)) == "TRUE"
  y <- pmin(pmax(q$value, yr[[v]][1]), yr[[v]][2]); out <- q$value != y
  points(q$YEXO[tr], y[tr], pch = 1, col = "grey60", cex = 0.5, lwd = 0.5)
  k <- !tr & !out
  points(q$YEXO[k], y[k], pch = 21, bg = adjustcolor(tcol[[t]], 0.7), col = adjustcolor("grey30", 0.6), cex = 0.6, lwd = 0.5)
  if (any(!tr & out)) points(q$YEXO[!tr & out], y[!tr & out], pch = 24, bg = tcol[[t]], col = "grey30", cex = 0.6, lwd = 0.5)
  g <- r[r$Type == t & r$Variable == v, ]
  xs <- range(q$YEXO[!tr])   # 線分の範囲 = 除いた後の点の YEXO の最小〜最大
  ys <- g$intercept + g$slope * xs
  segments(xs[1], ys[1], xs[2], ys[2], lwd = 1.8)
  qx <- c(topright = sum(q$YEXO > 0 & y > 0), topleft = sum(q$YEXO < 0 & y > 0),
          bottomleft = sum(q$YEXO < 0 & y < 0), bottomright = sum(q$YEXO > 0 & y < 0))
  pos <- names(sort(qx[c("topleft", "bottomright", "topright", "bottomleft")]))[1]
  # 回帰の数字は点が最も少ない象限の角に書く
  legend(pos, bty = "n", cex = 0.62, inset = if (grepl("left", pos)) c(-0.03, -0.02) else c(0.01, -0.02),
         legend = c(sprintf("b = %.2f%s", g$slope, star(g$p_slope)), sprintf("a = %.2f%s", g$intercept, star(g$p_intercept)),
                    sprintf("R² = %.2f", g$r2), sprintf("n = %d/%d", g$n, g$n_all)))
  if (t == types[1]) mtext(v, side = 3, line = 0.6, font = 2, cex = 0.85)
  if (v == vars[1]) mtext(sprintf("%s\n%s（n = %d）", t, tname[[t]], nrow(q)), side = 2, line = 2.2, cex = 0.7)
}
mtext("YEXO（外生的な収量の変化）[%]", side = 1, line = 1.5, outer = TRUE, cex = 0.8)
mtext("AIM-ALPHA、2050 年、RCP7.0（O3 なし）− NoCC（O3 なし）。点 = 国 × 流域 × 作物区分（TRSH・CONS・PRICE は国の値）、線分 = 回帰（YEXO・指標の上下 5% を除いた点。○ = 除いた点）、* = p < 0.05\n▲ = 縦軸の範囲の外、色の付いた象限 = 点が最も多い象限、破線（YTOT）= 45 度線",
      side = 1, line = 3.2, outer = TRUE, cex = 0.55)
dev.off()
