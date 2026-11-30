# -*- coding: utf-8 -*-
"""
fig3_basin_calc.py : 経済応答の型を、国 × 流域 × 作物区分の単位で分類し直し、型ごとに Fig. 3 型の回帰を行う（2026-11-27）
  入力 : ../../../OneTime/20261125/data/fig3_alpha_region.csv（2050 年、RCP7.0 − NoCC、オゾンなし。[%]）
           国 × 流域の値：YEXO, YTOT, AREA, PROD
           国の値　　　：PRICE, TRSH, CONS（価格・貿易・消費は国の値しか無いので、その国のすべての流域に同じ値を付ける）
  分類 : tab_response_type_calc.py（改定 2）と同じ規則。収量・面積は流域の値、純輸入・価格は国の値で判定する
         T = 1 %ポイント。YEXO ≥ 0：TRSH ≤ −T → A、TRSH ≥ T → B、|TRSH| < T かつ AREA < 0・PRICE < 0 → 1
                         YEXO < 0：TRSH ≥ T かつ AREA > 0 → M、TRSH ≥ T かつ AREA ≤ 0 → 3、
                                   |TRSH| < T かつ AREA > 0・PRICE > 0 → 2、それ以外 → 4
         YEXO・AREA・PRICE・TRSH のどれかが無い点は使わない
  回帰 : 型 × 指標ごとに 指標 = a + b × YEXO（流域の YEXO）。指標 = YTOT, AREA, PROD（流域）、TRSH, CONS, PRICE（国）
  出力 : ../data/tab_response_type_basin.csv（点ごとの値・型・3 文字・その地域 × 作物の型）
         ../data/fig3_basin.csv（Region, Country, Basin, Crop, Type, Variable, YEXO, value）
         ../data/fig3_basin_regression.csv（Type, Variable, n, intercept, slope, r2, p_intercept, p_slope）
  外れ値の除外（2026-11-27）：型 × 指標ごとに、YEXO と指標のどちらかが その型・指標の点の 5% 点未満 または 95% 点より大きい点を
    回帰から除く（列 Trim = True）。回帰の表は除いた後の値
"""
import os
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ONE = os.path.normpath(os.path.join(ROOT, "..", "..", "OneTime"))
T = 1.0
CROPS = ["WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR"]
TYPES = ["A", "1", "B", "2", "M", "3"]
VARS = ["YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE"]

p = pd.read_csv(os.path.join(ONE, "20261125", "data", "fig3_alpha_region.csv"), encoding="utf-8-sig")
p = p[p.Crop.isin(CROPS)]
b = p[p.Level == "basin"].pivot_table(index=["Region", "Country", "Basin", "Crop"], columns="Variable", values="value").reset_index()
c = p[(p.Level == "country") & p.Variable.isin(["PRICE", "TRSH", "CONS"])] \
    .pivot_table(index=["Region", "Country", "Crop"], columns="Variable", values="value").reset_index()
d = b.merge(c, on=["Region", "Country", "Crop"], how="left").dropna(subset=["YEXO", "AREA", "PRICE", "TRSH"])

def typ(r):
    if r.YEXO >= 0:
        if r.TRSH <= -T:
            return "A"
        if r.TRSH >= T:
            return "B"
        return "1" if (r.AREA < 0 and r.PRICE < 0) else "4"
    if r.TRSH >= T:
        return "M" if r.AREA > 0 else "3"
    if r.TRSH <= -T:
        return "4"
    return "2" if (r.AREA > 0 and r.PRICE > 0) else "4"
def label(r):
    a = "広" if r.AREA > 0 else "狭"
    t = "入" if r.TRSH >= T else ("出" if r.TRSH <= -T else "-")
    return ("増" if r.YEXO >= 0 else "減") + a + t
d["Type"] = d.apply(typ, axis=1)
d["Label"] = d.apply(label, axis=1)
reg_t = pd.read_csv(os.path.join(ROOT, "data", "tab_response_type.csv"), encoding="utf-8-sig", dtype={"Type2": str})
d = d.merge(reg_t[["Region", "Crop", "Type2"]].rename(columns={"Type2": "RegionType"}), on=["Region", "Crop"], how="left")
d.to_csv(os.path.join(ROOT, "data", "tab_response_type_basin.csv"), index=False, encoding="utf-8-sig")

long = d.melt(id_vars=["Region", "Country", "Basin", "Crop", "Type", "YEXO"], value_vars=VARS, var_name="Variable").dropna()
long["Trim"] = False
for (ty, v), g in long.groupby(["Type", "Variable"]):
    lo_x, hi_x = g.YEXO.quantile([0.05, 0.95]); lo_y, hi_y = g.value.quantile([0.05, 0.95])
    long.loc[g.index, "Trim"] = (g.YEXO < lo_x) | (g.YEXO > hi_x) | (g.value < lo_y) | (g.value > hi_y)
rows = []
for ty in TYPES:
    for v in VARS:
        q0 = long[(long["Type"] == ty) & (long.Variable == v)].dropna(subset=["value"])
        q = q0[~q0.Trim]
        if len(q) < 3:
            continue
        r = stats.linregress(q.YEXO, q.value)
        ti = r.intercept / r.intercept_stderr
        rows.append({"Type": ty, "Variable": v, "n_all": len(q0), "n": len(q), "intercept": r.intercept, "slope": r.slope,
                     "r2": r.rvalue ** 2, "p_intercept": 2 * stats.t.sf(abs(ti), len(q) - 2), "p_slope": r.pvalue})
long.to_csv(os.path.join(ROOT, "data", "fig3_basin.csv"), index=False, encoding="utf-8-sig")
reg = pd.DataFrame(rows)
reg.to_csv(os.path.join(ROOT, "data", "fig3_basin_regression.csv"), index=False, encoding="utf-8-sig")

pd.set_option("display.width", 250)
print("点の数:", len(d)); print(d.Type.value_counts().to_string())
print("\n地域の型（行）× 流域の型（列）"); print(pd.crosstab(d.RegionType, d.Type, margins=True).to_string())
print("\n地域の型と一致する点の割合:", round((d.RegionType == d.Type).mean(), 3))
print(reg.round(3).to_string(index=False))
o = d[d.Type == "4"]
print("\n=== その他（4）:", len(o)); print(o.Label.value_counts().to_string())
print(o.groupby(["Region", "Crop"]).size().sort_values(ascending=False).head(20).to_string())
