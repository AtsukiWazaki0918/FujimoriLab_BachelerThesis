# -*- coding: utf-8 -*-
"""
fig_area_capbind_calc.py : 耕地の上限の制約（CroCapEq）が効いている流域の、作物区分別の収穫面積と耕地を計算する。
  入力 : ../../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA）
  制約 : qlCroCap(bas,cty) >= QLCro(bas,cty)  ⊥  MuCroCap(bas,cty) >= 0（AIM-ALPHA_equations の CroCapEq）
         MuCroCap > 0 = 耕地が上限に達している（制約が効いている）
  対象 : 2050 年に、NoCC または RCP7.0 で MuCroCap > 0 の (国, 流域)
  出力 : ../data/fig_area_capbind.csv（Country, Basin, Scenario, Variable, Crop, Year, value）
         Variable = AREA（qlHarvWat_load を灌漑・天水について足す [1000 ha]。Crop は作物区分と CRP）
                    CRO, CROCUL, CROFAL（耕地、うち収穫する耕地、休耕地 [1000 ha]。Crop = "-"）
                    MU（MuCroCap。Crop = "-"）
         Scenario = NoCC, RCP70, diff（RCP70 − NoCC）
  作物区分は fig_area_region_calc.py と同じ
"""
import os
import pandas as pd
import gams.transfer as gt
import gamspy_base

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
OUT = os.path.join(ROOT, "data", "fig_area_capbind.csv")

SC = {"SSP2_BaU_CS_NoCC_woO3": "NoCC", "SSP2_BaU_CS_RCP70_woO3": "RCP70"}
YEARS = [str(y) for y in range(2015, 2051, 5)]
ITEMS = {"WHT": ["wht"], "RIC": ["rce"], "CGR": ["mze", "crl"], "OSD": ["ocr"], "SGC": ["sgr"],
         "VFN": ["str", "pls", "nut", "vgt", "frt"], "OCR": ["stm", "spc"]}
ITEMS["CRP"] = sum(ITEMS.values(), [])

c = gt.Container(system_directory=gamspy_base.directory)
c.read(GDX, symbols=["qlHarvWat_load", "qlCro_load", "qlCroCul_load", "qlCroFal_load", "muCroCap_load"])

def rec(n):
    d = c[n].records.copy()
    d.columns = [str(x) for x in d.columns]
    d = d.rename(columns={"SCENARIO": "s", "Y": "y"})
    for k in d.columns[:-1]:
        d[k] = d[k].astype(str)
    d = d[d.s.isin(SC) & d.y.isin(YEARS)]
    d["s"] = d.s.map(SC)
    return d

mu = rec("muCroCap_load")
keys = mu[(mu.y == "2050") & (mu.value > 0)][["cty", "bas"]].drop_duplicates()

out = []
h = rec("qlHarvWat_load").merge(keys, on=["cty", "bas"])
for crop, cs in ITEMS.items():
    g = h[h.c.isin(cs)].groupby(["cty", "bas", "s", "y"])["value"].sum().reset_index()
    g["Variable"], g["Crop"] = "AREA", crop
    out.append(g)
for n, v in [("qlCro_load", "CRO"), ("qlCroCul_load", "CROCUL"), ("qlCroFal_load", "CROFAL"), ("muCroCap_load", "MU")]:
    g = rec(n).merge(keys, on=["cty", "bas"])[["cty", "bas", "s", "y", "value"]]
    g["Variable"], g["Crop"] = v, "-"
    out.append(g)
o = pd.concat(out)
o = o.pivot_table(index=["cty", "bas", "Variable", "Crop", "y"], columns="s", values="value").fillna(0).reset_index()
o["diff"] = o.RCP70 - o.NoCC
o = o.melt(id_vars=["cty", "bas", "Variable", "Crop", "y"], value_vars=["NoCC", "RCP70", "diff"], var_name="Scenario")
o = o.rename(columns={"cty": "Country", "bas": "Basin", "y": "Year"})
o = o[["Country", "Basin", "Scenario", "Variable", "Crop", "Year", "value"]]
o.to_csv(OUT, index=False, encoding="utf-8-sig")
print(keys.to_string())
x = o[(o.Year == "2050") & (o.Scenario == "diff") & (o.Variable != "MU")]
print(x.pivot_table(index=["Country", "Basin"], columns=["Variable", "Crop"], values="value").round(1).T.to_string())
