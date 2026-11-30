"""12/2 全体ゼミ資料の修正 その2（2026-11-29）：表現の修正、スライド5の図の作り直し、小麦の地図の差し替え、感度確認（非表示）、参考文献の書式など。現在のファイルを直接編集する"""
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





MAPD = FIG + "作物別地図/"
S = list(p.slides)
(s_cover, s_toc, s_bg1, s_bg2, s_pr1, s_pr2, s_plan, s_box, s_sc, s_h1, s_h2, s_wht, s_fut, s_ref) = S[:14]
s_maps = S[14:]


def find(s, prefix):
    for shp in s.shapes:
        if shp.has_text_frame and shp.text_frame.text.strip().startswith(prefix):
            return shp
    raise KeyError(prefix)


def set_text(shp, text):
    pa = shp.text_frame.paragraphs[0]
    runs = pa.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    for pp in shp.text_frame.paragraphs[1:]:
        pp._p.getparent().remove(pp._p)


def set_para_text(pa, text):
    runs = pa.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def set_paras(shp, texts):
    """箇条書きなど、1段落目の書式を複製して段落を作り直す"""
    tf = shp.text_frame
    first = tf.paragraphs[0]._p
    tmpl = copy.deepcopy(first)
    for pp in tf.paragraphs[1:]:
        pp._p.getparent().remove(pp._p)
    for k, t in enumerate(texts):
        if k == 0:
            node = first
        else:
            node = copy.deepcopy(tmpl)
            tf._txBody.append(node)
        rs = node.findall(qn("a:r"))
        for r in rs[1:]:
            node.remove(r)
        rs[0].find(qn("a:t")).text = t


def replace_sub(s, old, new):
    shp = s.shapes[0]
    for pa in shp.text_frame.paragraphs:
        for r in pa.runs:
            if old in r.text:
                r.text = r.text.replace(old, new)
                return
    raise KeyError(old)


def notes_replace(s, pairs):
    tf = s.notes_slide.notes_text_frame
    t = tf.text
    for o, n in pairs:
        assert o in t, o
        t = t.replace(o, n)
    tf.text = t


def label(s, text):
    for shp in s.shapes:
        if shp.has_text_frame and re.fullmatch(r"補足\d+", shp.text_frame.text.strip()):
            set_text(shp, text)
            return
    tb(s, 8.6, 7.1, 1.2, 0.3, text, size=11, align=PP_ALIGN.RIGHT)


def swap_pic(s, path, x=None, y=None, w=None, h=None):
    for shp in list(s.shapes):
        if shp.shape_type == 13:
            X, Y, W, H = shp.left, shp.top, shp.width, shp.height
            el = shp._element; parent = el.getparent(); idx = list(parent).index(el)
            parent.remove(el)
            kw = {}
            if w is not None: kw["width"] = Inches(w)
            if h is not None: kw["height"] = Inches(h)
            if not kw: kw = {"width": W, "height": H}
            npic = s.shapes.add_picture(path, Inches(x) if x is not None else X, Inches(y) if y is not None else Y, **kw)
            parent.remove(npic._element); parent.insert(idx, npic._element)
            return npic


# ===== スライド3：ノートの誤りを直す =====
notes_replace(s_bg1, [
    ("Q：作物モデルは何か。\nA：AgMIP の GGCMI Phase 3（12の作物モデル）。ALPHA の入力（Xia et al., 2026 経由）と同じ作物モデル群。",
     "Q：作物モデルは何か。\nA：AgMIP の GGCMI Phase 3（12の作物モデル）の中央値。AIM-ALPHA の入力（ClimateShifters2）は、RCP7.0 では1つの気候モデル（IPSL-CM6A-LR）の値であり、この図とは条件が違う。"),
])

# ===== スライド4：サブタイトル・1文目・箇条書き =====
replace_sub(s_bg2, "収量の変化が農業経済へ伝わる流れ", "影響評価に用いるモデルの構成")
set_text(find(s_bg2, "収量の変化は、農業経済モデルの中で"),
         "気候モデルの気温・降水量の変化を作物モデルが収量の変化に変換し、その収量の変化を入力として、農業経済モデルが生産者価格・収穫面積などの変化を計算する。")
set_paras(find(s_bg2, "気候モデルの気温・降水量の変化を、作物モデルが"), [
    "気候モデル：気温・降水量などの変化を計算する",
    "作物モデル：気候の変化から収量の変化を計算する（経済の応答は含まない）",
    "農業経済モデル：収量の変化に対する生産者価格・収穫面積・消費量・純輸入量の変化を計算する",
    "地域差のある収量の変化は、生産量や価格の地域差を生む (Müller & Robertson, 2014)",
])

# ===== スライド5：経済モデル内部の図を作り直す =====
frame = [sh for sh in s_pr1.shapes if sh.shape_type == 1 and abs(sh.left - Inches(0.4)) < 2000 and sh.width > Inches(9)][0]
fy, fb = frame.top, frame.top + frame.height
keep = {frame.shape_id}
for sh in s_pr1.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("経済モデルの内部"):
        keep.add(sh.shape_id)
for sh in list(s_pr1.shapes):
    if sh.shape_id in keep or sh.has_table:
        continue
    if sh.top >= fy - 1000 and sh.top + sh.height <= fb + 1000:
        sh._element.getparent().remove(sh._element)
FY = fy / 914400


def box(x, y, w, h, fill, lines, color="FFFFFF", line=None):
    shp = s_pr1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = rgb(fill)
    shp.line.color.rgb = rgb(line or fill); shp.line.width = Pt(1)
    shp.shadow.inherit = False
    tf = shp.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.04); tf.margin_top = tf.margin_bottom = 0
    pa = tf.paragraphs[0]; pa.alignment = PP_ALIGN.CENTER
    for k, (t, b) in enumerate(lines):
        if k: pa.add_line_break()
        r = pa.add_run(); r.text = t; set_run(r, 18, color, b)
    return shp


def arrow(x, y):
    a = s_pr1.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(0.32), Inches(0.34))
    a.fill.solid(); a.fill.fore_color.rgb = rgb("BF8F00"); a.line.color.rgb = rgb("BF8F00"); a.shadow.inherit = False


ORL = "FBE5D6"
r1, r2, rh = FY + 0.42, FY + 1.22, 0.7   # 上段（供給）・下段（需要・貿易）
mid = (r1 + r2 + rh) / 2
box(0.6, mid - 0.45, 1.3, 0.9, GR, [("外生収量", True), ("低下", False)])
arrow(1.95, mid - 0.17)
box(2.32, mid - 0.45, 1.55, 0.9, OR, [("生産者価格", True), ("上昇", False)])
arrow(3.92, mid - 0.17)
box(4.3, r1, 1.6, rh, ORL, [("①集約化", False)], TX, OR)
box(6.0, r1, 1.75, rh, ORL, [("②収穫面積", False)], TX, OR)
arrow(7.82, r1 + rh / 2 - 0.17)
box(8.2, r1, 1.25, rh, B2, [("生産量", True)])
box(4.3, r2, 1.6, rh, ORL, [("③貿易", False)], TX, OR)
box(6.0, r2, 1.75, rh, ORL, [("④消費", False)], TX, OR)
tb(s_pr1, 7.85, r2, 1.65, rh, "生産量＋純輸入量＝消費量となる価格に決まる", size=12, anchor=MSO_ANCHOR.MIDDLE)
tb(s_pr1, 0.5, fb / 914400 - 0.34, 9.0, 0.3,
   "※矢印の順序は説明のための整理であり、モデルは全ての変数を同時に解いて均衡を求めている", size=12)
notes_replace(s_pr1, [
    ("・③消費：価格が上がると消費を減らす。\n・④貿易：影響の小さい地域が生産を増やし、影響の大きい地域は輸入で補う。",
     "・③貿易：影響の小さい地域が生産を増やし、影響の大きい地域は輸入で補う。\n・④消費：価格が上がると消費を減らす。\n・①②は生産量を決め、③④と合わせて「生産量＋純輸入量＝消費量」となるように価格が決まる。消費・貿易が生産量を決めるわけではない。"),
])

# ===== スライド6：図の説明に、平均・標準偏差が比率であることを足す =====
cap = find(s_pr2, "図：各指標の分布")
set_text(cap, "図：各指標の分布（箱：25〜75%、ひげ：5〜95%、太線：中央値、赤点線：平均。図の下の値は比率）。Nelson, Valin, et al. (2014) Fig. 2 より引用（ラベルを日本語化）")

# ===== スライド7：シナリオに気候モデル、単位に対象数を書く =====
tbl = [sh for sh in s_plan.shapes if sh.has_table][0].table
for row in tbl.rows:
    for c in row.cells:
        t = c.text
        if t.startswith("RCP7.0："):
            set_para_text(c.text_frame.paragraphs[0], "RCP7.0：SSP2、緩和策なし、RCP7.0（IPSL-CM6A-LR）")
        if t.startswith("国×流域×品目"):
            set_para_text(c.text_frame.paragraphs[0], "国×流域×品目（一次作物13品目）、3,771点")
set_paras(find(s_plan, "シナリオはいずれも"), [
    "シナリオはいずれも、オゾン濃度の変化による収量の変化を含めない",
    "生産ユニットは国境とFAOの流域区分から定義される (Totake et al., 2026)。今回の対象は162か国・382生産ユニット",
])
notes_replace(s_plan, [
    ("Q：なぜオゾン濃度の変化を含めないのか。",
     "Q：外生収量に CO₂ の施肥効果は含まれるか。\nA：（要確認）入力は ClimateShifters2。RCP7.0 は気候モデル IPSL-CM6A-LR の1つの値で、Xia et al. (2026) の入力（GGCMI の作物モデル群）とは異なる。\nQ：モデルは 166か国・400生産ユニットなのに、なぜ 162か国・382ユニットなのか。\nA：小麦などの13品目のどれかを生産している国×流域だけを数えているため。\nQ：なぜオゾン濃度の変化を含めないのか。"),
])

# ===== スライド8：ノートの誤りを直す =====
notes_replace(s_box, [
    ("A：AIM-ALPHA では収量を外生で与えるため。最終収量が外生収量と違うのは、灌漑・天水の配分や流域内の配分が変わる場合に限られる。",
     "A：AIM-ALPHA では収量を外生で与えるため。国×流域×品目の単位では、最終収量が外生収量と違うのは、灌漑・天水の面積の配分が変わる場合にほぼ限られる（差は最大16%ポイント）。モデル式には地代に対する収量の弾力性（elaYldPL）があるが、結果では最終収量と外生収量がほぼ一致しており、この効果は小さい（設定値は要確認）。\nQ：外生収量の平均3.9%は、品目の分け方に左右されないか。\nA：左右される。点に重みを付けず、野菜・果物などの細かい品目も1点として数えている。主要6品目（小麦・米・トウモロコシ・その他の穀物・油糧作物・甘味資源作物）だけでは平均2.1%。\nQ：純輸入量・消費量・生産者価格は国の値なのに、流域ごとに数えてよいか。\nA：流域の多い国が重く数えられる点は注意が必要。今回は流域単位の指標とそろえるために同じ点を使った。"),
])

# ===== スライド9：散布図の説明とノート =====
set_text(find(s_sc, "図：外生収量の変化と各指標の変化"),
         "図：外生収量の変化と各指標の変化（点：国×流域×品目、直線：上下5%を除いた点の回帰直線、○：除いた点、*：p < 0.05）")
notes_replace(s_sc, [
    ("Q：なぜ上下5%を除いたのか。\nA：外れ値で回帰直線が動くのを避けるため。除いた点は図に灰色の丸で示している。",
     "Q：なぜ上下5%を除いたのか。\nA：外れ値で回帰直線が動くのを避けるため。除いた点は図に灰色の丸で示している。除かない場合や主要6品目だけの場合も、傾きの符号は変わらない（非表示の補足3）。ただし収穫面積・純輸入量・消費量では傾きと R² が変わる。"),
])

# ===== 非表示の補足：番号を振り直し、感度確認を足す =====
label(s_h1, "補足1"); label(s_h2, "補足2")
s = p.slides.add_slide(layout); s._element.set("show", "0"); s_h3 = s
title(s, "補足資料", "回帰の結果の感度確認")
lead(s, "上下5%の点を除かない場合や主要6品目に限った場合も、各指標の傾きの符号は変わらなかった。")
t3 = table(s, [["指標", "本編", "", "全ての点", "", "主要6品目", ""],
          ["", "傾き", "R²", "傾き", "R²", "傾き", "R²"],
          ["最終収量", "1.00", "0.99", "1.00", "1.00", "1.00", "1.00"],
          ["収穫面積", "−0.34", "0.47", "−0.45", "0.66", "−0.48", "0.59"],
          ["生産量", "0.49", "0.69", "0.50", "0.72", "0.39", "0.61"],
          ["純輸入量", "−0.36", "0.49", "−0.41", "0.13", "−0.25", "0.32"],
          ["消費量", "0.06", "0.22", "0.11", "0.38", "0.06", "0.18"],
          ["生産者価格", "−0.36", "0.80", "−0.41", "0.83", "−0.42", "0.81"]],
      0.4, 2.1, 9.2, [1.7, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25], rowh=0.4)
tt = t3.table
tt.cell(0, 0).merge(tt.cell(1, 0))
for c0 in (1, 3, 5):
    tt.cell(0, c0).merge(tt.cell(0, c0 + 1))
for c0 in range(7):
    cl = tt.cell(1, c0); cl.fill.solid(); cl.fill.fore_color.rgb = rgb(B3)
    for r in cl.text_frame.paragraphs[0].runs:
        r.font.color.rgb = rgb("FFFFFF"); r.font.bold = True
tb(s, 0.4, 5.4, 9.2, 1.6, [
    "本編：上下5%の点を除いた回帰。主要6品目：小麦・米・トウモロコシ・その他の穀物・油糧作物・甘味資源作物（1,712点、上下5%を除く）",
    "全ての点では、純輸入量の R² が下がる（基準の生産量が小さい国で値が大きくなるため）",
], bullet=True, space=4)
label(s, "補足3")
notes(s, """【説明のしかた】
・本編の回帰は、外生収量と各指標のどちらかが上下5%に入る点を除いている（全3,771点のうち約12〜16%）。
・除かない場合：収穫面積の傾きは −0.45（R² 0.66）、純輸入量は −0.41（R² 0.13）。
・主要6品目だけの場合：外生収量の平均は2.1%（全品目では3.9%）。
・どの場合も傾きの符号は同じなので、「外生収量の増加が大きいほど、生産者価格・収穫面積・純輸入量が減少する」という結論は変わらない。""")

# ===== 小麦のスライド：4指標の地図に差し替える =====
for sh in list(s_wht.shapes):
    if sh.has_text_frame and (sh.text_frame.text.startswith("外生収量は北米") or sh.text_frame.text.startswith("図：小麦")):
        sh._element.getparent().remove(sh._element)
w = 8.4; h = w * 1650 / 3600
swap_pic(s_wht, MAPD + "map_wheat_main.png", x=0.8, y=1.95, w=w)
caption(s_wht, "図：小麦の外生収量・生産者価格・収穫面積・純輸入量の変化（2050年、RCP7.0 − Baseline）。赤：減少、青：増加。7指標の地図と他の作物は補足資料", 0.4, 1.95 + h + 0.03, 9.2, 0.45)
tb(s_wht, 0.4, 1.95 + h + 0.5, 9.2, 0.7, [
    "外生収量は北米・欧州・インド・オセアニアで10%以上増加し、純輸入量は北米・欧州・オセアニアで減少、アフリカ・中東・東南アジアで増加した",
], bullet=True)
notes_replace(s_wht, [
    ("・外生収量：オセアニア +18.8%、米国 +17.0%、インド +17.0%、欧州 +14.0%、カナダ +12.0%。中国・東南アジア・サブサハラアフリカはほぼ0。",
     "・外生収量：オセアニア +18.8%、米国 +17.0%、インド +17.0%、欧州 +14.0%、カナダ +12.0%（流域の中央値）。東南アジア・サブサハラアフリカは流域の中央値は0付近だが、流域ごとの差が大きい。\n・中国の小麦の外生収量は 0.00%。入力（ClimateShifters2）の中国の値の扱いは未確認。"),
    ("・自分の地域の外生収量がほとんど変わらなくても（アフリカ・東南アジア）、",
     "・外生収量があまり変わらない流域でも（アフリカ・東南アジアの一部）、"),
    ("・パキスタンは外生収量が大きく下がった例外で、価格が上がり面積が増えている。",
     "・パキスタンは外生収量が23%減少した例外で、生産者価格が11%上昇し、収穫面積が10%前後増加した。\n・サウジアラビアも外生収量が23%減少し、生産者価格は0.7%上昇したが、収穫面積は減少した（理由は未確認）。"),
] if "・パキスタンは外生収量が大きく下がった例外で、価格が上がり面積が増えている。" in s_wht.notes_slide.notes_text_frame.text else [
    ("・外生収量：オセアニア +18.8%、米国 +17.0%、インド +17.0%、欧州 +14.0%、カナダ +12.0%。中国・東南アジア・サブサハラアフリカはほぼ0。",
     "・外生収量：オセアニア +18.8%、米国 +17.0%、インド +17.0%、欧州 +14.0%、カナダ +12.0%（流域の中央値）。東南アジア・サブサハラアフリカは流域の中央値は0付近だが、流域ごとの差が大きい。\n・中国の小麦の外生収量は 0.00%。入力（ClimateShifters2）の中国の値の扱いは未確認。\n・パキスタンは外生収量が23%減少し、生産者価格が11%上昇、収穫面積が10%前後増加した。サウジアラビアも外生収量が23%減少し、生産者価格は0.7%上昇したが、収穫面積は減少した（理由は未確認）。"),
])

# ===== 今後の方針 =====
set_paras(find(s_fut, "他のモデルとの比較"), [
    "他のモデルとの比較：Xia et al. (2026) で用いられたモデルの結果についても今回と同じ指標を求め、AIM-ALPHAの結果と比べる",
    "緩和策の分析：緩和策ありと緩和策なしのシナリオの差を、今回と同じ方法で分析する",
])
# 太字の見出し部分をつけ直す
for pa in find(s_fut, "他のモデルとの比較").text_frame.paragraphs:
    t = pa.runs[0].text
    head, body = t.split("：", 1)
    pa.runs[0].text = head + "："
    pa.runs[0].font.bold = True
    r = copy.deepcopy(pa.runs[0]._r); pa.runs[0]._r.addnext(r)
    pa.runs[1].text = body; pa.runs[1].font.bold = False
pa0 = find(s_fut, "他のモデルとの比較").text_frame.paragraphs[0]
pa0.add_line_break()
rpr_src = pa0.runs[1]._r.find(qn("a:rPr"))
nr = pa0.add_run(); nr.text = "対象：AIM-Hub、ENVISAGE、GCAM、GLOBIOM、IMPACT"
if rpr_src is not None:
    old = nr._r.find(qn("a:rPr"))
    if old is not None: nr._r.remove(old)
    nr._r.insert(0, copy.deepcopy(rpr_src))
notes_replace(s_fut, [
    ("Q：いつまでに行うか。\nA：（日程を入れる）", "Q：他のモデルとの比較はまだ行っていないのか。\nA：17地域・5作物の単位で、生産量・消費量・価格の比較は11月に行った。今回の指標（収穫面積・純輸入量など）での比較はこれから行う。"),
])

# ===== 参考文献 =====
refs = [
    "Hatfield, J. L., & Prueger, J. H.(2015): Temperature extremes: Effect on plant growth and development, Weather and Climate Extremes, 10, 4–10. https://doi.org/10.1016/j.wace.2015.08.001",
    "Jägermeyr, J., Müller, C., Ruane, A. C., Elliott, J., Balkovic, J., Castillo, O., et al.(2021): Climate impacts on global agriculture emerge earlier in new generation of climate and crop models, Nature Food, 2(11), 873–885. https://doi.org/10.1038/s43016-021-00400-y",
    "Müller, C., & Robertson, R. D.(2014): Projecting future crop productivity for global economic modeling, Agricultural Economics, 45(1), 37–50. https://doi.org/10.1111/agec.12088",
    "Nelson, G. C., Valin, H., Sands, R. D., Havlík, P., Ahammad, H., Deryng, D., et al.(2014): Climate change effects on agriculture: Economic responses to biophysical shocks, Proceedings of the National Academy of Sciences, 111(9), 3274–3279. https://doi.org/10.1073/pnas.1222465110",
    "Totake, R., Yoshida, H., Hasegawa, T., Tsuchiya, K., & Fujimori, S.(2026): AIM-ALPHA v1.0: A partial equilibrium model of global agriculture and land use at basin-level resolution.",
    "Xia, S., Hasegawa, T., Jansakoo, T., Mason-D’Croz, D., Tsuchiya, K., Fujimori, S., et al.(2026): Ozone pollution reduction partially offsets the negative impact of climate change mitigation efforts on global hunger, Nature Food, 7(4), 356–368. https://doi.org/10.1038/s43016-026-01322-3",
]
rb = find(s_ref, "Hatfield")
set_paras(rb, refs)
for pa in rb.text_frame.paragraphs:
    pa.runs[0].font.size = Pt(14); pa.space_after = Pt(8)

# ===== 補足の地図：図内タイトルのない版に差し替え、小麦（7指標）を先頭に足す =====
codes = ["RIC", "CGR", "OSD", "SGC", "VFN", "OCR"]
for sm, code in zip(s_maps, codes):
    swap_pic(sm, MAPD + f"map_basin_{code}.png")
s = p.slides.add_slide(layout); s_wmap = s
title(s, "補足資料", "作物別の変化（小麦）")
pic(s, MAPD + "map_basin_WHT.png", (10 - 5.7 * 3300 / 3000) / 2, 1.1, h=5.7)
caption(s, "図：小麦の各指標の変化（2050年、RCP7.0 − Baseline、%）。赤：減少、青：増加。外生収量・最終収量・収穫面積・生産量は流域、純輸入量・消費量・生産者価格は国の値", 0.4, 6.85, 8.0, 0.4)
for sm in s_maps:
    c = find(sm, "図：")
    t = c.text_frame.text
    if "流域" not in t:
        set_text(c, t + "。外生収量・最終収量・収穫面積・生産量は流域、純輸入量・消費量・生産者価格は国の値")

# ===== 並べ替え：補足3（非表示）を補足2の後へ、小麦の地図を補足の地図の先頭へ =====
sldIdLst = p.slides._sldIdLst
ids = list(sldIdLst)
id_of = {sl.slide_id: sid for sl, sid in zip(p.slides, ids)}
order = S[:11] + [s_h3] + S[11:14] + [s_wmap] + s_maps
new_ids = [id_of[sl.slide_id] for sl in order]
for sid in ids:
    sldIdLst.remove(sid)
for sid in new_ids:
    sldIdLst.append(sid)
for k, sm in enumerate([s_wmap] + s_maps, 4):
    label(sm, f"補足{k}")

p.save(OUT)
print("slides", len(p.slides))
