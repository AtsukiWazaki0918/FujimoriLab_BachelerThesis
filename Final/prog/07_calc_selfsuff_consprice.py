# -*- coding: utf-8 -*-
"""
07_calc_selfsuff_consprice.py : 図4.18（カロリー自給率の変化）と図4.19（生産者価格に対する消費量の変化）の数値（2026-12-09）
  入力 : ../../OneTime/20261126/data/all_scenario_World.gdx（AIM-ALPHA）, ../define/cty_reg_map_AgMIP17.csv
  対象 : 2050 年、Baseline（SSP2_BaU_CS_NoCC_woO3）と RCP7.0（SSP2_BaU_CS_RCP70_woO3）、国別
  定義 :
    カロリー換算係数 k = cal_load / qdFood_load（品目・国ごと。家計消費がない国は品目の世界の中央値）
    カロリー自給率 SS = Σ(生産量 qs × k) / Σ(国内需要 qd × k) × 100 [%]（作物区分ごと・作物合計）
      甘味資源作物は一次作物として貿易されず（生産量 = 国内需要）、家計消費のカロリーもないため除く。作物合計は 12 品目
    自給率の変化 = SS_RCP7.0 − SS_Baseline [%ポイント]
    消費量の変化率 = Σqd の (RCP7.0 / Baseline − 1) × 100 [%]
    生産者価格の変化率 = pp を生産量 qs で重み付けた平均の (RCP7.0 / Baseline − 1) × 100 [%]（式(3.4)と同じ）
    比 = 消費量の変化率 / 生産者価格の変化率（生産者価格の変化率の絶対値が 0.5% 未満の国は求めない）
  出力 : ../data/fig18_selfsuff_cty.csv, ../data/fig19_consprice_cty.csv, ../data/fig19_consprice_reg13.csv
"""
import os, numpy as np, pandas as pd, gams.transfer as gt
try:
    import gamspy_base; SYS = gamspy_base.directory
except Exception:
    import importlib.util; SYS = os.path.dirname(importlib.util.find_spec("gamspy_base").origin)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GDX = os.path.normpath(os.path.join(ROOT, "..", "OneTime", "20261126", "data", "all_scenario_World.gdx"))
OUT = os.path.join(ROOT, "data")
S = {"SSP2_BaU_CS_NoCC_woO3": "Baseline", "SSP2_BaU_CS_RCP70_woO3": "RCP7.0"}
CROP7 = {"wht": "WHT", "rce": "RIC", "mze": "CGR", "crl": "CGR", "ocr": "OSD", "sgr": "SGC",
         "str": "VFN", "pls": "VFN", "nut": "VFN", "vgt": "VFN", "frt": "VFN", "stm": "OCR", "spc": "OCR"}
REG13 = ["CAN", "USA", "BRA", "OSA", "FSU", "EUR", "MEN", "SSA", "CHN", "IND", "SEA", "OAS", "ANZ"]
m = pd.read_csv(os.path.join(ROOT, "define", "cty_reg_map_AgMIP17.csv"), encoding="utf-8-sig")
REG = m[m.reg.isin(REG13)].drop_duplicates("cty").set_index("cty").reg
c = gt.Container(system_directory=SYS)
SYM = ["qs_load", "qd_load", "qdFood_load", "cal_load", "pp_load"]
c.read(GDX, symbols=SYM)
R = {}
for n in SYM:
    d = c[n].records.copy(); d.columns = [str(x) for x in d.columns]
    for k in d.columns[:-1]: d[k] = d[k].astype(str)
    d = d[d.SCENARIO.isin(S) & (d.Y == "2050") & d.c.isin(CROP7)]
    d["s"] = d.SCENARIO.map(S)
    R[n] = d.set_index(["s", "c", "cty"]).value
qs, qd, qf, cal, pp = (R[n] for n in SYM)

# ---------------- カロリー自給率
k = (cal / qf).replace([np.inf, -np.inf], np.nan)
k = k[k > 0]
kmed = k.groupby(level="c").median()
idx = qd.index.union(qs.index)
kk = pd.Series(k.reindex(idx).values, index=idx)
kk = kk.fillna(pd.Series(idx.get_level_values("c").map(kmed), index=idx))
t = pd.DataFrame({"P": qs.reindex(idx).fillna(0) * kk, "D": qd.reindex(idx).fillna(0) * kk}).reset_index()
t = t[t.c != "sgr"]
t["crop"] = t.c.map(CROP7)
g = pd.concat([t.groupby(["s", "crop", "cty"])[["P", "D"]].sum(),
               t.assign(crop="TOT").groupby(["s", "crop", "cty"])[["P", "D"]].sum()])
g = g[g.D > 0]
g["SS"] = g.P / g.D * 100
ss = g.SS.unstack("s").dropna()
ss.columns = ["SS_Baseline", "SS_RCP70"]
ss["dSS"] = ss.SS_RCP70 - ss.SS_Baseline
ss = ss.reset_index(); ss["reg"] = ss.cty.map(REG)
ss.to_csv(os.path.join(OUT, "fig18_selfsuff_cty.csv"), index=False)

# ---------------- 生産者価格に対する消費量の変化
q = qd.reset_index(); q["crop"] = q.c.map(CROP7)
C = q.groupby(["s", "crop", "cty"]).value.sum().unstack("s")
p = pd.DataFrame({"pp": pp, "qs": qs}).dropna().reset_index(); p = p[p.qs > 0]
p["crop"] = p.c.map(CROP7); p["pq"] = p.pp * p.qs
P = p.groupby(["s", "crop", "cty"])[["pq", "qs"]].sum(); P = (P.pq / P.qs).unstack("s")
f = pd.DataFrame({"dCONS": (C["RCP7.0"] / C["Baseline"] - 1) * 100,
                  "dPRICE": (P["RCP7.0"] / P["Baseline"] - 1) * 100}).dropna().reset_index()
f["ratio"] = np.where(f.dPRICE.abs() >= 0.5, f.dCONS / f.dPRICE, np.nan)
f["reg"] = f.cty.map(REG)
f.to_csv(os.path.join(OUT, "fig19_consprice_cty.csv"), index=False)
r = f.dropna(subset=["reg"]).groupby(["crop", "reg"]).agg(n=("ratio", "count"), ratio_med=("ratio", "median"),
                                                         dCONS_med=("dCONS", "median"), dPRICE_med=("dPRICE", "median")).reset_index()
r.to_csv(os.path.join(OUT, "fig19_consprice_reg13.csv"), index=False)
print(ss.groupby("crop").dSS.describe().round(2))
print(f.groupby("crop").ratio.describe().round(3))
