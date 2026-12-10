# -*- coding: utf-8 -*-
"""
04_check_pop.py : 図4.17 の人口の求め方の検証（2026-12-08）
  逆算人口（cal_load × 10^6 / calPc_load、13 品目の和、Baseline）と GDX の pop_load [百万人] を比べ、
  一人当たりカロリー摂取量と変化量の差 D がどの程度一致するかを確かめる
  入力 : all_scenario_World.gdx、../define/cty_reg_map_AgMIP17.csv、../data/figO3_kcal_reg13.csv
"""
import os, pandas as pd, numpy as np, gams.transfer as gt, gamspy_base
HERE = os.path.dirname(os.path.abspath(__file__))
GDX = os.path.normpath(os.path.join(HERE, "..", "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
S = {"Baseline": "SSP2_BaU_CS_NoCC_woO3", "RCP7.0": "SSP2_BaU_CS_RCP70_woO3",
     "Baseline_ozone": "SSP2_BaU_CS_NoCC_wO3", "RCP7.0_ozone": "SSP2_BaU_CS_RCP70_wO3"}; INV = {v: k for k, v in S.items()}
ITEMS = ["wht","rce","mze","crl","ocr","sgr","str","pls","nut","vgt","frt","stm","spc"]
REG13 = ["USA","CAN","BRA","OSA","EUR","FSU","MEN","SSA","CHN","IND","SEA","OAS","ANZ"]; YR = "2050"
m = pd.read_csv(os.path.join(HERE, "..", "define", "cty_reg_map_AgMIP17.csv")); m.columns = ["cty", "reg"][:len(m.columns)] + list(m.columns[2:])
m = m[m.reg.isin(REG13)].drop_duplicates("cty"); REG = dict(zip(m.cty, m.reg))
c = gt.Container(system_directory=gamspy_base.directory); c.read(GDX, symbols=["cal_load", "calPc_load", "pop_load"])
def rec(n):
    d = c[n].records.copy(); d.columns = [str(x) for x in d.columns]
    for k in d.columns[:-1]: d[k] = d[k].astype(str)
    d = d[d.SCENARIO.isin(S.values()) & (d.Y == YR)].copy(); d["s"] = d.SCENARIO.map(INV); return d
cal = rec("cal_load"); cal = cal[cal.c.isin(ITEMS)]; cpc = rec("calPc_load"); cpc = cpc[cpc.c.isin(ITEMS)]; pop = rec("pop_load")
ct = cal.groupby(["cty", "s"]).value.sum()
popI = (ct * 1e6 / cpc.groupby(["cty", "s"]).value.sum()).unstack()          # 逆算人口 [人]
popP = pop.set_index(["cty", "s"]).value.unstack() * 1e6                       # pop_load [人]
print("pop_load のシナリオ間の最大相対差:", float((popP.max(1) / popP.min(1) - 1).max()))
print("逆算人口のシナリオ間の最大相対差:", float((popI.max(1) / popI.min(1) - 1).max()))
cmp = pd.DataFrame({"inv": popI["Baseline"], "pop": popP["Baseline"]})
cmp["reg"] = cmp.index.map(REG); cmp = cmp[cmp.reg.notna()]
cmp["rel"] = cmp.inv / cmp["pop"] - 1
print("13 地域の国数:", len(cmp), " 逆算のみ:", int(cmp["pop"].isna().sum()), " pop_load のみ:", int(cmp.inv.isna().sum()))
print("国の相対差 |逆算/pop_load−1| の最大:", float(cmp.rel.abs().max()))
print(cmp.reindex(cmp.rel.abs().sort_values(ascending=False).index).head(5))
print("pop_load のみの国:", cmp[cmp.inv.isna()][["reg","pop"]].assign(pop=lambda d: d["pop"]/1e6).round(2).to_dict("index"))
kr = cal[cal.cty.isin(REG)].assign(reg=lambda d: d.cty.map(REG)).groupby(["reg", "s"]).value.sum().unstack() * 1e6
pr_inv = cmp.groupby("reg").inv.sum(); pr_pop = cmp.groupby("reg")["pop"].sum()
out = {}
for lab, pr in [("inv", pr_inv), ("pop", pr_pop)]:
    x = kr.div(pr, axis=0) / 365
    out[lab] = pd.DataFrame({"x_Base": x["Baseline"], "D": (x["RCP7.0_ozone"] - x["Baseline_ozone"]) - (x["RCP7.0"] - x["Baseline"])})
t = pd.DataFrame({"pop_inv_M": pr_inv / 1e6, "pop_load_M": pr_pop / 1e6, "x_inv": out["inv"].x_Base, "x_pop": out["pop"].x_Base,
                  "D_inv": out["inv"].D, "D_pop": out["pop"].D}).reindex(REG13)
t["pop_rel%"] = (t.pop_inv_M / t.pop_load_M - 1) * 100; t["D_diff"] = t.D_pop - t.D_inv
f = pd.read_csv(os.path.join(HERE, "..", "data", "figO3_kcal_reg13.csv")).set_index("reg")
t["D_fig"] = f.D.reindex(REG13)
pd.set_option("display.width", 220); print(t.round(4))
t.to_csv(os.path.join(HERE, "..", "data", "check_pop_reg13.csv"))
