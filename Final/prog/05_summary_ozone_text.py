# -*- coding: utf-8 -*-
"""
05_summary_ozone_text.py : 4.1.6 の本文用の数値（2026-12-08）
  外生収量：13 地域と世界の値（式(3.3)、2015 年 Baseline の収穫面積で重み付け）の気候変動による変化率を、オゾン考慮なし・ありで比べる
  生産者価格：figO2_price_reg13.csv、カロリー：figO3_kcal_reg13.csv
  出力 : ../data/summary_ozone_yexo_reg13.csv
"""
import os, sys, pandas as pd, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
src = open(os.path.join(HERE, "00_calc_all.py"), encoding="utf-8").read()
exec(src[:src.index("# ---------------- オゾン1")])          # 読み込みと関数（yexo, pct, REG）だけ使う
C5 = ["WHT", "RIC", "CGR", "OSD", "SGC"]
yl["reg"] = yl.cty.map(REG)
yr = yexo(["crop", "reg"]); yw = yexo(["crop"])
def tab(y, keys):
    return pd.DataFrame({"noO3": pct(y, "Baseline", "RCP7.0"), "O3": pct(y, "Baseline_ozone", "RCP7.0_ozone")}).reset_index()
t = pd.concat([tab(yr, ["crop", "reg"]), tab(yw, ["crop"]).assign(reg="World")])
t = t[t.crop.isin(C5)]; t["diff"] = t.O3 - t.noO3
t.to_csv(os.path.join(OUT, "summary_ozone_yexo_reg13.csv"), index=False)
pd.set_option("display.width", 250)
for k in ["noO3", "O3"]:
    print(k); print(t.pivot(index="reg", columns="crop", values=k)[C5].round(2).to_string())
