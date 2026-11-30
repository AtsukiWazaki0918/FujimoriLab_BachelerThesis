"""12/2 全体ゼミ資料の修正（2026-11-29）：指標名の日本語化、方針・条件スライドの統合、回帰の数学的補足（非表示）、作物別地図の補足資料など。手作業の修正を残すため、現在のファイルを直接編集する"""
import copy, re, sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

SRC, OUT, FIG = sys.argv[1], sys.argv[2], sys.argv[3]
F = "Calibri"
B1, B2, B3, TX = "9DB8D8", "2E5C8A", "1F3864", "262626"
OR, GR = "ED7D31", "70AD47"
BL = "DEEAF6"  # 表の強調行（薄い青）

p = Presentation(SRC)
layout = p.slides[1].slide_layout


def rgb(h):
    return RGBColor.from_string(h)


def set_run(r, size, color=TX, bold=False):
    r.font.name = F
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = rgb(color)
    rPr = r._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", F)


def tb(s, x, y, w, h, paras, size=18, color=TX, bold=False, align=None, anchor=MSO_ANCHOR.TOP, bullet=False, space=0):
    """paras: str or list of (str or list of (text, opts))"""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        pa = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align:
            pa.alignment = align
        if space:
            pa.space_after = Pt(space)
        if bullet:
            pPr = pa._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.3))))
            pPr.set("indent", str(int(-Inches(0.3))))
            bu = etree.SubElement(pPr, qn("a:buChar"))
            bu.set("char", "•")
        runs = para if isinstance(para, list) else [(para, {})]
        for t, o in runs:
            r = pa.add_run()
            r.text = t
            set_run(r, o.get("size", size), o.get("color", color), o.get("bold", bold))
            if o.get("base"):
                r._r.get_or_add_rPr().set("baseline", str(o["base"]))
            if o.get("italic"):
                r.font.italic = True
    return box


def title(s, main, sub=""):
    tb(s, 0.4, 0.3, 9.2, 0.7, [[(main, {"size": 28, "bold": True, "color": B3}),
                                ("　" + sub, {"size": 20, "bold": True, "color": B2})]], anchor=MSO_ANCHOR.MIDDLE)


def lead(s, text, h=0.85):
    tb(s, 0.4, 1.1, 9.2, h, text, size=18, bold=True)


def caption(s, text, x, y, w, h=0.45):
    tb(s, x, y, w, h, text, size=12)


def page(s):
    tb(s, 8.6, 7.1, 1.2, 0.3, "0 / 0", size=11, align=PP_ALIGN.RIGHT)  # 後でまとめて番号を振る


def table(s, rows, x, y, w, colw, rowh=0.36, size=18, hl=()):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(rowh * len(rows)))
    t = shp.table
    tblPr = t._tbl.tblPr
    for a in ("firstRow", "bandRow"):
        tblPr.set(a, "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        tblPr.remove(sid)
    for j, cw in enumerate(colw):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(rowh)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = 0
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(B3 if i == 0 else (BL if i in hl else "FFFFFF"))
            tf = c.text_frame
            tf.word_wrap = True
            pa = tf.paragraphs[0]
            r = pa.add_run()
            r.text = val
            set_run(r, size, "FFFFFF" if i == 0 else TX, bold=(i == 0 or j == 0))
            # 罫線
            tcPr = c._tc.get_or_add_tcPr()
            for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                ln = etree.SubElement(tcPr, qn(side), w="9525")
                sf = etree.SubElement(ln, qn("a:solidFill"))
                etree.SubElement(sf, qn("a:srgbClr"), val=B1)
            # 塗りを罫線の後ろへ（スキーマの順番）
            fill = tcPr.find(qn("a:solidFill"))
            tcPr.remove(fill)
            tcPr.append(fill)
    return shp


def notes(s, text):
    ns = s.notes_slide
    if ns.notes_placeholder is None:
        src = p.slides[2].notes_slide.notes_placeholder._element
        ns.shapes._spTree.append(copy.deepcopy(src))
    ns.notes_text_frame.text = text


def pic(s, path, x, y, w=None, h=None):
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return s.shapes.add_picture(path, Inches(x), Inches(y), **kw)




JP = {"YEXO": "外生収量", "YTOT": "最終収量", "AREA": "収穫面積", "PROD": "生産量",
      "TRSH": "純輸入量", "CONS": "消費量", "PRICE": "生産者価格"}
MAPD = FIG + "作物別地図/"


def runs_replace(shape_or_tf, old, new):
    """テキストフレーム内の各ランで文字列を置き換える（書式は残す）"""
    tf = shape_or_tf.text_frame if hasattr(shape_or_tf, "text_frame") else shape_or_tf
    n = 0
    for pa in tf.paragraphs:
        for r in pa.runs:
            if old in r.text:
                r.text = r.text.replace(old, new); n += 1
    return n


def set_para_text(pa, text):
    runs = pa.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def jp_notes(s):
    if not s.has_notes_slide:
        return
    tf = s.notes_slide.notes_text_frame
    if tf is None:
        return
    t = tf.text
    t2 = t
    for k, v in JP.items():
        t2 = t2.replace(k, v)
    t2 = t2.replace("NoCC", "Baseline").replace("RCP70", "RCP7.0")
    for o, n in [("その価格の変化に対して4つの経路で応答する", "その価格の変化に対して、集約化・収穫面積・消費・貿易の変化が生じる"),
                 ("この4つの経路と7つの指標で", "この整理と同じ指標で"), ("前のスライドの経路が", "前のスライドの整理が"),
                 ("価格と面積の変化に吸収される", "価格と収穫面積の変化で調整される")]:
        t2 = t2.replace(o, n)
    if t2 != t:
        tf.text = t2


# ---------- 0. 以前の自動生成スライド（7〜12枚目）を消す ----------
sldIdLst = p.slides._sldIdLst
ids = list(sldIdLst)
for sid in ids[6:12]:
    p.part.drop_rel(sid.get(qn("r:id")))
    sldIdLst.remove(sid)
from pptx.opc.packuri import PackURI
for i, sl in enumerate(p.slides, 1):
    sl.part.partname = PackURI(f"/ppt/slides/slide{i}.xml")
s1, s2, s3, s4, s5, s6, sref = list(p.slides)

# ---------- 1. 11/28 に手で直した文言を戻す（保存の行き違いで消えていたもの） ----------
for shp in s5.shapes:
    if shp.has_text_frame:
        runs_replace(shp, "収量の変化が経済に伝わる4つの経路", "収量変化に対するモデル内部での経済応答")
for shp in s6.shapes:
    if shp.has_text_frame:
        runs_replace(shp, "収量の低下は価格と面積で吸収される", "収量の低下は価格と面積で調整される")
        if shp.text_frame.text.startswith("9つの経済モデルに同じ収量の変化を与えた結果"):
            set_para_text(shp.text_frame.paragraphs[0],
                          "9つの経済モデルに同じ収量の変化を与えた結果、外生収量の17%の低下に対して、生産者価格が20％と同程度増加し、それを相殺する向きに収穫面積は11%増加した。結果として、生産量の減少は2%にとどまった。")

# ---------- 2. スライド5：指標名を日本語にする ----------
box_map = {"YEXO": ("外生収量", "低下"), "PRICE": ("生産者価格", "上昇"), "PROD": ("生産量", None)}
for shp in s5.shapes:
    if shp.has_text_frame:
        pas = shp.text_frame.paragraphs
        t0 = pas[0].text.strip()
        if t0 in box_map and len(pas) <= 2:
            a, b = box_map[t0]
            # 1行目・2行目を入れ替える（pptxgenjs の breakLine は同じ段落内の改行の場合もある）
            full = shp.text_frame.text
            r0 = pas[0].runs[0]
            # 段落とランを作り直す
            txb = shp.text_frame._txBody
            for pp in list(txb.findall(qn("a:p")))[1:]:
                txb.remove(pp)
            pa = shp.text_frame.paragraphs[0]
            for r in list(pa._p):
                if r.tag in (qn("a:r"), qn("a:br")):
                    pa._p.remove(r)
            rr = pa.add_run(); rr.text = a; set_run(rr, 18, "FFFFFF", True)
            if b:
                pa.add_line_break()
                rr2 = pa.add_run(); rr2.text = b; set_run(rr2, 18, "FFFFFF", False)
    if shp.has_table:
        tbl = shp.table
        tbl.columns[0].width = Inches(1.5)
        tbl.columns[1].width = Inches(9.2 - 1.5)
        for row in tbl.rows:
            k = row.cells[0].text.strip()
            if k in JP:
                set_para_text(row.cells[0].text_frame.paragraphs[0], JP[k])
            d = row.cells[1].text_frame.paragraphs[0]
            if k == "YEXO":
                set_para_text(d, "作物モデルの収量変化を作物・地域ごとに集約した値（入力）")
            if k == "TRSH":
                set_para_text(d, "純輸入量の変化 ÷ 基準シナリオの生産量")
jp_notes(s5)
jp_notes(s6)

# ---------- 3. スライド6：Nelson Fig. 2 を日本語ラベルの版に差し替える ----------
for shp in list(s6.shapes):
    if shp.shape_type == 13:
        x, y, w, h = shp.left, shp.top, shp.width, shp.height
        el = shp._element; parent = el.getparent(); idx = list(parent).index(el)
        parent.remove(el)
        y = Inches(2.12)
        npic = s6.shapes.add_picture(FIG + "引用図/nelson_fig2_ja.png", x, y, w, h)
        parent.remove(npic._element); parent.insert(idx, npic._element)
    elif shp.has_text_frame and shp.text_frame.text.startswith("図：7指標の分布"):
        shp.top = Inches(2.12 + 3.42); shp.width = Inches(7.2)
        set_para_text(shp.text_frame.paragraphs[0], "図：各指標の分布（箱：25〜75%、ひげ：5〜95%、太線：中央値、赤点線：平均）。Nelson, Valin, et al. (2014) Fig. 2 より引用（軸ラベルを日本語に置き換え）")
        for pp in shp.text_frame.paragraphs[1:]:
            pp._p.getparent().remove(pp._p)
for shp in s6.shapes:
    if shp.has_text_frame and shp.text_frame.text.startswith("応答の向き"):
        shp.top = Inches(6.12)

new = []

# ---------- 4. 中間報告時点の方針（今回の分析の設定を含む） ----------
s = p.slides.add_slide(layout); new.append(s)
title(s, "中間報告時点の方針", "今回の分析の設定")
lead(s, "中間報告では、気候変動と緩和策が農業経済に与える影響をAIM-ALPHAで推計し、他のモデルの結果と比較することで、AIM-ALPHAの応答特性を明らかにすることを目的とした。", h=1.2)
tb(s, 0.4, 2.45, 9.2, 0.4, "今回は、気候変動の影響（RCP7.0とBaselineの差）を分析した。", size=18, bold=True, color=B2)
table(s, [["項目", "内容"],
          ["使用モデル", "AIM-ALPHA（166か国、400の生産ユニット）"],
          ["シナリオ", "Baseline：SSP2、緩和策なし、気候変化なし"],
          ["", "RCP7.0：SSP2、緩和策なし、RCP7.0の気候"],
          ["対象年", "2050年"],
          ["単位", "国×流域×品目（一次作物13品目）"]],
      0.4, 3.0, 9.2, [1.6, 7.6], rowh=0.48)
# シナリオの2行を結合
tbl = [sh for sh in s.shapes if sh.has_table][0].table
tbl.cell(2, 0).merge(tbl.cell(3, 0))
tb(s, 0.4, 6.0, 9.2, 0.9, [
    "シナリオはいずれも、オゾン濃度の変化による収量の変化を含めない",
    "生産ユニットは国境とFAOの流域区分から定義される (Totake et al., 2026)",
], bullet=True, space=4)
page(s)
notes(s, """【論理の流れ】
・中間報告で立てた目的を確認する。
・今回はそのうち、気候変動の影響（RCP7.0 − Baseline）だけを分析した。緩和策は今後。

【キーワード】
・Baseline：SSP2、緩和策なし、気候が現在から変化しないシナリオ。
・RCP7.0：SSP2、緩和策なし、2100年の放射強制力が7.0 W/m²となる気候のシナリオ。
・生産ユニット：国境と FAO の 230 の主要流域区分から定義される、供給側の単位。
・13品目：小麦、米、トウモロコシ、その他の穀物、油糧作物、甘味資源作物、イモ類、豆類、ナッツ類、野菜、果物、嗜好作物、香辛料。

【必ず言うこと】
・今日の結果は気候変動の影響のみ。
・純輸入量・消費量・生産者価格は国の値なので、同じ国の流域には同じ値が入る。

【想定Q&A】
Q：なぜ RCP7.0 から始めたのか。
A：気候変動の影響が大きく、指標の変化を確認しやすいため。
Q：なぜオゾン濃度の変化を含めないのか。
A：気候変動そのものによる収量の変化を見るため。
Q：なぜ国×流域×品目の単位にしたのか。
A：AIM-ALPHA が計算している最も細かい単位で、地域差・作物差を最も詳しく見られるため。
Q：応答特性とは何か。
A：同じ収量の変化を与えたときに、モデルが生産者価格・収穫面積・純輸入量・消費量をどの程度変化させるか。""")

# ---------- 5. 指標の分布 ----------
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "指標の分布")
lead(s, "外生収量が平均3.9%増加し、生産者価格は平均2.3%、収穫面積は平均3.0%減少した。結果として、生産量の変化は平均0.4%にとどまった。")
pic(s, FIG + "01_box_nelson_item_basin.png", 0.4, 2.0, w=5.6)
caption(s, "図：各指標の分布（AIM-ALPHA、2050年、RCP7.0 − Baseline）。点：国×流域×品目（純輸入量・消費量・生産者価格は国の値）。箱：25〜75%、ひげ：5〜95%、太線：中央値、赤点線：平均", 0.4, 6.25, 5.6, 0.75)
tb(s, 6.25, 2.0, 3.35, 4.8, [
    "最終収量の分布は、外生収量の分布とほぼ一致する",
    "純輸入量の変化は平均1.5%ポイントで、ばらつきが最も大きい",
    "消費量の変化は平均0.8%で、ばらつきが最も小さい",
    "Nelson, Valin, et al. (2014) とは外生収量の変化の符号が逆である（平均−17%）",
], bullet=True, space=10)
page(s)
notes(s, """【論理の流れ】
・全体の傾向：外生収量は平均で増加 → 生産者価格が低下 → 収穫面積が減少 → 生産量はほとんど変わらない。
・Nelson では外生収量が減少していたので、各指標の変化の符号も逆になる。読み方は同じ。

【キーワード】
・平均：外生収量 +3.93%、最終収量 +3.93%、収穫面積 −2.96%、生産量 +0.43%、純輸入量 +1.50%ポイント、消費量 +0.81%、生産者価格 −2.27%。
・標準偏差：外生収量 9.57、収穫面積 5.33、生産量 5.61、純輸入量 10.94、消費量 1.70、生産者価格 4.28。

【必ず言うこと】
・外生収量が平均で増加しているのは、RCP7.0 の 2050 年では中高緯度を中心に収量が増加するため（背景の Jägermeyr の地図とは条件が違う）。
・ばらつきが大きいので、地域・作物ごとに見る必要がある。

【想定Q&A】
Q：Nelson と符号が逆なのはなぜか。
A：Nelson は RCP8.5・CO₂施肥なしで、外生収量が平均17%減少する条件。今回は RCP7.0 の 2050 年で、外生収量は平均3.9%増加する。
Q：最終収量が外生収量とほぼ同じなのはなぜか。
A：AIM-ALPHA では収量を外生で与えるため。最終収量が外生収量と違うのは、灌漑・天水の配分や流域内の配分が変わる場合に限られる。
Q：ばらつきは地域差によるものか、作物差によるものか。
A：今回はどちらが大きいかまでは分けていない。""")

# ---------- 6. 外生収量との関係 ----------
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "外生収量の変化と各指標の変化の関係")
lead(s, "外生収量の増加が大きい点ほど、生産者価格・収穫面積・純輸入量の減少が大きかった。生産量は外生収量の変化の約半分だけ変化した。")
pic(s, FIG + "02_scatter_yexo_item_basin.png", 0.4, 2.05, w=5.25)
caption(s, "図：外生収量の変化と各指標の変化（点：国×流域×品目、直線：上下5%を除いた点の回帰直線）", 0.4, 5.9, 5.25, 0.5)
table(s, [["指標", "傾き", "切片", "R²"],
          ["最終収量", "1.00", "−0.01", "0.99"],
          ["収穫面積", "−0.34", "−2.02", "0.47"],
          ["生産量", "0.49", "−1.56", "0.69"],
          ["純輸入量", "−0.36", "2.07", "0.49"],
          ["消費量", "0.06", "0.62", "0.22"],
          ["生産者価格", "−0.36", "−1.15", "0.80"]],
      5.8, 2.05, 3.8, [1.45, 0.8, 0.85, 0.7], rowh=0.42)
tb(s, 5.8, 5.2, 3.8, 1.4, "傾き：外生収量の変化1%ポイントあたりの各指標の変化（%、純輸入量は%ポイント）。求め方は補足資料", size=14)
page(s)
notes(s, """【論理の流れ】
・前のスライドのばらつきが、外生収量の違いでどの程度説明できるかを見る。
・外生収量が増加 → 生産者価格が低下（傾き −0.36、R² 0.80）→ 収穫面積が減少（−0.34）、純輸入量が減少（−0.36）。
・最終収量は外生収量とほぼ同じ（傾き 1.00）。生産量の変化は外生収量の変化の約半分（傾き 0.49）。

【キーワード】
・傾き：外生収量が1%ポイント変化したときの各指標の変化。Nelson の Fig. 3 と同じ見方。
・切片：外生収量が変化しない点での変化。収穫面積の切片 −2.02、純輸入量の切片 +2.07 は、自分の収量が変わらなくても、他の地域の収量変化を受けた価格の変化で収穫面積が減り、輸入が増えることを示す。
・R²：各指標のばらつきのうち、回帰直線で説明できる割合。

【必ず言うこと】
・Nelson の整理で読むと、AIM-ALPHA では集約化（最終収量の調整）はほとんど起きず、収穫面積と純輸入量の変化が大きい。

【想定Q&A】
Q：傾き・切片・R² はどう計算したのか。
A：非表示の補足資料（次の2枚）で説明する。
Q：なぜ上下5%を除いたのか。
A：外れ値で回帰直線が動くのを避けるため。除いた点は図に灰色の丸で示している。
Q：純輸入量の点が0に横一列に並ぶのはなぜか。
A：貿易のない品目・国では純輸入量の変化が0になるため。""")

# ---------- 6b. 補足（非表示）：回帰の求め方 ----------
def V(t): return (t, {"italic": True})
def SUB(t): return (t, {"base": -25000})
def SUP(t): return (t, {"base": 30000})
def T(t): return (t, {})
XB = "x̄"
s = p.slides.add_slide(layout); new.append(s); s._element.set("show", "0")
title(s, "補足資料", "回帰直線の傾き・切片・R²の求め方")
lead(s, "各指標の変化 y を外生収量の変化 x に回帰し、最小二乗法で傾き b と切片 a を求めた。")
eqs = [
    [V("y"), SUB("i"), T(" = "), V("a"), T(" + "), V("b"), T(" "), V("x"), SUB("i"), T(" + "), V("e"), SUB("i")],
    [V("b"), T(" = Σ ("), V("x"), SUB("i"), T(" − "), V(XB), T(")("), V("y"), SUB("i"), T(" − "), V("ȳ"), T(") ／ Σ ("), V("x"), SUB("i"), T(" − "), V(XB), T(")"), SUP("2")],
    [V("a"), T(" = "), V("ȳ"), T(" − "), V("b"), T(" "), V(XB)],
    [V("R"), SUP("2"), T(" = 1 − Σ ("), V("y"), SUB("i"), T(" − "), V("ŷ"), SUB("i"), T(")"), SUP("2"), T(" ／ Σ ("), V("y"), SUB("i"), T(" − "), V("ȳ"), T(")"), SUP("2"), T("、　"), V("ŷ"), SUB("i"), T(" = "), V("a"), T(" + "), V("b"), T(" "), V("x"), SUB("i")],
]
tb(s, 0.9, 2.1, 8.2, 2.3, eqs, size=22, space=8)
table(s, [["記号", "意味"],
          ["i", "点（国×流域×品目）"],
          ["xᵢ, yᵢ", "点 i の外生収量の変化、各指標の変化（%）"],
          ["x̄, ȳ", "回帰に使った点の平均"],
          ["ŷᵢ", "回帰直線による yᵢ の値"],
          ["eᵢ", "残差（yᵢ − ŷᵢ）"]],
      0.4, 4.55, 9.2, [1.6, 7.6], rowh=0.4)
tb(s, 8.6, 7.1, 1.2, 0.3, "補足1", size=11, align=PP_ALIGN.RIGHT)
notes(s, """【説明のしかた】
・各指標を外生収量に回帰した単回帰。点は国×流域×品目。
・傾き b は x と y の共分散を x の分散で割ったもの。切片 a は平均の点 (x̄, ȳ) を直線が通るように決まる。
・R² は、y のばらつき（平均からの差の二乗和）のうち、直線で説明できない部分（残差の二乗和）を除いた割合。""")

s = p.slides.add_slide(layout); new.append(s); s._element.set("show", "0")
title(s, "補足資料", "傾き・切片・R²の読み方と計算に用いた点")
lead(s, "傾きは外生収量1%ポイントあたりの変化、切片は外生収量が変化しない点での変化、R²は直線で説明できるばらつきの割合を表す。")
table(s, [["値", "読み方", "例：生産者価格"],
          ["傾き b", "外生収量が1%ポイント増加したときの指標の変化（%）", "−0.36"],
          ["切片 a", "外生収量が変化しない点での指標の変化（%）", "−1.15"],
          ["R²", "指標のばらつきのうち直線で説明できる割合（0〜1）", "0.80"]],
      0.4, 2.15, 9.2, [1.4, 5.6, 2.2], rowh=0.6)
tb(s, 0.4, 4.75, 9.2, 2.2, [
    "回帰に使う点：外生収量・各指標のどちらかが上下5%に入る点を除いた（生産者価格では3,771点のうち3,279点）",
    "有意性：傾き・切片がそれぞれ0であるという帰無仮説のt検定。*は p < 0.05",
    "Nelson, Valin, et al. (2014) Fig. 3 と同じく、指標ごとに外生収量に対する単回帰を行った",
], bullet=True, space=6)
tb(s, 8.6, 7.1, 1.2, 0.3, "補足2", size=11, align=PP_ALIGN.RIGHT)
notes(s, """【説明のしかた】
・生産者価格の例：外生収量が10%ポイント増加すると、生産者価格は約3.6%低下する（傾き −0.36）。外生収量が変わらない点でも、生産者価格は約1.2%低下する（切片 −1.15）。生産者価格のばらつきの8割は外生収量で説明できる（R² 0.80）。
・切片が0でないのは、他の地域の収量変化による国際価格の変化を受けているため（Nelson の Fig. 3 の読み方）。

【想定Q&A】
Q：なぜ上下5%を除いたのか。
A：外れ値で回帰直線が動くのを避けるため。
Q：点に重みを付けないのはなぜか。
A：生産量の大小ではなく、各点の応答の傾向を見るため。生産量で重みを付けると、主要生産国の結果に寄る。""")

# ---------- 7. 作物別の変化（例：小麦） ----------
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "作物別の変化（例：小麦）")
lead(s, "一例として小麦では、生産者価格はパキスタン・サウジアラビアを除く全ての国で低下し、収穫面積はパキスタンを除く全ての流域で減少した。")
pic(s, MAPD + "map_basin_WHT.png", 0.4, 1.85, h=4.85)
caption(s, "図：小麦の各指標の変化（2050年、RCP7.0 − Baseline、%）。赤：減少、青：増加。他の作物は補足資料", 0.4, 6.75, 5.3, 0.3)
tb(s, 5.85, 2.0, 3.75, 4.9, [
    "外生収量は北米・欧州・インド・オセアニアで10%以上増加した",
    "外生収量が23%減少したパキスタンでは、生産者価格が11%上昇し、収穫面積が10%前後増加した",
    "純輸入量は北米・欧州・オセアニアで減少し、アフリカ・中東・東南アジアで増加した",
], bullet=True, space=10)
page(s)
notes(s, """【論理の流れ】
・前のスライドの関係が、地域ごとにどう表れるかを、一例として小麦で確認する。他の作物も同じ方法で地図にしている（補足資料）。
・見る順番：外生収量（どこで増加するか）→ 生産者価格（ほぼ全ての国で低下）→ 収穫面積（ほぼ全ての流域で減少）→ 純輸入量（外生収量が大きく増加した地域で減少し、それ以外で増加）。

【キーワード（地域の中央値）】
・外生収量：オセアニア +18.8%、米国 +17.0%、インド +17.0%、欧州 +14.0%、カナダ +12.0%。中国・東南アジア・サブサハラアフリカはほぼ0。
・純輸入量：サブサハラアフリカ +32.8%ポイント、東南アジア +14.3、中東・北アフリカ +10.6。オセアニア −6.6、米国 −5.9、欧州 −3.7。

【必ず言うこと】
・自分の地域の外生収量がほとんど変わらなくても（アフリカ・東南アジア）、生産者価格が低下し、収穫面積が減少し、純輸入量が増加している。前のスライドの切片の話と対応する。
・色は Jägermeyr et al. (2021) と同じく、赤が減少、青が増加。

【想定Q&A】
Q：なぜ小麦を例にしたのか。
A：外生収量が増加する地域と変わらない地域がはっきり分かれ、指標の変化が地図で読み取りやすいため。
Q：純輸入量の値が大きい国があるのはなぜか。
A：基準の生産量が小さい国では、純輸入量の変化を生産量で割った値が大きくなるため。""")

# ---------- 8. 今後の方針 ----------
s = p.slides.add_slide(layout); new.append(s)
title(s, "今後の方針")
lead(s, "AIM-ALPHAの結果を他のモデルの結果と比較し、その後、緩和策のシナリオを分析する。")
tb(s, 0.4, 2.2, 9.2, 4.5, [
    [("他のモデルとの比較：", {"bold": True}), ("AIM-ALPHAの結果を、Xia et al. (2026) で用いられたモデル（AIM-Hub、ENVISAGE、GCAM、GLOBIOM、IMPACT）の結果と同じ指標で比べる", {})],
    [("緩和策の分析：", {"bold": True}), ("緩和策ありと緩和策なしのシナリオの差を、今回と同じ方法で分析する", {})],
], bullet=True, space=18)
page(s)
notes(s, """【論理の流れ】
・まず他のモデルの結果から同じ指標を求めて比べ、AIM-ALPHA の結果の位置づけを確認する。
・その後、緩和策のシナリオを同じ方法で分析する。

【想定Q&A】
Q：他のモデルのデータは国×流域×品目の単位であるのか。
A：他のモデルは17地域・5作物程度の単位なので、比較するときは AIM-ALPHA の結果を同じ単位に集計する。
Q：いつまでに行うか。
A：（日程を入れる）""")

# ---------- 9. 補足資料：他の作物の地図 ----------
crops = [("RIC", "米"), ("CGR", "粗粒穀物"), ("OSD", "油糧種子"), ("SGC", "甘味資源作物（サトウキビ・テンサイ）"),
         ("VFN", "イモ類・豆類・ナッツ類・野菜・果物"), ("OCR", "その他の作物（嗜好作物・香辛料）")]
app = []
for k, (code, name) in enumerate(crops, 3):
    s = p.slides.add_slide(layout); app.append(s)
    title(s, "補足資料", f"作物別の変化（{name}）")
    pic(s, MAPD + f"map_basin_{code}.png", (10 - 5.7 * 3300 / 3000) / 2, 1.1, h=5.7)
    caption(s, f"図：{name}の各指標の変化（2050年、RCP7.0 − Baseline、%）。赤：減少、青：増加", 0.4, 6.85, 8.0, 0.3)
    tb(s, 8.6, 7.1, 1.2, 0.3, f"補足{k}", size=11, align=PP_ALIGN.RIGHT)

# ---------- 並べ替え：新しい本編スライドを参考文献の前に、補足資料を最後に ----------
ids = list(sldIdLst)
ref_id = ids[6]
sldIdLst.remove(ref_id)
order_tail = ids[7:7 + len(new)]
for sid in order_tail:
    sldIdLst.remove(sid); sldIdLst.append(sid)
sldIdLst.append(ref_id)
for sid in ids[7 + len(new):]:
    sldIdLst.remove(sid); sldIdLst.append(sid)

# ---------- ページ番号（本編のみ。非表示・補足は除く） ----------
main = [s for s in p.slides if s._element.get("show") != "0" and s not in app]
N = len(main)
for i, s in enumerate(main, 1):
    for shp in s.shapes:
        if shp.has_text_frame and re.fullmatch(r"\d+ / \d+", shp.text_frame.text.strip()):
            set_para_text(shp.text_frame.paragraphs[0], f"{i} / {N}")
p.save(OUT)
print("slides", len(p.slides), "main", N)
