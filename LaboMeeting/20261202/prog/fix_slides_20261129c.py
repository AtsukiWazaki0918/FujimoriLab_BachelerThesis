"""12/2 全体ゼミ資料の修正 その3（2026-11-29）：回帰を全ての点で行う版に切り替え、中国の小麦・CO2 施肥の確認結果をノートに反映。現在のファイルを直接編集する"""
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
(s_cover, s_toc, s_bg1, s_bg2, s_pr1, s_pr2, s_plan, s_box, s_sc, s_h1, s_h2, s_h3, s_wht, s_fut, s_ref) = S[:15]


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



# ===== スライド7：CO2 施肥のQ&A =====
notes_replace(s_plan, [
    ("A：（要確認）入力は ClimateShifters2。RCP7.0 は気候モデル IPSL-CM6A-LR の1つの値で、Xia et al. (2026) の入力（GGCMI の作物モデル群）とは異なる。",
     "A：（作成者に確認中）入力の ClimateShifters2（IMPACT の収量の入力、2023年12月版）には、CO₂ 施肥効果の有無を示す項目も説明もなく、データからは判断できない。Xia et al. (2026) も本文で明記していない。なお GGCMI Phase 3 の標準の計算は CO₂ 施肥効果を含む（Jägermeyr et al., 2021）。RCP7.0 の値は気候モデル IPSL-CM6A-LR の1つの値。"),
])

# ===== スライド9：回帰を全ての点に切り替える =====
swap_pic(s_sc, FIG + "02_scatter_yexo_item_basin.png")
vals = {"最終収量": ("1.00", "−0.01", "1.00"), "収穫面積": ("−0.45", "−1.18", "0.66"), "生産量": ("0.50", "−1.53", "0.72"),
        "純輸入量": ("−0.41", "3.10", "0.13"), "消費量": ("0.11", "0.38", "0.38"), "生産者価格": ("−0.41", "−0.67", "0.83")}
tbl = [sh for sh in s_sc.shapes if sh.has_table][0].table
for row in tbl.rows:
    k = row.cells[0].text.strip()
    if k in vals:
        for j, v in enumerate(vals[k], 1):
            set_para_text(row.cells[j].text_frame.paragraphs[0], v)
set_text(find(s_sc, "図：外生収量の変化と各指標の変化"),
         "図：外生収量の変化と各指標の変化（点：国×流域×品目、直線：全ての点の回帰直線、*：p < 0.05）。表示範囲の外の点も回帰に含む")
s_sc.notes_slide.notes_text_frame.text = """【論理の流れ】
・前のスライドのばらつきが、外生収量の違いでどの程度説明できるかを見る。
・外生収量が増加 → 生産者価格が低下（傾き −0.41、R² 0.83）→ 収穫面積が減少（−0.45）、純輸入量が減少（−0.41）。
・最終収量は外生収量とほぼ同じ（傾き 1.00）。生産量の変化は外生収量の変化の約半分（傾き 0.50）。

【キーワード】
・傾き：外生収量が1%ポイント変化したときの各指標の変化。Nelson の Fig. 3 と同じ見方。
・切片：外生収量が変化しない点での変化。収穫面積の切片 −1.18、純輸入量の切片 +3.10 は、自分の収量が変わらなくても、他の地域の収量変化を受けた価格の変化で収穫面積が減り、輸入が増えることを示す。
・R²：各指標のばらつきのうち、回帰直線で説明できる割合。

【必ず言うこと】
・Nelson の整理で読むと、AIM-ALPHA では集約化（最終収量の調整）はほとんど起きず、収穫面積と純輸入量の変化が大きい。
・回帰は全ての点で行った（Nelson et al. 2014 と同じ）。

【想定Q&A】
Q：傾き・切片・R² はどう計算したのか。
A：非表示の補足資料（補足1・2）で説明する。
Q：外れ値を除かないのか。
A：点を除く根拠を用意できないため、Nelson と同じく全ての点で回帰した。上下5%を除いた場合でも傾きの符号は同じ（補足3）。
Q：純輸入量の R² が低いのはなぜか。
A：基準の生産量が小さい国では、純輸入量の変化を生産量で割った値が大きくなり、ばらつきが大きいため。
Q：純輸入量の点が0に横一列に並ぶのはなぜか。
A：貿易のない品目・国では純輸入量の変化が0になるため。"""

# ===== 補足2：例と回帰に使う点 =====
tbl = [sh for sh in s_h2.shapes if sh.has_table][0].table
for row in tbl.rows:
    k = row.cells[0].text.strip()
    new = {"傾き b": "−0.41", "切片 a": "−0.67", "R²": "0.83"}.get(k)
    if new:
        set_para_text(row.cells[2].text_frame.paragraphs[0], new)
set_paras(find(s_h2, "回帰に使う点"), [
    "回帰に使う点：全ての点（生産者価格では3,771点）。点を除く根拠を用意できないため",
    "有意性：傾き・切片がそれぞれ0であるという帰無仮説のt検定。*は p < 0.05",
    "Nelson, Valin, et al. (2014) Fig. 3 と同じく、指標ごとに外生収量に対する単回帰を行った",
])
s_h2.notes_slide.notes_text_frame.text = """【説明のしかた】
・生産者価格の例：外生収量が10%ポイント増加すると、生産者価格は約4.1%低下する（傾き −0.41）。外生収量が変わらない点でも、生産者価格は約0.7%低下する（切片 −0.67）。生産者価格のばらつきの8割は外生収量で説明できる（R² 0.83）。
・切片が0でないのは、他の地域の収量変化による国際価格の変化を受けているため（Nelson の Fig. 3 の読み方）。

【想定Q&A】
Q：点に重みを付けないのはなぜか。
A：生産量の大小ではなく、各点の応答の傾向を見るため。生産量で重みを付けると、主要生産国の結果に寄る。"""

# ===== 補足3：列を「本編（全ての点）・上下5%除外・主要6品目」にする =====
set_text(find(s_h3, "上下5%の点を除かない場合"),
         "上下5%の点を除いた場合や主要6品目に限った場合も、各指標の傾きの符号は変わらなかった。")
tbl = [sh for sh in s_h3.shapes if sh.has_table][0].table
hdr = {1: "本編", 3: "上下5%除外", 5: "主要6品目"}
for j, t in hdr.items():
    set_para_text(tbl.cell(0, j).text_frame.paragraphs[0], t)
rows3 = {"最終収量": ["1.00", "1.00", "1.00", "0.99", "1.00", "1.00"],
         "収穫面積": ["−0.45", "0.66", "−0.34", "0.47", "−0.52", "0.71"],
         "生産量": ["0.50", "0.72", "0.49", "0.69", "0.42", "0.65"],
         "純輸入量": ["−0.41", "0.13", "−0.36", "0.49", "−0.33", "0.06"],
         "消費量": ["0.11", "0.38", "0.06", "0.22", "0.11", "0.40"],
         "生産者価格": ["−0.41", "0.83", "−0.36", "0.80", "−0.43", "0.82"]}
for row in tbl.rows:
    k = row.cells[0].text.strip()
    if k in rows3:
        for j, v in enumerate(rows3[k], 1):
            set_para_text(row.cells[j].text_frame.paragraphs[0], v)
set_paras(find(s_h3, "本編："), [
    "本編：全ての点の回帰。上下5%除外：外生収量・各指標のどちらかが上下5%に入る点を除いた回帰",
    "主要6品目：小麦・米・トウモロコシ・その他の穀物・油糧作物・甘味資源作物（1,712点、全ての点）",
])
s_h3.notes_slide.notes_text_frame.text = """【説明のしかた】
・本編は全ての点で回帰している（点を除く根拠を用意できないため。Nelson et al. 2014 と同じ）。
・上下5%を除くと（全3,771点のうち約12〜16%を除く）、収穫面積の傾きは −0.34（R² 0.47）、純輸入量は −0.36（R² 0.49）になる。
・主要6品目だけの場合：外生収量の平均は2.1%（全品目では3.9%）。
・どの場合も傾きの符号は同じなので、「外生収量の増加が大きいほど、生産者価格・収穫面積・純輸入量が減少する」という結論は変わらない。"""

# ===== 小麦：中国の0.00%の理由とノートの言い回し =====
notes_replace(s_wht, [
    ("・中国の小麦の外生収量は 0.00%。入力（ClimateShifters2）の中国の値の扱いは未確認。",
     "・中国の小麦の外生収量は 0.00%。入力データ（ClimateShifters2）で、中国本土（CHM、台湾を含む）の小麦・大麦・その他の穀物の気候変動の影響がほぼ0（年率 2×10⁻¹⁰）になっているため。オゾン濃度の変化の影響も、中国本土の値がない。AIM-ALPHA の計算ではなく、入力データの段階の値である。"),
    ("・自分の地域の外生収量がほとんど変わらなくても（アフリカ・東南アジア）、",
     "・外生収量があまり変わらない流域でも（アフリカ・東南アジアの一部）、"),
])
notes_replace(s_wht, [
    ("Q：純輸入量の値が大きい国があるのはなぜか。",
     "Q：中国の小麦が変化していないのはなぜか。\nA：入力データで中国本土の小麦の気候変動の影響がほぼ0になっているため（作成者に理由を確認中）。\nQ：純輸入量の値が大きい国があるのはなぜか。"),
])

p.save(OUT)
print("ok", len(p.slides))
