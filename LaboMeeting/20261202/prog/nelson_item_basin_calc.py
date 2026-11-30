# -*- coding: utf-8 -*-
"""
nelson_item_basin_calc.py : AIM-ALPHA の国 × 流域 × 品目（13 品目、最も細かい作物の単位）の Nelson の 7 指標を作る（2026-11-27）。
  OneTime/20261125/prog/fig3_alpha_region_calc.py を品目の単位に変えたもの（計算の定義は同じ）
  入力 : ../../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA）
         ../define/cty_reg_map_AgMIP17.csv（国 → AgMIP の地域）
  出力 : ../data/nelson_item_basin.csv（Region, Country, Basin, Item, YEXO, YTOT, AREA, PROD, TRSH, CONS, PRICE [%]）
           1 行 = 国 × 流域 × 品目。YEXO・YTOT・AREA・PROD は流域の値、TRSH・CONS・PRICE は国の値（同じ国の流域に同じ値を付ける）
  条件 : AgMIP の 13 地域、2050 年、RCP7.0・オゾンなし（SSP2_BaU_CS_RCP70_woO3）と
         気候変動なし（SSP2_BaU_CS_NoCC_woO3）の差。
  品目 : 13 品目（wht, rce, mze, crl, ocr, sgr, str, pls, nut, vgt, frt, stm, spc）。品目をまとめない
  変数（gdx にある最も細かい単位で計算する）:
    国 × 流域（Level = basin）:
      YEXO = 収量 yldWat を 2015 年・参照シナリオの収穫面積 qlHarvWat で重み付けた平均（灌漑・天水、区分内の品目をまとめる）
      AREA = 収穫面積 qlHarvWat の和、PROD = 流域の生産量 qsBas の和、YTOT = PROD / AREA
    国（Level = country。価格・消費・貿易は国の値しか無いため）:
      YEXO = 国の全流域について上と同じ重み付け平均（横軸に使う）
      PRICE = 生産者価格 pp をその年・そのシナリオの生産量 qs で重み付けた平均
      CONS = 需要 qd の和
      TRSH = (純輸入_気候変動あり − 純輸入_参照) / PROD_参照 × 100、純輸入 = qm − qe（行が無い場合は 0）、PROD = qs の和
    YEXO, YTOT, AREA, PROD, PRICE, CONS : (気候変動あり / 参照 − 1) × 100 [%]
    参照の値が 0 の点は出力しない。
"""
import os
import numpy as np
import pandas as pd
import gams.transfer as gt
import gamspy_base

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
MAP = os.path.join(ROOT, "define", "cty_reg_map_AgMIP17.csv")
OUT = os.path.join(ROOT, "data", "nelson_item_basin.csv")

REG13 = ["CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
CC, REF, YR, BASE = "SSP2_BaU_CS_RCP70_woO3", "SSP2_BaU_CS_NoCC_woO3", "2050", "2015"
A_CROP = {"wht": "WHT", "rce": "RIC", "mze": "CGR", "crl": "CGR", "ocr": "OSD", "sgr": "SGC",
          "str": "VFN", "pls": "VFN", "nut": "VFN", "vgt": "VFN", "frt": "VFN", "stm": "OCR", "spc": "OCR"}

c = gt.Container(system_directory=gamspy_base.directory)
c.read(GDX, symbols=["yldWat_load", "qlHarvWat_load", "qsBas_load", "qs_load", "qd_load", "qm_load", "qe_load", "pp_load"])
m = pd.read_csv(MAP, encoding="utf-8-sig")
m = m[m.reg.isin(REG13)][["cty", "reg"]]

def rec(n, years=(YR,)):
    d = c[n].records.copy()
    d.columns = [str(x) for x in d.columns]
    d = d.rename(columns={"SCENARIO": "s", "Y": "y"})
    for k in d.columns[:-1]:
        d[k] = d[k].astype(str)
    d = d[d.s.isin([CC, REF]) & d.y.isin(years) & d.c.isin(A_CROP)].copy()
    d["s"] = d.s.map({CC: "cc", REF: "ref"})
    d["Crop"] = d.c   # 品目のまま（まとめない）
    return d.merge(m, on="cty")

def pct(g, keys):   # g: 合計（keys + s）→ (cc / ref − 1) × 100
    w = g.unstack("s")
    w = w[(w["ref"] != 0) & w["ref"].notna() & w["cc"].notna()]
    return ((w["cc"] / w["ref"] - 1) * 100).rename("value").reset_index()

rows = []
def add(df, level, var):
    df = df.copy()
    if "bas" not in df.columns:
        df["bas"] = "-"
    df = df.rename(columns={"reg": "Region", "cty": "Country", "bas": "Basin"})
    df["Level"], df["Variable"] = level, var
    rows.append(df[["Region", "Country", "Basin", "Crop", "Level", "Variable", "value"]])

# ---- 収量（YEXO）：2015 年・参照の収穫面積で重み付け
area = rec("qlHarvWat_load", (YR, BASE))
a0 = area[(area.s == "ref") & (area.y == BASE)][["c", "bas", "cty", "wat", "value"]].rename(columns={"value": "a0"})
yl = rec("yldWat_load").merge(a0, on=["c", "bas", "cty", "wat"])
yl["ya"] = yl.value * yl.a0
for lv, k in [("basin", ["reg", "cty", "bas", "Crop"]), ("country", ["reg", "cty", "Crop"])]:
    g = yl.groupby(k + ["s"])[["ya", "a0"]].sum()
    add(pct(g.ya / g.a0, k), lv, "YEXO")

# ---- 国 × 流域：AREA, PROD, YTOT
kb = ["reg", "cty", "bas", "Crop"]
A = area[area.y == YR].groupby(kb + ["s"]).value.sum()
P = rec("qsBas_load").groupby(kb + ["s"]).value.sum()
add(pct(A, kb), "basin", "AREA")
add(pct(P, kb), "basin", "PROD")
add(pct((P / A).replace([np.inf, -np.inf], np.nan).dropna(), kb), "basin", "YTOT")

# ---- 国：PRICE, CONS, TRSH
kc = ["reg", "cty", "Crop"]
qs = rec("qs_load")
pp = rec("pp_load").merge(qs[["s", "c", "cty", "value"]], on=["s", "c", "cty"], suffixes=("_p", "_q"))
pp["pq"] = pp.value_p * pp.value_q
g = pp.groupby(kc + ["s"])[["pq", "value_q"]].sum()
add(pct((g.pq / g.value_q).replace([np.inf, -np.inf], np.nan).dropna(), kc), "country", "PRICE")
add(pct(rec("qd_load").groupby(kc + ["s"]).value.sum(), kc), "country", "CONS")
S = qs.groupby(kc + ["s"]).value.sum().unstack("s")
M = rec("qm_load").groupby(kc + ["s"]).value.sum().unstack("s").reindex(S.index).fillna(0)
E = rec("qe_load").groupby(kc + ["s"]).value.sum().unstack("s").reindex(S.index).fillna(0)
nt = M - E
t = ((nt["cc"] - nt["ref"]) / S["ref"] * 100).replace([np.inf, -np.inf], np.nan).dropna()
add(t.rename("value").reset_index(), "country", "TRSH")

out = pd.concat(rows, ignore_index=True)
b = out[out.Level == "basin"].pivot_table(index=["Region", "Country", "Basin", "Crop"], columns="Variable", values="value").reset_index()
k = out[out.Level == "country"].pivot_table(index=["Region", "Country", "Crop"], columns="Variable", values="value").reset_index()
k = k.drop(columns=["YEXO"])
d = b.merge(k, on=["Region", "Country", "Crop"], how="left").rename(columns={"Crop": "Item"})
d = d[["Region", "Country", "Basin", "Item", "YEXO", "YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE"]]
d.to_csv(OUT, index=False, encoding="utf-8-sig")
print(len(d)); print(d.describe().round(2).to_string())
print(d.isna().sum().to_string())
