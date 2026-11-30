# -*- coding: utf-8 -*-
"""
tab_response_type_calc.py : 地域 × 作物区分ごとに、2050 年の経済応答を 4 つの型に分ける（AIM-ALPHA、RCP7.0 − NoCC）。
  入力 : ../../../OneTime/20261126/data/fig_ts_region.csv（YEXO, AREA, PRICE, PROD, TRSH, CONS [%]。2050 年）
         ../../../OneTime/20261125/data/fig3_alpha_region.csv（国 × 流域・国の値。回帰に使う）
  出力 : ../data/tab_response_type.csv（Region, Crop, 各指標, Type, 回帰の結果）
  型の決め方（2026-11-27 改定 2。生産量・消費量の条件としきい値 S を外し、しきい値は T だけにした）
    T = TRSH_T（1 %ポイント）：純輸入（TRSH）。TRSH ≥ T = 増、TRSH ≤ −T = 減、|TRSH| < T = ほぼ変わらない
    収量↑（YEXO ≥ 0）
      A 増狭出：TRSH ≤ −T
      B 増狭入：TRSH ≥ T
      1 増狭- ：|TRSH| < T、AREA < 0、PRICE < 0
    収量↓（YEXO < 0）
      M 減広入：TRSH ≥ T、AREA > 0
      3 減狭入：TRSH ≥ T、AREA ≤ 0
      2 減広- ：|TRSH| < T、AREA > 0、PRICE > 0
    上のどれにも当てはまらない = 4 その他、YEXO が無い（生産なし）= F
    （改定前の S = max(1, 0.5 × |YEXO|) による |PROD|・|CONS| の条件を外しても、型 1〜3・A・B・M のマスは変わらない。
      境目として手で寄せていた BRA・OSD、CHN・SGC、SSA・CGR はそのまま寄せた先の型に入り、SEA・SGC はその他から 2 に移る。
      手で寄せる E は使わない。列 Type も Type2 と同じ値にした）
    型 3 の根拠：列 Ok3（AREA と PRICE の切片 < 0、TRSH の切片 > 0、いずれも p < 0.05）
  回帰（型 3 の根拠）：その地域・作物区分の点で、指標 = a + b × YEXO を最小二乗で求める（OneTime/20261125 の fig3 と同じ点）
    AREA は国 × 流域の点、PRICE・TRSH は国の点。切片 a の t 検定の p 値も出す
"""
import os
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ONE = os.path.normpath(os.path.join(ROOT, "..", "..", "OneTime"))
CROPS = ["WHT", "RIC", "CGR", "OSD", "SGC", "VFN", "OCR"]

ts = pd.read_csv(os.path.join(ONE, "20261126", "data", "fig_ts_region.csv"), encoding="utf-8-sig")
ts = ts[(ts.Year == 2050) & ts.Crop.isin(CROPS)].pivot_table(index=["Region", "Crop"], columns="Variable", values="value").reset_index()

TRSH_T = 1.0
def typ(r):
    y = r.YEXO
    if pd.isna(y):
        return "F"
    if y >= 0:
        if r.TRSH <= -TRSH_T:
            return "A"
        if r.TRSH >= TRSH_T:
            return "B"
        return "1" if (r.AREA < 0 and r.PRICE < 0) else "4"
    if r.TRSH >= TRSH_T:
        return "M" if r.AREA > 0 else "3"
    if r.TRSH <= -TRSH_T:
        return "4"
    return "2" if (r.AREA > 0 and r.PRICE > 0) else "4"
ts["Type"] = ts.apply(typ, axis=1)

p = pd.read_csv(os.path.join(ONE, "20261125", "data", "fig3_alpha_region.csv"), encoding="utf-8-sig")
p = p[p.Crop.isin(CROPS)]
def reg(region, crop, var, level):
    q = p[(p.Region == region) & (p.Crop == crop) & (p.Level == level)]
    if not {"YEXO", var} <= set(q.Variable):
        return 0, np.nan, np.nan, np.nan
    q = q.pivot_table(index=["Country", "Basin"], columns="Variable", values="value").dropna(subset=["YEXO", var]) \
        if level == "basin" else \
        q.pivot_table(index=["Country"], columns="Variable", values="value").dropna(subset=["YEXO", var])
    n = len(q)
    if n < 3 or q.YEXO.std() < 1e-3:
        return n, np.nan, np.nan, np.nan
    r = stats.linregress(q.YEXO, q[var])
    t = r.intercept / r.intercept_stderr
    return n, r.intercept, r.slope, 2 * stats.t.sf(abs(t), n - 2)
rows = []
for _, r in ts.iterrows():
    d = {}
    for var, lev in [("AREA", "basin"), ("PRICE", "country"), ("TRSH", "country")]:
        n, a, b, pv = reg(r.Region, r.Crop, var, lev)
        d.update({f"n_{var}": n, f"a_{var}": a, f"b_{var}": b, f"p_{var}": pv})
    rows.append(d)
o = pd.concat([ts.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
o["Type2"] = o["Type"]
def label(r):
    if pd.isna(r.YEXO):
        return "なし"
    a = "広" if r.AREA > 0 else "狭"
    t = "入" if r.TRSH >= TRSH_T else ("出" if r.TRSH <= -TRSH_T else "-")
    return ("増" if r.YEXO >= 0 else "減") + a + t
o["Label"] = o.apply(label, axis=1)
o["Near"] = ""   # 手で寄せる境目（E）は使わなくなった（2026-11-27）
o["Ok3"] = (o.a_AREA < 0) & (o.p_AREA < 0.05) & (o.a_PRICE < 0) & (o.p_PRICE < 0.05) & (o.a_TRSH > 0) & (o.p_TRSH < 0.05)
o.to_csv(os.path.join(ROOT, "data", "tab_response_type.csv"), index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
print(o.pivot_table(index="Crop", columns="Region", values="Type", aggfunc="first").loc[CROPS].to_string())
print(o.Type.value_counts().sort_index().to_string())
c = ["Region", "Crop", "YEXO", "AREA", "PRICE", "PROD", "TRSH", "CONS"]
print("\n=== Type 4"); print(o[o.Type == "4"][c].round(2).to_string(index=False))
print("\n=== Type 3"); print(o[o.Type == "3"][c + ["n_AREA", "a_AREA", "p_AREA", "n_PRICE", "a_PRICE", "p_PRICE", "a_TRSH", "p_TRSH"]].round(3).to_string(index=False))
print("\n=== Type2")
for t in ["A", "B", "M", "F", "4"]:
    print(t, ", ".join(f"{a}-{b}" for a, b in o[o.Type2 == t][["Region", "Crop"]].values))
print("\n=== Type2 x Label")
print(o.groupby(["Type2", "Label"]).size().to_string())
