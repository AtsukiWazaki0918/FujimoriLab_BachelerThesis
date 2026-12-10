# -*- coding: utf-8 -*-
"""
02_make_excel.py : 最終報告 第4章の図表の数値を確認するための Excel を作る（2026-12-08）
  入力 : ../data/*.csv（00_calc_all.py、01_summary_for_text.py の出力）
  出力 : 引数 1 のパス（既定 ../output/最終報告_第4章_図表数値.xlsx）
  変化率・差・回帰係数・地域の中央値などは Excel の数式で計算する（元の値はシートに載せる）
"""
import os, sys, pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.formula import ArrayFormula
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "output", "最終報告_第4章_図表数値.xlsx")
r = lambda f: pd.read_csv(os.path.join(D, f))
REG = {"USA": "アメリカ合衆国", "CAN": "カナダ", "BRA": "ブラジル", "OSA": "その他の米州", "EUR": "欧州", "FSU": "旧ソ連",
       "MEN": "中東・北アフリカ", "SSA": "サブサハラアフリカ", "CHN": "中国", "IND": "インド", "SEA": "東南アジア",
       "OAS": "その他アジア", "ANZ": "オーストラリア・ニュージーランド", "World": "世界"}
CROP = {"WHT": "小麦", "RIC": "米", "CGR": "粗粒穀物", "OSD": "油糧種子", "SGC": "甘味資源作物",
        "VFN": "イモ類・豆類・ナッツ類・野菜・果物", "OCR": "その他の作物"}
ITEM = {"wht": "小麦", "rce": "米", "mze": "トウモロコシ", "crl": "その他の穀物", "ocr": "油糧種子", "sgr": "甘味資源作物",
        "str": "イモ類", "pls": "豆類", "nut": "ナッツ類", "vgt": "野菜", "frt": "果物", "stm": "嗜好作物", "spc": "香辛料"}
VAR = {"YEXO": "外生収量", "PRICE": "生産者価格", "AREA": "収穫面積", "PROD": "生産量", "CONS": "消費量", "TRSH": "純輸入量", "YTOT": "最終収量"}
F = "Times New Roman"; HB = Font(name=F, bold=True); NF = Font(name=F)
HFILL = PatternFill("solid", fgColor="D9D9D9")
wb = Workbook(); toc = wb.active; toc.title = "目次"

def sheet(name, note, header, rows, widths=None, fmt=None, start=None):
    ws = wb.create_sheet(name)
    ws["A1"] = note; ws["A1"].font = HB; ws["A1"].alignment = Alignment(wrap_text=False)
    h0 = 3
    for j, h in enumerate(header, 1):
        c = ws.cell(h0, j, h); c.font = HB; c.fill = HFILL; c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, row in enumerate(rows, h0 + 1):
        for j, v in enumerate(row, 1):
            if isinstance(v, float) and np.isnan(v): v = None
            c = ws.cell(i, j, v); c.font = NF
            if fmt and j in fmt: c.number_format = fmt[j]
    for j in range(1, len(header) + 1):
        ws.column_dimensions[CL(j)].width = (widths or {}).get(j, 14)
    ws.freeze_panes = ws.cell(h0 + 1, 1)
    return ws, h0

# ---------------- 図4.1
t = r("fig1_ts_world.csv").pivot_table(index=["Var", "Year"], columns="Scenario", values="value").reset_index()
unit = {"YEXO": "t/ha", "PRICE": "USD/t", "AREA": "1000 ha", "PROD": "1000 t", "CONS": "1000 t"}
order = ["YEXO", "PRICE", "AREA", "PROD", "CONS"]
t["o"] = t.Var.map(order.index); t = t.sort_values(["o", "Year"])
rows = [[VAR[v], unit[v], int(y), b, c, None] for v, y, b, c in zip(t.Var, t.Year, t.Baseline, t["RCP7.0"])]
ws, h = sheet("図4.1", "図4.1 世界全体の5指標の推移（一次作物13品目の合計）。外生収量は2015年のBaselineの収穫面積、生産者価格は各シナリオ・各年の生産量で重み付けた平均。差は式(4.1)",
              ["指標", "単位", "年", "Baseline", "RCP7.0", "差 (%)"], rows, {1: 12, 2: 10, 3: 8, 4: 16, 5: 16, 6: 10},
              {4: "#,##0.000", 5: "#,##0.000", 6: "0.00"})
for i in range(h + 1, h + 1 + len(rows)): ws.cell(i, 6, f"=(E{i}/D{i}-1)*100").number_format = "0.00"

# ---------------- 図4.2・図4.3（地域別・作物別の生産者価格と収穫面積の推移）
for f, sh, lab, note in [("fig1b_ts_region.csv", "図4.2", REG, "図4.2 AgMIP 13地域別の外生収量、生産者価格、収穫面積、生産量、消費量の推移（一次作物13品目の合計）。外生収量は2015年のBaselineの収穫面積で重み付けた平均（式(3.3)）。生産者価格は各シナリオ・各年の生産量で重み付けた平均（式(3.4)）。差 = RCP7.0 / Baseline − 1（%）"),
                         ("fig1c_ts_crop.csv", "図4.3", CROP, "図4.3 作物区分別の世界全体の外生収量、生産者価格、収穫面積、生産量、消費量の推移。外生収量は2015年のBaselineの収穫面積で重み付けた平均（式(3.3)）。生産者価格は各シナリオ・各年の生産量で重み付けた平均（式(3.4)）。差 = RCP7.0 / Baseline − 1（%）")]:
    t = r(f); t = t[t.Var.isin(["YEXO", "PRICE", "AREA", "PROD", "CONS"])]
    t = t.pivot_table(index=["Var", "Unit", "Year"], columns="Scenario", values="value").reset_index()
    t["vo"] = t.Var.map(["YEXO", "PRICE", "AREA", "PROD", "CONS"].index); t["uo"] = t.Unit.map(list(lab).index); t = t.sort_values(["vo", "uo", "Year"])
    rows = [[VAR[v], {"YEXO": "t/ha", "PRICE": "USD/t", "AREA": "1000 ha", "PROD": "1000 t", "CONS": "1000 t"}[v], lab[u], int(y), b, c, None] for v, u, y, b, c in zip(t.Var, t.Unit, t.Year, t.Baseline, t["RCP7.0"])]
    ws, h = sheet(sh, note, ["指標", "単位", "地域" if sh == "図4.2" else "作物区分", "年", "Baseline", "RCP7.0", "差 (%)"], rows,
                  {1: 12, 2: 10, 3: 30, 4: 8, 5: 14, 6: 14, 7: 10}, {5: "#,##0.00", 6: "#,##0.00"})
    for i in range(h + 1, h + 1 + len(rows)): ws.cell(i, 7, f"=(F{i}/E{i}-1)*100").number_format = "0.00"

# ---------------- 図4.4〜4.10（点の値と地域の要約）
f2 = r("fig2_crop_basin_country.csv")
f2 = f2[~((f2.crop == "SGC") & (f2.Var == "TRSH"))]
f2["co"] = f2.crop.map(list(CROP).index); f2["vo"] = f2.Var.map(["YEXO", "PRICE", "AREA", "PROD", "CONS", "TRSH"].index)
f2 = f2.sort_values(["co", "vo", "Region", "cty", "bas"])
rows = [[CROP[c], VAR[v], "生産ユニット" if l == "basin" else "国", REG[g], ct, (b if l == "basin" else None), val]
        for c, v, l, g, ct, b, val in zip(f2.crop, f2.Var, f2.Level, f2.Region, f2.cty, f2.bas, f2.value)]
n2 = len(rows)
ws, h = sheet("図4.4-4.10_点", "図4.4〜4.10 2050年のRCP7.0のBaselineに対する変化率（%、純輸入量は式(4.2)の%ポイント）。外生収量・収穫面積・生産量は生産ユニット、生産者価格・消費量・純輸入量は国の値。甘味資源作物の純輸入量は全ての国で0のため載せない",
              ["作物区分", "指標", "単位", "地域", "国", "流域", "値"], rows, {1: 30, 2: 10, 3: 12, 4: 26, 5: 8, 6: 10, 7: 10}, {7: "0.00"})
# 地域の要約（数式）
rows = []
for c in CROP:
    for v in ["YEXO", "PRICE", "AREA", "PROD", "CONS", "TRSH"]:
        if c == "SGC" and v == "TRSH": continue
        for g in ["USA", "CAN", "BRA", "OSA", "EUR", "FSU", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]:
            if ((f2.crop == c) & (f2.Var == v) & (f2.Region == g)).any(): rows.append([CROP[c], VAR[v], REG[g]])
ws2, h2 = sheet("図4.4-4.10_地域", "図4.4〜4.10 地域ごとの要約（箱ひげ図の値。シート「図4.4-4.10_点」から数式で計算）。本文の地域の値は中央値",
                ["作物区分", "指標", "地域", "点の数", "最小値", "第1四分位", "中央値", "第3四分位", "最大値"], rows,
                {1: 30, 2: 10, 3: 26, 4: 8}, None)
P = "'図4.4-4.10_点'"; lo, hi = h + 1, h + n2
for i in range(h2 + 1, h2 + 1 + len(rows)):
    cond = f"({P}!$A${lo}:$A${hi}=$A{i})*({P}!$B${lo}:$B${hi}=$B{i})*({P}!$D${lo}:$D${hi}=$C{i})"
    ws2.cell(i, 4, f"=SUMPRODUCT({cond})")
    arr = f"IF({cond},{P}!$G${lo}:$G${hi})"
    for j, fn in zip(range(5, 10), ["MIN({a})", "QUARTILE({a},1)", "MEDIAN({a})", "QUARTILE({a},3)", "MAX({a})"]):
        c = ws2.cell(i, j); c.value = ArrayFormula(c.coordinate, "=" + fn.format(a=arr)); c.number_format = "0.00"
# 世界の作物別（本文）
w = r("summary_fig2_world_crop.csv").set_index("crop")
rows = [[CROP[c]] + [w.loc[c, v] for v in ["YEXO", "PRICE", "AREA", "PROD", "CONS"]] for c in CROP]
sheet("図4.4-4.10_世界", "4.1.2の本文に使う世界全体の作物別の変化率（2050年、RCP7.0のBaselineに対する%）。00_calc_all.py と同じ定義で世界全体を集計した値（01_summary_for_text.py）",
      ["作物区分", "外生収量", "生産者価格", "収穫面積", "生産量", "消費量"], rows, {1: 30}, {j: "0.00" for j in range(2, 7)})

# ---------------- 図4.12
f5 = r("fig5_item_basin.csv")
cols = ["YEXO", "YTOT", "PRICE", "AREA", "PROD", "CONS", "TRSH"]
rows = [[REG.get(a, a), b, c, ITEM[d]] + [x[k] for k in cols] for a, b, c, d, *_ , x in
        zip(f5.Region, f5.Country, f5.Basin, f5.Item, *([f5.Item] * 0), f5.to_dict("records"))]
n5 = len(rows)
ws, h = sheet("図4.12_点", "図4.12 国×流域×品目の変化率（2050年、%。純輸入量は%ポイント）。生産者価格・消費量・純輸入量は国の値を同じ国の生産ユニットに与えた",
              ["地域", "国", "流域", "品目"] + [VAR[k] for k in cols], rows, {1: 26, 2: 8, 3: 8, 4: 12}, {j: "0.00" for j in range(5, 12)})
rows = [[VAR[k]] for k in cols[1:]]
ws2, h2 = sheet("図4.12_回帰", "図4.12 全ての点を用いた最小二乗回帰（指標 = a + b × 外生収量、式(4.6)、相関係数は式(4.7)、表4.1）。シート「図4.12_点」から数式で計算",
                ["指標", "傾き b", "切片 a", "決定係数 R2", "点の数 n", "相関係数 ρ"], rows, {1: 12}, None)
P = "'図4.12_点'"; lo, hi = h + 1, h + n5; X = f"{P}!$E${lo}:$E${hi}"
for i, k in zip(range(h2 + 1, h2 + 1 + len(rows)), cols[1:]):
    col = CL(5 + cols.index(k)); Y = f"{P}!${col}${lo}:${col}${hi}"
    ws2.cell(i, 2, f"=SLOPE({Y},{X})").number_format = "0.000"
    ws2.cell(i, 3, f"=INTERCEPT({Y},{X})").number_format = "0.000"
    ws2.cell(i, 4, f"=RSQ({Y},{X})").number_format = "0.000"
    ws2.cell(i, 5, f"=COUNT({Y})")
    ws2.cell(i, 6, f"=CORREL({Y},{X})").number_format = "0.000"
reg = r("summary_fig4-9_regression.csv"); reg = reg[reg.group != "all"]
base = h2 + len(rows) + 3
ws2.cell(base, 1, "参考：外生収量の増加・減少で分けた回帰（fig4-9_scatter_yexo_split.png、01_summary_for_text.py で計算した値）").font = HB
for j, hd in enumerate(["指標", "区分", "傾き b", "切片 a", "決定係数 R2", "点の数 n"], 1):
    c = ws2.cell(base + 1, j, hd); c.font = HB; c.fill = HFILL
for i, (_, x) in enumerate(reg.iterrows(), base + 2):
    for j, v in enumerate([VAR[x.Var], "増加" if x.group == "inc" else "減少", x.b, x.a, x.R2, int(x.n)], 1):
        c = ws2.cell(i, j, v); c.font = NF
        if j in (3, 4, 5): c.number_format = "0.000"

# ---------------- 図4.11
f6 = r("fig6_decomp_reg13.csv")
o = ["World", "USA", "CAN", "BRA", "OSA", "EUR", "FSU", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
f6 = f6.set_index("Region").loc[o].reset_index()
rows = [[REG[x.Region], x.Y_contrib, x.A_contrib, x.dP_pct, None, x.P_contrib_D, x.M_contrib_D, x.dD_pct, None] for x in f6.itertuples()]
ws, h = sheet("図4.11", "図4.11 生産量変化の要因分解（2050年、小麦・米・粗粒穀物・油糧種子の重量の合計）。供給側はBaselineの生産量に対する%（式(4.3)）、需要側はBaselineの消費量に対する%（式(4.5)）。確認列は寄与の和と変化の差",
              ["地域", "最終収量の寄与", "収穫面積の寄与", "生産量の変化", "確認（供給側）", "生産量の寄与", "純輸入量の寄与", "消費量の変化", "確認（需要側）"],
              rows, {1: 26}, {j: "0.00" for j in range(2, 10)})
for i in range(h + 1, h + 1 + len(rows)):
    ws.cell(i, 5, f"=B{i}+C{i}-D{i}").number_format = "0.0000"; ws.cell(i, 9, f"=F{i}+G{i}-H{i}").number_format = "0.0000"

# ---------------- 図4.13（2026-12-08：一人当たりの RCP7.0 − Baseline の差に変更。2026-12-09：地域別を追加）
k = pd.concat([r("fig3_kcal_world_pc.csv").assign(reg="World"), r("fig3_kcal_reg_pc.csv")])
k = k.pivot_table(index=["reg", "Year", "crop"], columns="Scenario", values="value").reset_index()
k["ro"] = k.reg.map(list(REG).index); k["co"] = k.crop.map(list(CROP).index); k = k.sort_values(["ro", "Year", "co"])
rows = [[REG[g], int(y), CROP[c], b, rr, None] for g, y, c, b, rr in zip(k.reg, k.Year, k.crop, k.Baseline, k["RCP7.0"])]
ws, h = sheet("図4.13", "図4.13 作物由来の一人当たりカロリー摂取量（kcal/人/日、世界全体とAgMIP 13地域）。一人当たり = カロリー摂取量 / 人口 / 365（人口はカロリーが出力されている国の合計）。差 = RCP7.0 − Baseline（数式）。右の表は地域・年ごとの差の合計（数式）",
              ["地域", "年", "作物区分", "Baseline", "RCP7.0", "差"], rows, {1: 26, 3: 30}, {4: "0.00", 5: "0.00"})
lo, hi = h + 1, h + len(rows)
for i in range(lo, hi + 1): ws.cell(i, 6, f"=IF(E{i}=\"\",0,E{i})-IF(D{i}=\"\",0,D{i})").number_format = "0.00"
years = list(range(2015, 2055, 5)); c = ws.cell(h, 8, "地域"); c.font = HB; c.fill = HFILL
for j, y in enumerate(years, 9):
    c = ws.cell(h, j, y); c.font = HB; c.fill = HFILL
for i, g in enumerate(list(REG), h + 1):
    ws.cell(i, 8, REG[g])
    for j, y in enumerate(years, 9):
        ws.cell(i, j, f"=SUMIFS($F${lo}:$F${hi},$A${lo}:$A${hi},$H{i},$B${lo}:$B${hi},{CL(j)}${h})").number_format = "0.0"
ws.column_dimensions["H"].width = 26

# ---------------- 図4.14
f4 = r("fig4_kcal_cty.csv"); m = pd.read_csv(os.path.join(HERE, "..", "define", "cty_reg_map_AgMIP17.csv"), encoding="utf-8-sig")
m = m[m.reg.isin([x for x in REG if x != "World"])].set_index("cty").reg
f4["dk"] = f4.kcal_ref_day * f4.pct / 100; f4 = f4.sort_values("dk")
rows = [[ct, REG.get(m.get(ct), ""), kc, p, None] for ct, kc, p in zip(f4.cty, f4.kcal_ref_day, f4.pct)]
ws, h = sheet("図4.14", "図4.14 国別の一人当たりカロリー摂取量（作物由来）の変化量（2050年、RCP7.0 − Baseline、kcal/人/日）。変化量 = Baselineの値 × 変化率 / 100（数式）。変化量の小さい順（2026-12-08 変更）",
              ["国", "地域", "Baselineの値 (kcal/人/日)", "変化率 (%)", "変化量 (kcal/人/日)"], rows, {2: 26, 3: 20, 5: 18}, {3: "0.0", 4: "0.00"})
for i in range(h + 1, h + 1 + len(rows)): ws.cell(i, 5, f"=C{i}*D{i}/100").number_format = "0.0"

# ---------------- 図4.15
o1 = r("figO1_yexo_basin.csv"); o1["reg"] = o1.cty.map(m)
o1["co"] = o1.crop.map(list(CROP).index); o1 = o1.sort_values(["co", "reg", "cty", "bas"])
rows = [[CROP[c], REG.get(g, ""), ct, b, a, z, None] for c, g, ct, b, a, z in zip(o1.crop, o1.reg, o1.cty, o1.bas, o1.noO3, o1.O3)]
ws, h = sheet("図4.15", "図4.15 外生収量の変化率（2050年、%）。差 = オゾン考慮あり − なし（式(4.8)、%ポイント）。図は差の列",
              ["作物区分", "地域", "国", "流域", "オゾン考慮なし (%)", "オゾン考慮あり (%)", "差 (%ポイント)"], rows, {1: 16, 2: 26, 5: 16, 6: 16, 7: 14},
              {5: "0.00", 6: "0.00"})
for i in range(h + 1, h + 1 + len(rows)): ws.cell(i, 7, f"=F{i}-E{i}").number_format = "0.00"

# ---------------- 図4.16
o2 = r("figO2_price_reg13.csv"); o2["co"] = o2.crop.map(list(CROP).index); o2["ro"] = o2.reg.map(list(REG).index)
o2 = o2.sort_values(["ro", "co"])
rows = [[REG[g], CROP[c], a, z, None] for g, c, a, z in zip(o2.reg, o2.crop, o2.noO3, o2.O3)]
ws, h = sheet("図4.16", "図4.16 地域の生産者価格の変化率（2050年、%）。地域の値は国の生産者価格を生産量で重み付けた平均。差 = オゾン考慮あり − なし（%ポイント）。カナダの米は生産がない",
              ["地域", "作物区分", "オゾン考慮なし (%)", "オゾン考慮あり (%)", "差 (%ポイント)"], rows, {1: 26, 2: 16, 3: 16, 4: 16, 5: 14}, {3: "0.00", 4: "0.00"})
for i in range(h + 1, h + 1 + len(rows)): ws.cell(i, 5, f'=IF(OR(C{i}="",D{i}=""),"",D{i}-C{i})').number_format = "0.00"

# ---------------- 図4.17（2026-12-08：変化量の差 D [kcal/人/日] に変更）
o3 = r("figO3_kcal_reg13.csv"); o3["ro"] = o3.reg.map(list(REG).index); o3 = o3.sort_values("ro")
rows = [[REG[g], a, b_, c_, d_, None, None, None] for g, a, b_, c_, d_ in zip(o3.reg, o3["Baseline"], o3["RCP7.0"], o3["Baseline_ozone"], o3["RCP7.0_ozone"])]
ws, h = sheet("図4.17", "図4.17 地域の作物由来の一人当たりカロリー摂取量（2050年、kcal/人/日）。一人当たり = 地域のカロリー摂取量の合計 / 地域の人口 / 365。差 D = (RCP7.0_ozone − Baseline_ozone) − (RCP7.0 − Baseline)（式(4.9)）",
              ["地域", "Baseline", "RCP7.0", "Baseline_ozone", "RCP7.0_ozone", "気候変動による変化量 オゾン考慮なし", "気候変動による変化量 オゾン考慮あり", "差 D"],
              rows, {1: 26, 2: 12, 3: 12, 4: 14, 5: 14, 6: 18, 7: 18, 8: 12}, {2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00"})
for i in range(h + 1, h + 1 + len(rows)):
    ws.cell(i, 6, f"=C{i}-B{i}").number_format = "0.00"; ws.cell(i, 7, f"=E{i}-D{i}").number_format = "0.00"; ws.cell(i, 8, f"=G{i}-F{i}").number_format = "0.00"

# ---------------- シートを図番号の順に並べる
import re as _re
wb._sheets.sort(key=lambda w: (0, 0) if w.title == "目次" else (1, int(_re.match(r"図4\.(\d+)", w.title).group(1))))
# ---------------- 目次
toc["A1"] = "最終報告 第4章 図表の数値（AIM-ALPHA、SSP2、2050年）"; toc["A1"].font = HB
toc["A2"] = "シナリオ：Baseline = SSP2_BaU_CS_NoCC_woO3、RCP7.0 = SSP2_BaU_CS_RCP70_woO3、Baseline_ozone = SSP2_BaU_CS_NoCC_wO3、RCP7.0_ozone = SSP2_BaU_CS_RCP70_wO3"
toc["A3"] = "作成：C:\\FujimoriLab_BachelerThesis\\Final\\prog\\02_make_excel.py（数値の出典は Final\\data の CSV）。灰色の見出しの表のうち、変化率・差・回帰係数・要約は数式"
for c in ("A2", "A3"): toc[c].font = NF
for j, hd in enumerate(["シート", "内容"], 1):
    c = toc.cell(5, j, hd); c.font = HB; c.fill = HFILL
for i, s in enumerate(wb.sheetnames[1:], 6):
    toc.cell(i, 1, s).font = NF; toc.cell(i, 2, wb[s]["A1"].value).font = NF
toc.column_dimensions["A"].width = 18; toc.column_dimensions["B"].width = 120
wb.save(OUT); print("saved", OUT)
