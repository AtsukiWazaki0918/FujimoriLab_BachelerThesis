# map_response_type_basin.R : 国 × 流域の単位で分類した経済応答の型を、作物区分ごとに世界地図に塗る（2026-11-27）
#   入力 : ../data/tab_response_type_basin.csv（fig3_basin_calc.py の出力。Country, Basin, Crop, Type, Label）
#          ../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp（AIM-ALPHA の 400 の生産単位 = 国 × 流域。
#            属性 ISO_A3 = 国、Basin = 流域。ユーザーが用意したもの）
#   出力 : ../output/map_response_type_basin.png
#   7 つの作物区分を 1 枚に（4 行 × 2 列、最後のマスに凡例）。色は tab_response_type_label.R と同じ
#   生産なし・データなし（その作物を作っていない、または純輸入・価格の値が無い）の単位は薄い灰色
#   注意：純輸入・価格は国の値なので、同じ国の中で色が違うのは、収量と面積の違いによる
args <- commandArgs(trailingOnly = FALSE)
f <- sub("--file=", "", args[grep("--file=", args)])
setwd(if (length(f)) dirname(normalizePath(f)) else ".")
suppressMessages(library(sf))
sf_use_s2(FALSE)

shp <- st_read("../data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp", quiet = TRUE)
d <- read.csv("../data/tab_response_type_basin.csv", fileEncoding = "UTF-8-BOM", colClasses = c(Type = "character"))
crops <- c("WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR")
cname <- c(WHT = "WHT（小麦）", RIC = "RIC（米）", CGR = "CGR（粗粒穀物）", OSD = "OSD（油糧種子）",
           SGC = "SGC（サトウキビ・テンサイ）", VFN = "VFN（野菜・果物・豆類など）", OCR = "OCR（その他の作物）")
tcol <- c("A" = "#B2182B", "1" = "#F4A582", "B" = "#D1E5F0", "2" = "#92C5DE", "M" = "#4393C3", "3" = "#2166AC",
          "4" = "#FFFFFF")
tlab <- c("A" = "増狭出", "1" = "増狭-", "B" = "増狭入", "2" = "減広-", "M" = "減広入", "3" = "減狭入", "4" = "その他")
bb <- c(-170, -58, 180, 80)   # 表示範囲（南極を除く）

png("../output/map_response_type_basin.png", width = 3300, height = 3000, res = 300, family = "Noto Sans CJK JP")
par(mfrow = c(4, 2), mar = c(0.2, 0.2, 1.4, 0.2), oma = c(0, 0, 0, 0))
for (cr in crops) {
  q <- d[d$Crop == cr, c("Country", "Basin", "Type")]
  m <- merge(shp, q, by.x = c("ISO_A3", "Basin"), by.y = c("Country", "Basin"), all.x = TRUE)
  col <- ifelse(is.na(m$Type), "grey88", tcol[m$Type])
  plot(st_geometry(m), col = col, border = "grey45", lwd = 0.15, xlim = bb[c(1, 3)], ylim = bb[c(2, 4)])
  title(main = cname[[cr]], cex.main = 1.0, line = 0.3)
}
plot.new()
legend("center", legend = c(paste(tlab, names(tlab), sep = "（"), "生産なし・データなし") |> sub(pattern = "（(.)$", replacement = "（\\1）"),
       fill = c(tcol, "grey88"), border = "grey45", bty = "n", cex = 1.0, ncol = 2,
       title = "経済応答の型（国 × 流域）")
mtext("AIM-ALPHA、2050 年、RCP7.0（O3 なし）− NoCC（O3 なし）。純輸入・価格は国の値", side = 1, line = -1.2,
      cex = 0.6)
dev.off()
