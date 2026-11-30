# -*- coding: utf-8 -*-
"""
flow_response_type.py : 経済応答の型の分類のフローチャートを作る（2026-11-27）
  出力 : ../output/flow_response_type.drawio（draw.io で編集する元のファイル。4:3、上から下へ流れる）
         ../output/flow_response_type.png（同じ座標で描いた確認用の画像）
  型の箱に該当件数を書く（地域 × 作物 = ../data/tab_response_type.csv、国 × 流域 × 作物 = ../data/tab_response_type_basin.csv。2026-11-27）
  分類の規則は tab_response_type_calc.py と同じ（T = 1 %ポイント。2026-11-27 改定 2 で S を使う条件を外した）
"""
import os
from xml.sax.saxutils import escape
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "output")
W, H = 960, 720
Q = ("#F2F2F2", "#262626")          # 判定の箱（背景、文字）
TERM = {"A": ("#B2182B", "#FFFFFF"), "1": ("#F4A582", "#262626"), "B": ("#D1E5F0", "#262626"),
        "2": ("#92C5DE", "#262626"), "M": ("#4393C3", "#FFFFFF"), "3": ("#2166AC", "#FFFFFF"),
        "4": ("#FFFFFF", "#262626"), "F": ("#CCCCCC", "#262626"), "S": ("#1F3864", "#FFFFFF")}
# id: (x, y, w, h, 文字, 種類)
N = {
    "start": (270, 15, 420, 40, "地域 × 作物区分（2050 年、RCP7.0 − NoCC）", "S"),
    "q0":    (380, 85, 200, 40, "生産はあるか？", "Q"),
    "none":  (800, 165, 130, 40, "なし", "F"),
    "q1":    (350, 165, 260, 44, "収量の変化 YEXO ≥ 0 か？", "Q"),
    "q2l":   (120, 260, 230, 44, "純輸入の変化 TRSH は？", "Q"),
    "q2r":   (610, 260, 230, 44, "純輸入の変化 TRSH は？", "Q"),
    "A":     (10, 365, 140, 44, "増狭出", "A"),
    "q3l":   (165, 365, 170, 44, "面積↓・価格↓か？", "Q"),
    "B":     (355, 365, 135, 44, "増狭入", "B"),
    "o1":    (500, 365, 105, 44, "その他", "4"),
    "q5r":   (615, 365, 170, 44, "面積↑・価格↑か？", "Q"),
    "q3r":   (800, 365, 150, 44, "面積の変化\nAREA > 0 か？", "Q"),
    "c1":    (130, 470, 120, 44, "増狭-", "1"),
    "o2":    (260, 470, 120, 44, "その他", "4"),
    "c2":    (575, 470, 115, 44, "減広-", "2"),
    "o3":    (695, 470, 100, 44, "その他", "4"),
    "M":     (800, 470, 75, 44, "減広入", "M"),
    "c3":    (880, 470, 75, 44, "減狭入", "3"),
}
E_ = [("start", "q0", ""), ("q0", "none", "いいえ"), ("q0", "q1", "はい"),
      ("q1", "q2l", "はい（収量↑）"), ("q1", "q2r", "いいえ（収量↓）"),
      ("q2l", "A", "≤ −T"), ("q2l", "q3l", "|TRSH| < T"), ("q2l", "B", "≥ T"),
      ("q2r", "o1", "≤ −T"), ("q2r", "q5r", "|TRSH| < T"), ("q2r", "q3r", "≥ T"),
      ("q3l", "c1", "はい"), ("q3l", "o2", "いいえ"), ("q5r", "c2", "はい"), ("q5r", "o3", "いいえ"),
      ("q3r", "M", "はい"), ("q3r", "c3", "いいえ")]
NOTE = ("T = 1%ポイント：純輸入（TRSH）の判定（≥ T = 増、≤ −T = 減、その間 = ほぼ変わらない）\n"
        "面積・価格・収量は符号（増えたか減ったか）だけで判定する\n"
        "3 文字 = 収量（増/減）＋ 面積（広/狭）＋ 純輸入（入/出/-）\n"
        "減狭入で回帰の切片の根拠がないマスは「*」\n"
        "件数：地域 = 地域 × 作物（91 マス）、流域 = 国 × 流域 × 作物（2,062 点。純輸入・価格は国の値）\n"
        "収量↓・純輸入↓（減出）は「その他」")

# 該当件数（地域 × 作物、国 × 流域 × 作物）
DATA = os.path.join(os.path.dirname(HERE), "data")
rt = pd.read_csv(os.path.join(DATA, "tab_response_type.csv"), encoding="utf-8-sig", dtype={"Type2": str})
bt = pd.read_csv(os.path.join(DATA, "tab_response_type_basin.csv"), encoding="utf-8-sig", dtype={"Type": str})
def other_key(df):   # その他を、フローチャートのどの箱に入るかで分ける
    y, t = df.YEXO >= 0, df.TRSH
    return pd.Series(["o2" if a else ("o1" if b <= -1 else "o3") for a, b in zip(y, t)], index=df.index)
def counts(df, col):
    k = df[col].map({"A": "A", "1": "c1", "B": "B", "2": "c2", "M": "M", "3": "c3", "F": "none"})
    o = df[col] == "4"
    k[o] = other_key(df[o])
    return k.value_counts().to_dict()
CR, CB = counts(rt, "Type2"), counts(bt, "Type")
for k in ["A", "c1", "B", "c2", "M", "c3", "o1", "o2", "o3", "none"]:
    x, y, w, h, t, ty = N[k]
    nb = "–" if k == "none" else CB.get(k, 0)
    N[k] = (x, y, w, h + 22, t.split("\n")[0] + f"\n地域 {CR.get(k, 0)}\n流域 {nb}", ty)
print(CR, CB)

def bottom(n): x, y, w, h = N[n][:4]; return x + w / 2, y + h
def top(n): x, y, w, h = N[n][:4]; return x + w / 2, y

# draw.io
cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
for k, (x, y, w, h, t, ty) in N.items():
    bg, fg = Q if ty == "Q" else TERM[ty]
    st = (f"rounded=1;whiteSpace=wrap;html=1;fillColor={bg};fontColor={fg};strokeColor=#595959;fontSize=12;"
          f"fontStyle=1;fontFamily=Noto Sans CJK JP;")
    v = escape(t).replace("\n", "&lt;br&gt;")
    cells.append(f'<mxCell id="{k}" value="{v}" style="{st}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
for i, (a, b, lab) in enumerate(E_):
    st = ("edgeStyle=none;html=1;endArrow=block;endFill=1;strokeColor=#404040;fontSize=11;fontStyle=1;"
          "labelBackgroundColor=#FFFFFF;exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    cells.append(f'<mxCell id="e{i}" value="{escape(lab)}" style="{st}" edge="1" parent="1" source="{a}" target="{b}">'
                 f'<mxGeometry relative="1" as="geometry"/></mxCell>')
cells.append(f'<mxCell id="note" value="{escape(NOTE).replace(chr(10), "&lt;br&gt;")}" '
             f'style="text;html=1;align=left;verticalAlign=top;fontSize=11;fontColor=#262626;whiteSpace=wrap;" '
             f'vertex="1" parent="1"><mxGeometry x="10" y="600" width="620" height="110" as="geometry"/></mxCell>')
xml = (f'<mxfile><diagram name="分類"><mxGraphModel dx="{W}" dy="{H}" grid="0" page="1" pageWidth="{W}" '
       f'pageHeight="{H}" background="#FFFFFF"><root>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
open(os.path.join(OUT, "flow_response_type.drawio"), "w", encoding="utf-8").write(xml)

# 確認用の PNG（同じ座標）
plt.rcParams["font.family"] = "Noto Sans CJK JP"
fig, ax = plt.subplots(figsize=(W / 100, H / 100), dpi=200)
ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
for a, b, lab in E_:
    (x0, y0), (x1, y1) = bottom(a), top(b)
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color="#404040", lw=1))
    if lab:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, lab, ha="center", va="center", fontsize=7.5, fontweight="bold",
                bbox=dict(fc="white", ec="none", pad=0.6))
for k, (x, y, w, h, t, ty) in N.items():
    bg, fg = Q if ty == "Q" else TERM[ty]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=6", fc=bg, ec="#595959", lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.5 if ty == "Q" or ty == "S" else 8, color=fg, fontweight="bold")
ax.text(10, 600, NOTE, ha="left", va="top", fontsize=7.5, color="#262626", linespacing=1.6)
fig.savefig(os.path.join(OUT, "flow_response_type.png"), bbox_inches="tight", facecolor="white")
print("ok")
