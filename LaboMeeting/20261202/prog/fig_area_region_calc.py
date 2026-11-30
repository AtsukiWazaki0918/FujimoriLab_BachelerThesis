# -*- coding: utf-8 -*-
"""
fig_area_region_calc.py : AgMIP の 13 地域の作物区分別の収穫面積（fig_area_IND_calc.py を 13 地域に広げた版）（2015〜2050 年、5 年おき）を計算する。
  入力 : ../../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA。大きいのでコピーしない）
         ../define/cty_reg_map_AgMIP17.csv（国 → AgMIP の地域）
  出力 : ../data/fig_area_region.csv（Region, Scenario, Water, Crop, Year, area[1000 ha]）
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
OUT = os.path.join(ROOT, "data", "fig_area_region.csv")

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
REG13 = ["CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
m = m[m.reg.isin(REG13)][["cty", "reg"]].astype(str)
d = d[d.s.isin(SC) & d.y.isin(YEARS)].merge(m, on="cty")
d["s"] = d.s.map(SC)

d["Water"] = d.wat
dt = d.copy(); dt["Water"] = "Total"
d = pd.concat([d, dt])
out = []
for crop, cs in ITEMS.items():
    g = d[d.c.isin(cs)].groupby(["reg", "s", "Water", "y"])["value"].sum().reset_index()
    g["crop"] = crop
    out.append(g)
o = pd.concat(out).pivot_table(index=["reg", "Water", "crop", "y"], columns="s", values="value").fillna(0).reset_index()
o["diff"] = o.RCP70 - o.NoCC
o = o.melt(id_vars=["reg", "Water", "crop", "y"], value_vars=["NoCC", "RCP70", "diff"], var_name="Scenario", value_name="area")
o = o.rename(columns={"reg": "Region", "crop": "Crop", "y": "Year"})[["Region", "Scenario", "Water", "Crop", "Year", "area"]]
o.to_csv(OUT, index=False, encoding="utf-8-sig")
x = o[(o.Scenario == "diff") & (o.Year == "2050") & (o.Crop != "CRP")]
for w in ["Total", "Rainfed", "Irrigation"]:
    q = x[x.Water == w].groupby("Region").area
    r = pd.DataFrame({"net": q.sum(), "gross_up": q.apply(lambda v: v[v > 0].sum()), "gross_down": q.apply(lambda v: v[v < 0].sum())})
    r["net/gross_up"] = r.net / r.gross_up
    print(w); print(r.round(2).to_string())
