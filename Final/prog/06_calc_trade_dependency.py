# -*- coding: utf-8 -*-
"""
06_calc_trade_dependency.py : 4.2 考察用。カロリー摂取量の変化と輸入への依存の関係、小麦の地域別の貿易の変化（2026-12-09）
  入力 : ../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA）, ../define/cty_reg_map_AgMIP17.csv
  対象 : 2050 年、Baseline（SSP2_BaU_CS_NoCC_woO3）と RCP7.0（SSP2_BaU_CS_RCP70_woO3）、一次作物 13 品目（重量の合計）
  定義 :
    カロリー摂取量 = calPc_load（作物 13 品目の和）/ 365 [kcal/人/日]
    純輸入量 = qm − qe [1000 t]、生産量 = qs、消費量 = qd（いずれも国の値）
    自給率 = 生産量 / 消費量 × 100 [%]（Kummu et al. 2020 の independency from trade と同じ考え方）
    純輸入量の変化 = (純輸入_RCP7.0 − 純輸入_Baseline) / 消費量_Baseline × 100 [%ポイント]
      ※ 図4.4〜4.10 の純輸入量（Baseline の生産量に対する割合）とは分母が異なる
  出力 : ../data/disc_trade_cty.csv（国別）, ../data/disc_wheat_reg13.csv（小麦・13 地域）
         引数 1 の Excel（既定 ../output/最終報告_第4章_図表数値.xlsx）に 3 シートを追加（同名シートがあれば置き換え）
"""
import os, sys, numpy as np, pandas as pd, gams.transfer as gt
try:
    import gamspy_base; SYS = gamspy_base.directory
except Exception:
    import importlib.util; SYS = os.path.dirname(importlib.util.find_spec("gamspy_base").origin)
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
XL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "output", "最終報告_第4章_図表数値.xlsx")
S = {"SSP2_BaU_CS_NoCC_woO3": "B", "SSP2_BaU_CS_RCP70_woO3": "R"}
IT = ["wht", "rce", "mze", "crl", "ocr", "sgr", "str", "pls", "nut", "vgt", "frt", "stm", "spc"]
REG13 = ["CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
REGJ = {"USA": "アメリカ合衆国", "CAN": "カナダ", "BRA": "ブラジル", "OSA": "その他の米州", "EUR": "欧州", "FSU": "旧ソ連",
        "MEN": "中東・北アフリカ", "SSA": "サブサハラアフリカ", "CHN": "中国", "IND": "インド", "SEA": "東南アジア",
        "OAS": "その他アジア", "ANZ": "オーストラリア・ニュージーランド"}
m = pd.read_csv(os.path.join(ROOT, "define", "cty_reg_map_AgMIP17.csv"), encoding="utf-8-sig")
REG = m[m.reg.isin(REG13)].drop_duplicates("cty").set_index("cty").reg

c = gt.Container(system_directory=SYS)
SYM = ["qm_load", "qe_load", "qd_load", "qs_load", "calPc_load"]
c.read(GDX, symbols=SYM)
def get(n, items):
    d = c[n].records.copy(); d.columns = [str(x) for x in d.columns]
    for k in d.columns[:-1]: d[k] = d[k].astype(str)
    d = d[d.SCENARIO.isin(S) & (d.Y == "2050") & d.c.isin(items)]
    return d.assign(s=d.SCENARIO.map(S)).groupby(["cty", "s"]).value.sum().unstack("s")

def table(items):
    qm, qe, qd, qs = (get(n, items) for n in ["qm_load", "qe_load", "qd_load", "qs_load"])
    t = pd.DataFrame(index=qd.index)
    for s in ["B", "R"]:
        t["PROD_" + s] = qs[s]; t["CONS_" + s] = qd[s]
        t["NI_" + s] = qm[s].reindex(t.index).fillna(0) - qe[s].reindex(t.index).fillna(0)
    t["reg"] = t.index.map(REG)
    return t.dropna(subset=["reg"])

# ---------------- 国別（13 品目）
t = table(IT)
k = get("calPc_load", IT) / 365
t["KCAL_B"] = k.B; t["KCAL_R"] = k.R
t = t.dropna(subset=["KCAL_B", "KCAL_R", "CONS_B"])
t["dKCAL"] = t.KCAL_R - t.KCAL_B
t["dNI_pp"] = (t.NI_R - t.NI_B) / t.CONS_B * 100
t["SS_B"] = t.PROD_B / t.CONS_B * 100; t["SS_R"] = t.PROD_R / t.CONS_R * 100; t["dSS"] = t.SS_R - t.SS_B
t = t.sort_values("dKCAL", ascending=False)
t.to_csv(os.path.join(ROOT, "data", "disc_trade_cty.csv"), index_label="cty")

bins = [-np.inf, 0, 10, 20, 40, np.inf]; lab = ["減少", "0〜10", "10〜20", "20〜40", "40超"]
t["grp"] = pd.cut(t.dKCAL, bins, labels=lab, right=False)
agg = lambda g: pd.Series({"国の数": len(g), "カロリーの変化量の中央値": g.dKCAL.median(),
                           "純輸入量が増えた国の割合 [%]": (g.dNI_pp > 0).mean() * 100,
                           "純輸入量の変化の中央値 [%pt]": g.dNI_pp.median(), "自給率の変化の中央値 [%pt]": g.dSS.median(),
                           "Baselineの自給率の中央値 [%]": g.SS_B.median()})
G = t.groupby("grp", observed=True).apply(agg)
Rg = t.groupby("reg").apply(agg).sort_values("カロリーの変化量の中央値"); Rg.index = Rg.index.map(REGJ)
corr = t[["dKCAL", "dNI_pp"]].corr().iloc[0, 1]

# ---------------- 小麦（13 地域）
w = table(["wht"]).groupby("reg")[["PROD_B", "PROD_R", "CONS_B", "CONS_R", "NI_B", "NI_R"]].sum()
w = w.reindex(["CAN", "USA", "EUR", "FSU", "ANZ", "BRA", "OSA", "CHN", "MEN", "SSA", "IND", "SEA", "OAS"])
w.to_csv(os.path.join(ROOT, "data", "disc_wheat_reg13.csv"), index_label="reg")
print("country n", len(t), "corr", round(corr, 3)); print(G.round(2)); print(Rg.round(2))

# ---------------- Excel に追加
wb = load_workbook(XL)
F = "Times New Roman"; HB = Font(name=F, bold=True); NF = Font(name=F); HF = PatternFill("solid", fgColor="D9D9D9")
def newsheet(name):
    if name in wb.sheetnames: del wb[name]
    return wb.create_sheet(name)
def head(ws, r, cols):
    for j, h in enumerate(cols, 1):
        x = ws.cell(r, j, h); x.font = HB; x.fill = HF; x.alignment = Alignment(wrap_text=True, vertical="center")
def put(ws, r, j, v, fmt=None):
    if isinstance(v, float) and np.isnan(v): v = None
    x = ws.cell(r, j, v); x.font = NF
    if fmt: x.number_format = fmt

# シート1：国別
ws = newsheet("考察_カロリーと純輸入_国")
ws["A1"] = "4.2 考察用：国別の作物由来カロリー摂取量の変化と輸入への依存（2050年、RCP7.0−Baseline、一次作物13品目の重量）"; ws["A1"].font = HB
ws["A2"] = "自給率＝生産量／消費量×100。純輸入量の変化はBaselineの消費量に対する割合（図4.4〜4.10の純輸入量とは分母が異なる）。G列以降は数式"; ws["A2"].font = NF
cols = ["国", "地域", "カロリー_Baseline [kcal/人/日]", "カロリー_RCP7.0", "生産量_Baseline [1000 t]", "生産量_RCP7.0",
        "消費量_Baseline", "消費量_RCP7.0", "純輸入量_Baseline", "純輸入量_RCP7.0",
        "カロリーの変化量 [kcal/人/日]", "純輸入量の変化 [%pt]", "自給率_Baseline [%]", "自給率_RCP7.0 [%]", "自給率の変化 [%pt]"]
head(ws, 4, cols)
for i, (cty, x) in enumerate(t.iterrows(), 5):
    vals = [cty, REGJ[x.reg], x.KCAL_B, x.KCAL_R, x.PROD_B, x.PROD_R, x.CONS_B, x.CONS_R, x.NI_B, x.NI_R]
    for j, v in enumerate(vals, 1): put(ws, i, j, v, "0.0" if j > 2 else None)
    put(ws, i, 11, f"=D{i}-C{i}", "0.0"); put(ws, i, 12, f"=(J{i}-I{i})/G{i}*100", "0.00")
    put(ws, i, 13, f"=E{i}/G{i}*100", "0.0"); put(ws, i, 14, f"=F{i}/H{i}*100", "0.0"); put(ws, i, 15, f"=N{i}-M{i}", "0.00")
last = 4 + len(t)
put(ws, last + 2, 1, "カロリーの変化量と純輸入量の変化の相関係数"); put(ws, last + 2, 11, f"=CORREL(K5:K{last},L5:L{last})", "0.00")
for j, wd in enumerate([8, 22] + [14] * 13, 1): ws.column_dimensions[ws.cell(4, j).column_letter].width = wd
ws.freeze_panes = "C5"

# シート2：集計
ws = newsheet("考察_カロリーと純輸入_集計")
ws["A1"] = "4.2 考察用：カロリー摂取量の変化量の階級別・地域別の集計（2050年、値はPythonで計算。元の値は「考察_カロリーと純輸入_国」）"; ws["A1"].font = HB
ws["A2"] = f"国の数 {len(t)}、カロリーの変化量と純輸入量の変化の相関係数 {corr:.2f}"; ws["A2"].font = NF
def block(r0, title, df):
    ws.cell(r0, 1, title).font = HB
    head(ws, r0 + 1, [df.index.name or ""] + list(df.columns))
    for i, (ix, row) in enumerate(df.iterrows(), r0 + 2):
        put(ws, i, 1, str(ix))
        for j, v in enumerate(row, 2): put(ws, i, j, float(v), "0" if j == 2 else "0.0")
    return r0 + 2 + len(df)
G.index.name = "カロリーの変化量 [kcal/人/日]"; Rg.index.name = "地域"
r = block(4, "カロリーの変化量の階級別", G)
block(r + 2, "地域別（中央値は国の値、重みなし）", Rg)
ws.column_dimensions["A"].width = 30
for col in "BCDEFG": ws.column_dimensions[col].width = 16

# シート3：小麦・地域
ws = newsheet("考察_小麦_地域")
ws["A1"] = "4.2 考察用：小麦の地域別の生産量・消費量・純輸入量（2050年、国の値の和、1000 t）。H列以降は数式"; ws["A1"].font = HB
ws["A2"] = "純輸入量の変化はBaselineの消費量に対する割合、自給率＝生産量／消費量×100"; ws["A2"].font = NF
cols = ["地域", "生産量_Baseline", "生産量_RCP7.0", "消費量_Baseline", "消費量_RCP7.0", "純輸入量_Baseline", "純輸入量_RCP7.0",
        "生産量の変化率 [%]", "消費量の変化率 [%]", "純輸入量の変化 [1000 t]", "純輸入量の変化 [%pt]", "自給率_Baseline [%]", "自給率_RCP7.0 [%]", "自給率の変化 [%pt]"]
head(ws, 4, cols)
for i, (rg, x) in enumerate(w.iterrows(), 5):
    put(ws, i, 1, REGJ[rg])
    for j, v in enumerate(x.values, 2): put(ws, i, j, float(v), "#,##0")
    put(ws, i, 8, f"=(C{i}/B{i}-1)*100", "0.00"); put(ws, i, 9, f"=(E{i}/D{i}-1)*100", "0.00")
    put(ws, i, 10, f"=G{i}-F{i}", "#,##0"); put(ws, i, 11, f"=(G{i}-F{i})/D{i}*100", "0.00")
    put(ws, i, 12, f"=B{i}/D{i}*100", "0.0"); put(ws, i, 13, f"=C{i}/E{i}*100", "0.0"); put(ws, i, 14, f"=M{i}-L{i}", "0.00")
n = 4 + len(w)
put(ws, n + 1, 1, "合計（世界）")
for j in range(2, 8):
    L = ws.cell(4, j).column_letter; put(ws, n + 1, j, f"=SUM({L}5:{L}{n})", "#,##0")
ws.column_dimensions["A"].width = 30
for j in range(2, 15): ws.column_dimensions[ws.cell(4, j).column_letter].width = 14

# 目次に追記
toc = wb["目次"]; r = max(i for i in range(1, toc.max_row + 1) if toc.cell(i, 1).value is not None) + 1
names = [toc.cell(i, 1).value for i in range(1, r)]
for name, desc in [("考察_カロリーと純輸入_国", "4.2 考察用：国別のカロリー摂取量の変化と純輸入量・自給率の変化"),
                   ("考察_カロリーと純輸入_集計", "4.2 考察用：上をカロリーの変化量の階級別・地域別に集計"),
                   ("考察_小麦_地域", "4.2 考察用：小麦の地域別の生産量・消費量・純輸入量・自給率")]:
    if name in names: continue
    toc.cell(r, 1, name).font = NF; toc.cell(r, 2, desc).font = NF; r += 1
wb.save(XL); print("saved", XL)
