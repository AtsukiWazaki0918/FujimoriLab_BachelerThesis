# -*- coding: utf-8 -*-
"""
01_summary_for_text.py : 第4章の本文に書く数値をまとめる（2026-12-08）
  入力 : ../data/*.csv（00_calc_all.py の出力）と GDX（作物 7 区分の世界の変化率のみ）
  出力 : ../data/summary_*.csv と標準出力
"""
import os, numpy as np, pandas as pd, gams.transfer as gt, gamspy_base
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
r = lambda f: pd.read_csv(os.path.join(D, f))
# ① 世界の推移
t = r("fig1_ts_world.csv").pivot_table(index=["Var", "Year"], columns="Scenario", values="value")
t["pct"] = (t["RCP7.0"] / t["Baseline"] - 1) * 100
print("== fig4.1\n", t.round(3).to_string())
# ② 地域の中央値・範囲
f2 = r("fig2_crop_basin_country.csv")
g = f2.groupby(["crop", "Var", "Region"]).value.agg(["median", "min", "max", "count"]).round(2)
g.to_csv(os.path.join(D, "summary_fig2_region.csv"))
print("== fig4.2-4.8 median by region")
print(f2.groupby(["crop", "Var", "Region"]).value.median().unstack("Region").round(1).to_string())
print(f2.groupby(["crop", "Var"]).value.describe(percentiles=[.5]).round(1).to_string())
print("== share of basins with YEXO<0 by crop/region")
y = f2[f2.Var == "YEXO"]; print((y.assign(neg=y.value < 0).groupby(["crop", "Region"]).neg.mean() * 100).unstack().round(0).to_string())
# 世界の作物 7 区分の変化率（GDX）
G = os.path.normpath(os.path.join(HERE, "..", "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
S = {"SSP2_BaU_CS_NoCC_woO3": "B", "SSP2_BaU_CS_RCP70_woO3": "R"}
CROP7 = {"wht": "WHT", "rce": "RIC", "mze": "CGR", "crl": "CGR", "ocr": "OSD", "sgr": "SGC", "str": "VFN", "pls": "VFN",
         "nut": "VFN", "vgt": "VFN", "frt": "VFN", "stm": "OCR", "spc": "OCR"}
c = gt.Container(system_directory=gamspy_base.directory)
c.read(G, symbols=["yldWat_load", "qlHarvWat_load", "qsBas_load", "qs_load", "qd_load", "pp_load"])
R = {}
for n in ["yldWat_load", "qlHarvWat_load", "qsBas_load", "qs_load", "qd_load", "pp_load"]:
    d = c[n].records.copy(); d.columns = [str(x) for x in d.columns]
    for k in d.columns[:-1]: d[k] = d[k].astype(str)
    d = d[d.SCENARIO.isin(S) & d.c.isin(CROP7)]; d["s"] = d.SCENARIO.map(S); d["crop"] = d.c.map(CROP7); R[n] = d
a0 = R["qlHarvWat_load"]; a0 = a0[(a0.Y == "2015") & (a0.s == "B")][["c", "bas", "cty", "wat", "value"]].rename(columns={"value": "w"})
yl = R["yldWat_load"].merge(a0, on=["c", "bas", "cty", "wat"]); yl["yw"] = yl.value * yl.w
y50 = lambda d: d[d.Y == "2050"]
out = {}
g = y50(yl).groupby(["crop", "s"])[["yw", "w"]].sum(); out["YEXO"] = (g.yw / g.w).unstack()
for v, n in [("AREA", "qlHarvWat_load"), ("PROD", "qsBas_load"), ("CONS", "qd_load")]:
    out[v] = y50(R[n]).groupby(["crop", "s"]).value.sum().unstack()
p = y50(R["pp_load"]).merge(y50(R["qs_load"])[["s", "c", "cty", "value"]], on=["s", "c", "cty"], suffixes=("_p", "_q"))
p["pq"] = p.value_p * p.value_q; g = p.groupby(["crop", "s"])[["pq", "value_q"]].sum(); out["PRICE"] = (g.pq / g.value_q).unstack()
w = pd.DataFrame({k: (v.R / v.B - 1) * 100 for k, v in out.items()})
w.to_csv(os.path.join(D, "summary_fig2_world_crop.csv")); print("== world by crop 2050 (%)\n", w.round(2))
# ⑤ 回帰
f5 = r("fig5_item_basin.csv"); rows = []
for v in ["YTOT", "PRICE", "AREA", "PROD", "CONS", "TRSH"]:
    q = f5[["YEXO", v]].dropna()
    for grp, m in [("all", q.YEXO == q.YEXO), ("inc", q.YEXO > 0), ("dec", q.YEXO < 0)]:
        x, yv = q.YEXO[m], q[v][m]; b, a = np.polyfit(x, yv, 1); r2 = np.corrcoef(x, yv)[0, 1] ** 2
        rows.append([v, grp, b, a, r2, len(x)])
reg = pd.DataFrame(rows, columns=["Var", "group", "b", "a", "R2", "n"]); reg.to_csv(os.path.join(D, "summary_fig4-9_regression.csv"), index=False)
print("== fig4.9\n", reg.round(3).to_string()); print(f5.YEXO.describe().round(2)); print((f5.YEXO > 0).mean(), (f5.YEXO < 0).mean())
# ③ カロリー
k = r("fig3_kcal_world.csv"); k["value"] /= 1e9
kt = k.pivot_table(index=["Year", "crop"], columns="Scenario", values="value")
print("== fig4.11\n", kt.round(3).to_string()); tot = k.groupby(["Year", "Scenario"]).value.sum().unstack(); tot["pct"] = (tot["RCP7.0"] / tot["Baseline"] - 1) * 100; print(tot.round(3))
s50 = kt.xs(2050, level="Year"); print((s50.div(s50.sum()) * 100).round(1)); print(((s50["RCP7.0"] / s50["Baseline"] - 1) * 100).round(2))
s15 = kt.xs(2015, level="Year"); print((s15.div(s15.sum()) * 100).round(1))
# ④ 国別
f4 = r("fig4_kcal_cty.csv"); m = pd.read_csv(os.path.join(HERE, "..", "define", "cty_reg_map_AgMIP17.csv"), encoding="utf-8-sig"); m = m[m.reg.isin(["CAN","USA","BRA","OSA","FSU","EUR","MEN","SSA","CHN","IND","SEA","OAS","ANZ"])].set_index("cty").reg
f4["reg"] = f4.cty.map(m)
print("== fig4.12\n", f4.pct.describe().round(2)); print(f4.sort_values("pct").head(8).round(2).to_string()); print(f4.sort_values("pct").tail(8).round(2).to_string())
print(f4.groupby("reg").pct.agg(["median", "min", "max", "count"]).round(2))
print("neg", (f4.pct < 0).sum(), "lt0.5", ((f4.pct >= 0) & (f4.pct < 0.5)).sum(), "0.5-1", ((f4.pct >= .5) & (f4.pct < 1)).sum(), "1-2", ((f4.pct >= 1) & (f4.pct < 2)).sum(), ">=2", (f4.pct >= 2).sum())
# ⑥
print("== fig4.10\n", r("fig6_decomp_reg13.csv").round(2).to_string())
# オゾン
o1 = r("figO1_yexo_basin.csv"); o1["reg"] = o1.cty.map(m)
print("== fig4.13\n", o1.groupby("crop")[["noO3", "O3", "diff"]].describe(percentiles=[.5]).round(2).T.to_string())
print(o1.groupby(["crop", "reg"])["diff"].median().unstack().round(2).to_string())
print("share diff<0", (o1.groupby("crop")["diff"].apply(lambda s: (s < 0).mean() * 100)).round(0))
print(o1.groupby("crop").apply(lambda d: ((d.noO3 > 0) != (d.O3 > 0)).sum()))
o2 = r("figO2_price_reg13.csv"); print("== fig4.14\n", o2.pivot(index="reg", columns="crop", values="diff").round(2).to_string())
print(o2.pivot(index="reg", columns="crop", values="noO3").round(2).to_string())
print("== fig4.15\n", r("figO3_kcal_reg13.csv").round(3).to_string())
