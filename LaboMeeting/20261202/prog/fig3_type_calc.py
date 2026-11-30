# -*- coding: utf-8 -*-
"""
fig3_type_calc.py : 経済応答の型（tab_response_type の色）ごとに、Nelson et al. (2014) Fig. 3 と同じ回帰（指標 = a + b × YEXO）を求める。
  入力 : ../data/tab_response_type.csv（地域 × 作物区分の型。列 Type2）
         ../../../OneTime/20261126/data/fig_ts_region.csv（2050 年の YEXO, YTOT, AREA, PRICE, PROD, TRSH, CONS [%]）
  点   : 地域 × 作物区分（2050 年、RCP7.0 − NoCC、オゾンなし）。型が A, 1, B, 2, M, 3 のマスだけ使う
         （E しきい値の境目、4 その他、F 生産なし は使わない）
  回帰 : 型 × 指標ごとに最小二乗。指標 = YTOT, AREA, PROD, TRSH, CONS, PRICE（Nelson の Fig. 3 と同じ 6 つ）
  出力 : ../data/fig3_type.csv（Region, Crop, Type2, Variable, YEXO, value）
         ../data/fig3_type_regression.csv（Type2, Variable, n, intercept, slope, r2, p_intercept, p_slope）
  外れ値の除外：TRIM = True のとき、型 × 指標ごとに、YEXO と指標のどちらかが その型・指標の点の 5% 点未満 または 95% 点より
    大きい点を回帰から除く（列 Trim = True）。地域 × 作物では型ごとの点が 6〜22 個と少なく、除くと回帰が成り立たない型が出るため、
    TRIM = False（除かない）にしている（2026-11-27）。流域の版（fig3_basin_calc.py）は除いている
"""
import os
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ONE = os.path.normpath(os.path.join(ROOT, "..", "..", "OneTime"))
TYPES = ["A", "1", "B", "2", "M", "3"]
VARS = ["YTOT", "AREA", "PROD", "TRSH", "CONS", "PRICE"]

t = pd.read_csv(os.path.join(ROOT, "data", "tab_response_type.csv"), encoding="utf-8-sig", dtype={"Type2": str})
t = t[t.Type2.isin(TYPES)][["Region", "Crop", "Type2"]]
ts = pd.read_csv(os.path.join(ONE, "20261126", "data", "fig_ts_region.csv"), encoding="utf-8-sig")
ts = ts[ts.Year == 2050].pivot_table(index=["Region", "Crop"], columns="Variable", values="value").reset_index()
d = t.merge(ts, on=["Region", "Crop"])
long = d.melt(id_vars=["Region", "Crop", "Type2", "YEXO"], value_vars=VARS, var_name="Variable")

TRIM = False
long["Trim"] = False
for (ty, v), g in (long.groupby(["Type2", "Variable"]) if TRIM else []):
    lo_x, hi_x = g.YEXO.quantile([0.05, 0.95]); lo_y, hi_y = g.value.quantile([0.05, 0.95])
    long.loc[g.index, "Trim"] = (g.YEXO < lo_x) | (g.YEXO > hi_x) | (g.value < lo_y) | (g.value > hi_y)
rows = []
for ty in TYPES:
    for v in VARS:
        q0 = long[(long["Type2"] == ty) & (long.Variable == v)].dropna(subset=["value"])
        q = q0[~q0.Trim]
        if len(q) < 3:
            continue
        r = stats.linregress(q.YEXO, q.value)
        ti = r.intercept / r.intercept_stderr
        rows.append({"Type2": ty, "Variable": v, "n_all": len(q0), "n": len(q), "intercept": r.intercept, "slope": r.slope,
                     "r2": r.rvalue ** 2, "p_intercept": 2 * stats.t.sf(abs(ti), len(q) - 2), "p_slope": r.pvalue})
long.to_csv(os.path.join(ROOT, "data", "fig3_type.csv"), index=False, encoding="utf-8-sig")
reg = pd.DataFrame(rows)
reg.to_csv(os.path.join(ROOT, "data", "fig3_type_regression.csv"), index=False, encoding="utf-8-sig")
print(reg.round(3).to_string(index=False))
