# -*- coding: utf-8 -*-
"""
fig_area_IND_calc.py : インドの作物区分別の収穫面積（2015〜2050 年、5 年おき）を計算する。
  入力 : ../../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA。大きいのでコピーしない）
         ../define/cty_reg_map_AgMIP17.csv（国 → AgMIP の地域。IND = インド 1 国）
  出力 : ../data/fig_area_IND.csv（Scenario, Water, Crop, Year, area[1000 ha]）
         Water = Irrigation（灌漑）, Rainfed（天水）, Total（両方の和）
  シナリオ : NoCC = SSP2_BaU_CS_NoCC_woO3、RCP70 = SSP2_BaU_CS_RCP70_woO3、
             diff = RCP70 − NoCC
  面積 : qlHarvWat_load（Harvested area by technology [1000 ha]）を流域・灌漑/天水について足す
  作物区分（OneTime/20261126 と同じ）: WHT = wht, RIC = rce, CGR = mze + crl, OSD = ocr, SGC = sgr,
         VFN = str + pls + nut + vgt + frt, OCR = stm + spc、CRP = 13 品目の和
"""
import os
import pandas as pd
import gams.transfer as gt
import gamspy_base

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
MAP = os.path.join(ROOT, "define", "cty_reg_map_AgMIP17.csv")
OUT = os.path.join(ROOT, "data", "fig_area_IND.csv")

SC = {"SSP2_BaU_CS_NoCC_woO3": "NoCC", "SSP2_BaU_CS_RCP70_woO3": "RCP70"}
YEARS = [str(y) for y in range(2015, 2051, 5)]
ITEMS = {"WHT": ["wht"], "RIC": ["rce"], "CGR": ["mze", "crl"], "OSD": ["ocr"], "SGC": ["sgr"],
         "VFN": ["str", "pls", "nut", "vgt", "frt"], "OCR": ["stm", "spc"]}
ITEMS["CRP"] = sum(ITEMS.values(), [])

c = gt.Container(system_directory=gamspy_base.directory)
c.read(GDX, symbols=["qlHarvWat_load"])
d = c["qlHarvWat_load"].records.copy()
d.columns = [str(x) for x in d.columns]
d = d.rename(columns={"SCENARIO": "s", "Y": "y"})
for k in d.columns[:-1]:
    d[k] = d[k].astype(str)
m = pd.read_csv(MAP, encoding="utf-8-sig")
cty = m.loc[m.reg == "IND", "cty"].astype(str).tolist()
d = d[d.s.isin(SC) & d.y.isin(YEARS) & d.cty.isin(cty)]
d["s"] = d.s.map(SC)

d["Water"] = d.wat
dt = d.copy(); dt["Water"] = "Total"
d = pd.concat([d, dt])
out = []
for crop, cs in ITEMS.items():
    g = d[d.c.isin(cs)].groupby(["s", "Water", "y"])["value"].sum().reset_index()
    g["crop"] = crop
    out.append(g)
o = pd.concat(out).pivot_table(index=["Water", "crop", "y"], columns="s", values="value").fillna(0).reset_index()
o["diff"] = o.RCP70 - o.NoCC
o = o.melt(id_vars=["Water", "crop", "y"], value_vars=["NoCC", "RCP70", "diff"], var_name="Scenario", value_name="area")
o = o.rename(columns={"crop": "Crop", "y": "Year"})[["Scenario", "Water", "Crop", "Year", "area"]]
o.to_csv(OUT, index=False, encoding="utf-8-sig")
print("countries:", cty)
x = o[o.Water == "Total"]
print(x[x.Year.isin(["2020", "2035", "2050"])].pivot_table(index="Crop", columns=["Scenario", "Year"], values="area").round(1).to_string())
print(o[(o.Scenario == "diff") & (o.Year == "2050")].pivot_table(index="Crop", columns="Water", values="area").round(1).to_string())
