# -*- coding: utf-8 -*-
"""
00_calc_all.py : 最終報告 第4章の図に使う数値を AIM-ALPHA の GDX から作る（2026-12-08）
  入力 : ../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA）
         ../define/cty_reg_map_AgMIP17.csv（国 → AgMIP の地域。13 地域を使う）
  シナリオ（第3章 表3.1）:
    Baseline       = SSP2_BaU_CS_NoCC_woO3    RCP7.0       = SSP2_BaU_CS_RCP70_woO3
    Baseline_ozone = SSP2_BaU_CS_NoCC_wO3     RCP7.0_ozone = SSP2_BaU_CS_RCP70_wO3
  作物 7 区分 : WHT=wht, RIC=rce, CGR=mze+crl, OSD=ocr, SGC=sgr, VFN=str+pls+nut+vgt+frt, OCR=stm+spc
               （13 品目の合計 = AgMIP の CRP。エネルギー作物 ecr は含まない）
  変数の定義（12/2 の nelson_item_basin_calc.py と同じ）:
    YEXO  外生収量 = yldWat を 2015 年・Baseline の収穫面積 qlHarvWat で重み付けた平均 [t/ha]
    AREA  収穫面積 = qlHarvWat の和 [1000 ha]、PROD 生産量 = qsBas の和 [1000 t]、YTOT = PROD / AREA
    PRICE 生産者価格 = pp をそのシナリオ・その年の生産量 qs で重み付けた平均 [USD/t]（国の値）
    CONS  消費量 = qd の和 [1000 t]（国の値）
    TRSH  純輸入量の変化 = (純輸入_比較 − 純輸入_基準) / 生産量_基準 × 100 [%ポイント]、純輸入 = qm − qe
    KCAL  作物由来のカロリー摂取量 = cal_load の和 [million kcal/年]
  出力（../data/）:
    fig1_ts_world.csv           ① 世界の 5 指標（Year, Scenario, Var, value）
    fig2_crop_basin_country.csv ② 作物 7 区分 × 流域（YEXO, AREA, PROD）・国（PRICE, CONS, TRSH）の変化率（2050 年、RCP7.0 − Baseline）
    fig3_kcal_world.csv         ③ 世界の作物 7 区分別カロリー摂取量（5 年ごと、Baseline・RCP7.0）
    fig3_kcal_world_pc.csv      ③ 世界の作物 7 区分別の一人当たりカロリー摂取量 [kcal/人/日]（2026-12-08 追加）
    fig3_kcal_reg_pc.csv        ③ AgMIP 13 地域 × 作物 7 区分の一人当たりカロリー摂取量 [kcal/人/日]（2026-12-09 追加）
    fig4_kcal_cty.csv           ④ 国別の一人当たりカロリー摂取量（作物由来）の変化率（2050 年）
    fig5_item_basin.csv         ⑤ 国 × 流域 × 13 品目の 7 指標（YEXO, YTOT, AREA, PROD, TRSH, CONS, PRICE）
    fig6_decomp_reg13.csv       ⑥ 生産量変化の要因分解（AgMIP 13 地域、4 品目の重量）
    figO1_yexo_basin.csv        オゾン1 作物 5 区分 × 流域の外生収量の変化率（オゾンなし・あり・差）
    figO2_price_reg13.csv       オゾン2 13 地域 × 作物 5 区分の生産者価格の変化率の差
    figO3_kcal_reg13.csv        オゾン3 13 地域の作物由来の一人当たりカロリー摂取量 [kcal/人/日] と気候変動による変化量の差（2026-12-08 変更）
"""
import os, numpy as np, pandas as pd, gams.transfer as gt, gamspy_base

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
OUT = os.path.join(ROOT, "data")
S = {"Baseline": "SSP2_BaU_CS_NoCC_woO3", "RCP7.0": "SSP2_BaU_CS_RCP70_woO3",
     "Baseline_ozone": "SSP2_BaU_CS_NoCC_wO3", "RCP7.0_ozone": "SSP2_BaU_CS_RCP70_wO3"}
INV = {v: k for k, v in S.items()}
YR, BASE = "2050", "2015"
CROP7 = {"wht": "WHT", "rce": "RIC", "mze": "CGR", "crl": "CGR", "ocr": "OSD", "sgr": "SGC",
         "str": "VFN", "pls": "VFN", "nut": "VFN", "vgt": "VFN", "frt": "VFN", "stm": "OCR", "spc": "OCR"}
ITEMS = list(CROP7)
REG13 = ["CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
m = pd.read_csv(os.path.join(ROOT, "define", "cty_reg_map_AgMIP17.csv"), encoding="utf-8-sig")
REG = m[m.reg.isin(REG13)].set_index("cty").reg

c = gt.Container(system_directory=gamspy_base.directory)
SYM = ["yldWat_load", "qlHarvWat_load", "qsBas_load", "qs_load", "qd_load", "qm_load", "qe_load", "pp_load", "cal_load", "calPc_load"]
c.read(GDX, symbols=SYM)
R = {}
for n in SYM:
    d = c[n].records.copy(); d.columns = [str(x) for x in d.columns]
    for k in d.columns[:-1]: d[k] = d[k].astype(str)
    d = d[d.SCENARIO.isin(S.values()) & d.c.isin(ITEMS)].copy()
    d["s"] = d.SCENARIO.map(INV); d["crop"] = d.c.map(CROP7)
    R[n] = d.drop(columns="SCENARIO")
print("loaded")

# 外生収量の重み：2015 年・Baseline の収穫面積
a0 = R["qlHarvWat_load"]; a0 = a0[(a0.Y == BASE) & (a0.s == "Baseline")][["c", "bas", "cty", "wat", "value"]].rename(columns={"value": "w"})
yl = R["yldWat_load"].merge(a0, on=["c", "bas", "cty", "wat"]); yl["yw"] = yl.value * yl.w

def yexo(keys):
    g = yl.groupby(keys + ["s", "Y"])[["yw", "w"]].sum()
    return (g.yw / g.w).rename("value")
def ssum(n, keys):
    return R[n].groupby(keys + ["s", "Y"]).value.sum()
def price(keys):
    p = R["pp_load"].merge(R["qs_load"][["s", "c", "cty", "Y", "value"]], on=["s", "c", "cty", "Y"], suffixes=("_p", "_q"))
    p["pq"] = p.value_p * p.value_q
    g = p.groupby(keys + ["s", "Y"])[["pq", "value_q"]].sum()
    return (g.pq / g.value_q).replace([np.inf, -np.inf], np.nan).dropna()
def netimp(keys):
    q = pd.concat([R["qm_load"].assign(v=lambda d: d.value), R["qe_load"].assign(v=lambda d: -d.value)])
    return q.groupby(keys + ["s", "Y"]).v.sum()
def pct(x, a, b, y=YR):   # (b / a − 1) × 100（x は index に s, Y を含む Series）
    x = x.xs(y, level="Y").unstack("s")
    return ((x[b] / x[a] - 1) * 100).replace([np.inf, -np.inf], np.nan)

# ---------------- ① 世界の 5 指標（13 品目の合計、5 年ごと）
ts = pd.concat({"YEXO": yexo([]), "PRICE": price([]), "AREA": ssum("qlHarvWat_load", []),
                "PROD": ssum("qsBas_load", []), "CONS": ssum("qd_load", [])}, names=["Var"]).reset_index()
ts.columns = ["Var", "Scenario", "Year", "value"]
ts[ts.Scenario.isin(["Baseline", "RCP7.0"])].to_csv(os.path.join(OUT, "fig1_ts_world.csv"), index=False)

# ---------------- ② 作物 7 区分 × 流域・国（2050、RCP7.0 / Baseline）
def crop_level(a, b, crops=None):
    kb, kc = ["crop", "cty", "bas"], ["crop", "cty"]
    out = []
    A, P = ssum("qlHarvWat_load", kb), ssum("qsBas_load", kb)
    for v, x in [("YEXO", yexo(kb)), ("AREA", A), ("PROD", P)]:
        out.append(pct(x, a, b).rename("value").reset_index().assign(Var=v, Level="basin"))
    for v, x in [("PRICE", price(kc)), ("CONS", ssum("qd_load", kc))]:
        out.append(pct(x, a, b).rename("value").reset_index().assign(Var=v, Level="country"))
    M = netimp(kc).xs(YR, level="Y").unstack("s"); Q = ssum("qs_load", kc).xs(YR, level="Y").unstack("s")
    M = M.reindex(Q.index).fillna(0)
    t = ((M[b] - M[a]) / Q[a] * 100).replace([np.inf, -np.inf], np.nan)
    out.append(t.rename("value").reset_index().assign(Var="TRSH", Level="country"))
    d = pd.concat(out).dropna(subset=["value"])
    d["Region"] = d.cty.map(REG)
    return d[d.Region.notna()]
f2 = crop_level("Baseline", "RCP7.0")
f2.to_csv(os.path.join(OUT, "fig2_crop_basin_country.csv"), index=False)

# ---------------- ③ 世界のカロリー摂取量（作物 7 区分）
k = ssum("cal_load", ["crop"]).reset_index(); k.columns = ["crop", "Scenario", "Year", "value"]
k[k.Scenario.isin(["Baseline", "RCP7.0"]) & k.Year.astype(int).between(2015, 2050)].to_csv(os.path.join(OUT, "fig3_kcal_world.csv"), index=False)
# 世界の一人当たりカロリー摂取量 [kcal/人/日]（2026-12-08 追加、図4.13 用）
#   人口 = 国の cal_load の和 × 10^6 / calPc_load の和（カロリーが出力されている国のみ、年ごと、Baseline）
_ct = R["cal_load"].groupby(["cty", "s", "Y"]).value.sum(); _cp = R["calPc_load"].groupby(["cty", "s", "Y"]).value.sum()
_pop = (_ct * 1e6 / _cp).xs("Baseline", level="s").groupby("Y").sum()
kp3 = k.copy(); kp3["value"] = kp3.value * 1e6 / kp3.Year.map(_pop) / 365
kp3[kp3.Scenario.isin(["Baseline", "RCP7.0"]) & kp3.Year.astype(int).between(2015, 2050)].to_csv(os.path.join(OUT, "fig3_kcal_world_pc.csv"), index=False)
# 地域別（AgMIP 13 地域）の一人当たりカロリー摂取量 [kcal/人/日]（2026-12-09 追加、図4.13 の地域別パネル用）
_popr = (_ct * 1e6 / _cp).xs("Baseline", level="s").reset_index(); _popr["reg"] = _popr.cty.map(REG)
_popr = _popr.dropna(subset=["reg"]).groupby(["reg", "Y"]).value.sum()
_kr = R["cal_load"].assign(reg=R["cal_load"].cty.map(REG)).dropna(subset=["reg"]).groupby(["reg", "crop", "s", "Y"]).value.sum().reset_index()
_kr["value"] = _kr.value * 1e6 / [_popr[(g, y)] for g, y in zip(_kr.reg, _kr.Y)] / 365
_kr.columns = ["reg", "crop", "Scenario", "Year", "value"]
_kr[_kr.Scenario.isin(["Baseline", "RCP7.0"]) & _kr.Year.astype(int).between(2015, 2050)].to_csv(os.path.join(OUT, "fig3_kcal_reg_pc.csv"), index=False)

# ---------------- ④ 国別の一人当たりカロリー摂取量（作物由来）
kp = R["calPc_load"].groupby(["cty", "s", "Y"]).value.sum()
f4 = pct(kp, "Baseline", "RCP7.0").rename("pct").reset_index()
f4["kcal_ref_day"] = kp.xs(YR, level="Y").unstack("s")["Baseline"].reindex(f4.cty).values / 365
f4.dropna().to_csv(os.path.join(OUT, "fig4_kcal_cty.csv"), index=False)

# ---------------- ⑤ 国 × 流域 × 13 品目（12/2 と同じ定義）
R2 = {n: d.assign(crop=d.c) for n, d in R.items()}
R_bak, R = R, R2
yl = R["yldWat_load"].merge(a0, on=["c", "bas", "cty", "wat"]); yl["yw"] = yl.value * yl.w
f5 = crop_level("Baseline", "RCP7.0")
kb = ["crop", "cty", "bas"]
P, A = ssum("qsBas_load", kb), ssum("qlHarvWat_load", kb)
yt = pct((P / A).replace([np.inf, -np.inf], np.nan).dropna(), "Baseline", "RCP7.0").rename("value").reset_index()
f5 = pd.concat([f5, yt.assign(Var="YTOT", Level="basin", Region=yt.cty.map(REG))])
bas = f5[f5.Level == "basin"].pivot_table(index=["Region", "cty", "bas", "crop"], columns="Var", values="value").reset_index()
cty = f5[f5.Level == "country"].pivot_table(index=["cty", "crop"], columns="Var", values="value").reset_index()
f5w = bas.merge(cty, on=["cty", "crop"], how="left").rename(columns={"cty": "Country", "bas": "Basin", "crop": "Item"})
f5w.to_csv(os.path.join(OUT, "fig5_item_basin.csv"), index=False)
R = R_bak
yl = R["yldWat_load"].merge(a0, on=["c", "bas", "cty", "wat"]); yl["yw"] = yl.value * yl.w

# ---------------- ⑥ 要因分解（decomp_prod_reg13_calc.py と同じ。4 品目の重量、AgMIP 13 地域）
C4 = ["wht", "rce", "mze", "crl", "ocr"]
def agg6(n):
    d = R[n]; d = d[(d.Y == YR) & d.c.isin(C4) & d.s.isin(["Baseline", "RCP7.0"])].copy()
    d["reg"] = d.cty.map(REG); d = d[d.reg.notna()]
    g = d.groupby(["reg", "s"]).value.sum().unstack(); g.loc["World"] = d.groupby("s").value.sum()
    return g[["Baseline", "RCP7.0"]].set_axis(["r", "c"], axis=1)
P, A, Pq, D = agg6("qsBas_load"), agg6("qlHarvWat_load"), agg6("qs_load"), agg6("qd_load")
M = agg6("qm_load") - agg6("qe_load"); Y = P / A; L = (P.c - P.r) / np.log(P.c / P.r)
f6 = pd.DataFrame({"dP_pct": (P.c / P.r - 1) * 100, "Y_contrib": L * np.log(Y.c / Y.r) / P.r * 100,
                   "A_contrib": L * np.log(A.c / A.r) / P.r * 100, "dD_pct": (D.c / D.r - 1) * 100,
                   "P_contrib_D": (Pq.c - Pq.r) / D.r * 100, "M_contrib_D": (M.c - M.r) / D.r * 100,
                   "resid_D": ((D.c - D.r) - (Pq.c - Pq.r) - (M.c - M.r)) / D.r * 100})
f6.index.name = "Region"; f6.round(5).to_csv(os.path.join(OUT, "fig6_decomp_reg13.csv"))

# ---------------- オゾン1 外生収量（作物 5 区分 × 流域）
C5 = ["WHT", "RIC", "CGR", "OSD", "SGC"]
ye = yexo(["crop", "cty", "bas"])
o1 = pd.DataFrame({"noO3": pct(ye, "Baseline", "RCP7.0"), "O3": pct(ye, "Baseline_ozone", "RCP7.0_ozone")})
o1["diff"] = o1.O3 - o1.noO3
o1 = o1.reset_index(); o1[o1.crop.isin(C5)].dropna().to_csv(os.path.join(OUT, "figO1_yexo_basin.csv"), index=False)

# ---------------- オゾン2 生産者価格（13 地域 × 作物 5 区分）
for n in R: R[n]["reg"] = R[n].cty.map(REG)
pr = price(["reg", "crop"])
o2 = pd.DataFrame({"noO3": pct(pr, "Baseline", "RCP7.0"), "O3": pct(pr, "Baseline_ozone", "RCP7.0_ozone")})
o2["diff"] = o2.O3 - o2.noO3
o2 = o2.reset_index(); o2[o2.crop.isin(C5)].to_csv(os.path.join(OUT, "figO2_price_reg13.csv"), index=False)

# ---------------- オゾン3 一人当たりカロリー摂取量（作物由来、13 地域）の気候変動による変化量の差（2026-12-08 変更）
#   一人当たり = 地域の cal_load の和 / 地域の人口 / 365 [kcal/人/日]。国の人口 = cal_load × 10^6 / calPc_load（13 品目の和、シナリオ間で同じ）
#   D = (RCP7.0_ozone − Baseline_ozone) − (RCP7.0 − Baseline)（式(4.9)）
cp = R["calPc_load"][R["calPc_load"].Y == YR]
ct = R["cal_load"][R["cal_load"].Y == YR].groupby(["cty", "s"]).value.sum()
pop = (ct * 1e6 / cp.groupby(["cty", "s"]).value.sum()).xs("Baseline", level="s")
popr = pop.groupby(pop.index.map(REG)).sum()
kr = R["cal_load"][R["cal_load"].Y == YR].groupby(["reg", "s"]).value.sum().unstack()
x = kr.mul(1e6).div(popr, axis=0) / 365
o3 = pd.DataFrame({"Baseline": x["Baseline"], "RCP7.0": x["RCP7.0"], "Baseline_ozone": x["Baseline_ozone"], "RCP7.0_ozone": x["RCP7.0_ozone"]})
o3["dx"] = o3["RCP7.0"] - o3["Baseline"]; o3["dx_ozone"] = o3["RCP7.0_ozone"] - o3["Baseline_ozone"]; o3["D"] = o3.dx_ozone - o3.dx
o3.index.name = "reg"; o3.reset_index().to_csv(os.path.join(OUT, "figO3_kcal_reg13.csv"), index=False)
pd.set_option("display.width", 200)
print(o3.round(2))
