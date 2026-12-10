# fig4-9_scatter_yexo.R : 図4.9 外生収量の変化率に対する 6 指標の変化率の散布図（Nelson et al. 2014 と同じ考え方）（2026-12-08）
#   入力 : ../data/fig5_item_basin.csv（国 × 流域 × 13 品目、2050 年、RCP7.0 / Baseline − 1）
#          最終収量・収穫面積・生産量は流域の値、生産者価格・消費量・純輸入量は国の値（同じ国の流域に同じ値）
#   回帰 : 指標 = a + b × 外生収量。全ての点で最小二乗（除く根拠が無いため）。パネル内に b, a, R², n
#   表示 : 各パネルは正方形、縦横とも ±Lx（外生収量の 2〜98% 点の絶対値の最大 × 1.1）。範囲外の点は描かない（回帰には含む）
#   2026-12-08：点の色を指標ごとの色（VAR_COL）の薄い色にした
#   出力 : ../output/fig4-9_scatter_yexo.png（全点の回帰、本文用）
#          ../output/fig4-9_scatter_yexo_split.png（外生収量の増加・減少で分けて回帰した版、別途保存）
source("00_common.R")
d <- read.csv(file.path(CSV, "fig5_item_basin.csv"))
VAR <- c(YTOT = "Final yield (%)", PRICE = "Producer price (%)", AREA = "Harvested area (%)",
         PROD = "Production (%)", CONS = "Consumption (%)", TRSH = "Net imports (% points)")
Lx <- 1.1 * max(abs(quantile(d$YEXO, c(0.02, 0.98), na.rm = TRUE)))
fit_lab <- function(x, y) {
  f <- lm(y ~ x); s <- summary(f)
  sprintf("atop('b = %.2f, a = %.2f', R^2 == '%.2f'*',' ~ n == %d)", coef(f)[2], coef(f)[1], s$r.squared, length(x))
}
make <- function(split) {
  ps <- lapply(names(VAR), function(v) {
    q <- d[!is.na(d[[v]]) & !is.na(d$YEXO), c("YEXO", v)]; names(q) <- c("x", "y")
    q$grp <- ifelse(q$x > 0, "Increase", ifelse(q$x < 0, "Decrease", "Zero"))
    p <- ggplot(q, aes(x, y)) + geom_hline(yintercept = 0, colour = "grey70", linewidth = 0.25) +
      geom_vline(xintercept = 0, colour = "grey70", linewidth = 0.25) +
      geom_point(size = 0.2, colour = VAR_COL[[v]], alpha = 0.1)
    if (!split) {
      p <- p + geom_smooth(method = "lm", formula = y ~ x, se = FALSE, colour = "black", linewidth = 0.4, fullrange = FALSE) +
        annotate("text", x = -Lx * 0.97, y = Lx * 0.97, label = fit_lab(q$x, q$y), hjust = 0, vjust = 1,
                 size = 2.1, family = FONT, parse = TRUE)
    } else {
      for (g in c("Increase", "Decrease")) {
        qq <- q[q$grp == g, ]; col <- if (g == "Increase") "#2166AC" else "#B2182B"
        p <- p + geom_smooth(data = qq, method = "lm", formula = y ~ x, se = FALSE, colour = col, linewidth = 0.4) +
          annotate("text", x = if (g == "Increase") Lx * 0.97 else -Lx * 0.97, y = if (g == "Increase") -Lx * 0.97 else Lx * 0.97,
                   label = fit_lab(qq$x, qq$y), hjust = if (g == "Increase") 1 else 0, vjust = if (g == "Increase") 0 else 1,
                   size = 1.9, family = FONT, colour = col, parse = TRUE)
      }
    }
    p + coord_fixed(xlim = c(-Lx, Lx), ylim = c(-Lx, Lx)) +
      labs(x = "Exogenous yield (%)", y = VAR[[v]]) + theme_rep(7)
  })
  wrap_plots(ps, nrow = 2)
}
save_fig(make(FALSE), "fig4-9_scatter_yexo", 16, 11)
save_fig(make(TRUE), "fig4-9_scatter_yexo_split", 16, 11)
