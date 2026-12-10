# -*- coding: utf-8 -*-
"""
03_calc_ts_region_crop.py : 4.1.1 に加える図の数値（地域別・作物別の生産者価格と収穫面積の推移）（2026-12-08）
  入力 : ../../OneTime/20261126/data/all_scenario_World.gdx、../define/cty_reg_map_AgMIP17.csv
  シナリオ : Baseline（SSP2_BaU_CS_NoCC_woO3）、RCP7.0（SSP2_BaU_CS_RCP70_woO3）。2015〜2050 年の 5 年ごと
  生産者価格 = pp を各シナリオ・各年の生産量 qs で重み付けた平均（式(3.4)、和の範囲を地域内の国・作物区分内の品目に限る）[USD/t]
  収穫面積   = qlHarvWat の和 [1000 ha]
  生産量     = qs の和 [1000 t]（2026-12-08 追加）
  消費量     = qd の和 [1000 t]（2026-12-08 追加）
  外生収量   = yldWat を 2015 年・Baseline の収穫面積で重み付けた平均（式(3.3)）[t/ha]（2026-12-08 追加）
  出力 : ../data/fig1b_ts_region.csv（AgMIP 13 地域、13 品目の合計）、../data/fig1c_ts_crop.csv（世界、作物 7 区分）
         列 = Var（YEXO / PRICE / AREA / PROD / CONS）, Unit（地域コードまたは作物区分）, Scenario, Year, value
"""
import os, pandas as pd, gams.transfer as gt, gamspy_base
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
S = {"SSP2_BaU_CS_NoCC_woO3": "Baseline", "SSP2_BaU_CS_RCP70_woO3": "RCP7.0"}
CROP7 = {"wht": "WHT", "rce": "RIC", "mze": "CGR", "crl": "CGR", "ocr": "OSD", "sgr": "SGC", "str": "VFN", "pls": "VFN",
         "nut": "VFN", "vgt": "VFN", "frt": "VFN", "stm": "OCR", "spc": "OCR"}
REG13 = ["CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
m = pd.read_csv(os.path.join(ROOT, "define", "cty_reg_map_AgMIP17.csv"), encoding="utf-8-sig")
REG = m[m.reg.isin(REG13)].set_index("cty").reg
c = gt.Container(system_directory=gamspy_base.directory); c.read(GDX, symbols=["pp_load", "qs_load", "qlHarvWat_load", "qd_load", "yldWat_load"])
R = {}
for n in ["pp_load", "qs_load", "qlHarvWat_load", "qd_load", "yldWat_load"]:
    d = c[n].records.copy(); d.columns = [str(x) for x in d.columns]
    for k in d.columns[:-1]: d[k] = d[k].astype(str)
    d = d[d.SCENARIO.isin(S) & d.c.isin(CROP7)].copy(); d["Scenario"] = d.SCENARIO.map(S); d["crop"] = d.c.map(CROP7); d["reg"] = d.cty.map(REG)
    R[n] = d
p = R["pp_load"].merge(R["qs_load"][["Scenario", "c", "cty", "Y", "value"]], on=["Scenario", "c", "cty", "Y"], suffixes=("_p", "_q"))
p["pq"] = p.value_p * p.value_q
# 外生収量 = yldWat を 2015 年・Baseline の収穫面積で重み付けた平均（式(3.3)）[t/ha]
a0 = R["qlHarvWat_load"]; a0 = a0[(a0.Y == "2015") & (a0.Scenario == "Baseline")][["c", "bas", "cty", "wat", "value"]].rename(columns={"value": "w"})
yl = R["yldWat_load"].merge(a0, on=["c", "bas", "cty", "wat"]); yl["yw"] = yl.value * yl.w
def out(key):
    g = p.groupby([key, "Scenario", "Y"])[["pq", "value_q"]].sum(); pr = (g.pq / g.value_q).rename("value").reset_index().assign(Var="PRICE")
    ar = R["qlHarvWat_load"].groupby([key, "Scenario", "Y"]).value.sum().reset_index().assign(Var="AREA")
    pq = R["qs_load"].groupby([key, "Scenario", "Y"]).value.sum().reset_index().assign(Var="PROD")
    cq = R["qd_load"].groupby([key, "Scenario", "Y"]).value.sum().reset_index().assign(Var="CONS")
    g = yl.groupby([key, "Scenario", "Y"])[["yw", "w"]].sum(); ye = (g.yw / g.w).rename("value").reset_index().assign(Var="YEXO")
    d = pd.concat([ye, pr, ar, pq, cq]).rename(columns={key: "Unit", "Y": "Year"}); d["Year"] = d.Year.astype(int)
    return d[d.Year.between(2015, 2050)][["Var", "Unit", "Scenario", "Year", "value"]]
out("reg").to_csv(os.path.join(ROOT, "data", "fig1b_ts_region.csv"), index=False)
out("crop").to_csv(os.path.join(ROOT, "data", "fig1c_ts_crop.csv"), index=False)
pd.set_option("display.width", 250)
for f in ["fig1b_ts_region.csv", "fig1c_ts_crop.csv"]:
    d = pd.read_csv(os.path.join(ROOT, "data", f)); t = d.pivot_table(index=["Var", "Unit", "Year"], columns="Scenario", values="value")
    t["pct"] = (t["RCP7.0"] / t["Baseline"] - 1) * 100
    print("==", f); print(t.round(2).unstack("Year")["pct"].round(2).to_string())
    for v in ["YEXO", "PRICE", "AREA", "PROD", "CONS"]:
        for sc in ["Baseline", "RCP7.0"]:
            z = d[(d.Var == v) & (d.Scenario == sc)].pivot(index="Unit", columns="Year", values="value")
            print(v, sc, "levels"); print(z[[2015, 2030, 2050]].round(1).assign(peak=z.idxmax(axis=1)).to_string())
