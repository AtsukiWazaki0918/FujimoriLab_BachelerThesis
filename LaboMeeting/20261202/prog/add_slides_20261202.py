"""12/2 全体ゼミ資料に③〜⑤のスライドを追加し、ページ番号と参考文献を更新する（手作業の修正を残すため、現在のファイルを直接編集）"""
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


new = []

# ============ ③ 中間報告時点の方針 ============
s = p.slides.add_slide(layout); new.append(s)
title(s, "中間報告時点の方針", "研究目的")
lead(s, "中間報告では、気候変動と緩和策が農業経済に与える影響をAIM-ALPHAで推計し、他のモデルの結果と比較することで、AIM-ALPHAの応答特性を明らかにすることを目的とした。", h=1.2)
table(s, [["シナリオ名", "緩和策", "気候"],
          ["Baseline", "BaU", "NoCC"],
          ["RCP26", "BaU", "RCP2.6"],
          ["RCP70", "BaU", "RCP7.0"],
          ["RCP26_MITI", "500C", "RCP2.6"]],
      1.4, 2.6, 7.2, [2.8, 2.2, 2.2], rowh=0.42, hl=(1, 3))
tb(s, 0.4, 4.95, 9.2, 2.0, [
    "BaU：緩和策を実施しない。500C：2018年以降の累積CO₂排出量を500 GtCO₂に制限する",
    "NoCC：気候が現在から変化しない。RCP2.6・RCP7.0：2100年の放射強制力が2.6・7.0 W/m²となる気候",
    [("今回の報告では、RCP70とBaselineの差（気候変動の影響）を分析した（表の色付きの行）", {"bold": True})],
], bullet=True, space=6)
caption(s, "表：中間報告で設定したシナリオ（社会経済条件はいずれもSSP2）", 1.4, 2.28, 7.2, 0.3)
page(s)
notes(s, """【論理の流れ】
・中間報告で立てた目的と、そのためのシナリオを確認する。
・今回はそのうち、気候変動の影響（RCP70 − Baseline）だけを分析した。緩和策は今後。

【キーワード】
・BaU：緩和策を実施しないシナリオ。
・500C：2018年以降の累積CO₂排出量を500 GtCO₂に制限する（1.5℃目標に対応）。
・RCP26（BaU と RCP2.6 の組み合わせ）は現実には起きないが、気候変動の影響を緩和策の影響と分けて取り出すために置いている。

【必ず言うこと】
・今日の結果は気候変動の影響のみ。

【想定Q&A】
Q：なぜ RCP7.0 から始めたのか。
A：気候変動の影響が最も大きく、指標の変化を確認しやすいため。
Q：応答特性とは何か。
A：同じ収量の変化を与えたときに、モデルが価格・収穫面積・貿易・消費をどの程度変化させるか。""")

# ============ ④-0 分析の条件 ============
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "分析の条件")
lead(s, "SSP2・緩和策なしのもとで、RCP7.0とNoCCの2050年の値の差を、国×流域×品目ごとに求めた。")
table(s, [["項目", "内容"],
          ["モデル", "AIM-ALPHA（需要側：166か国、供給側：400の生産ユニット）"],
          ["シナリオ", "SSP2、BaU。RCP7.0とNoCCの差"],
          ["オゾン", "オゾン濃度の変化による収量の変化は含めない"],
          ["対象年", "2050年"],
          ["単位", "国×流域×品目（一次作物13品目）。3,771点"],
          ["指標", "Nelson, Valin, et al. (2014) と同じ定義の7指標"],
          ["重み", "付けない"]],
      0.4, 2.1, 9.2, [1.6, 7.6], rowh=0.45)
tb(s, 0.4, 5.85, 9.2, 1.1, [
    "YEXO・YTOT・AREA・PRODは流域の値、TRSH・CONS・PRICEは国の値を用いた",
    "生産ユニットは国境とFAOの流域区分から定義される (Totake et al., 2026)",
], bullet=True, space=4)
page(s)
notes(s, """【論理の流れ】
・ここから進捗。Nelson と同じ指標を、AIM-ALPHA の結果から国×流域×品目ごとに計算した。
・点の数は 3,771（国×流域×品目のうち、生産があるもの）。

【キーワード】
・生産ユニット：国境と FAO の 230 の主要流域区分から定義される、供給側の単位。
・13品目：小麦、米、トウモロコシ、その他の穀物、油糧作物、砂糖作物、イモ類、豆類、ナッツ類、野菜、果物、嗜好作物、香辛料（品目コード wht, rce, mze, crl, ocr, sgr, str, pls, nut, vgt, frt, stm, spc）。

【必ず言うこと】
・TRSH・CONS・PRICE は国の値なので、同じ国の流域には同じ値が入る。
・点に重みは付けていない（生産量の小さい流域も1点として数える）。

【想定Q&A】
Q：なぜオゾンを含めないのか。
A：気候変動そのものによる収量の変化を見るため。中間報告のシナリオ（RCP70）はオゾン濃度の変化を含むが、今回はオゾン濃度の変化を含めない版どうしの差をとった。
Q：なぜ国×流域×品目の単位にしたのか。
A：AIM-ALPHA が計算している最も細かい単位で、地域差・作物差を最も詳しく見られるため。
Q：Nelson と比べて単位が違うが、比較してよいか。
A：今回は Nelson の数値と比べるのではなく、指標の定義と解釈の枠組みを借りている。""")

# ============ ④-1 指標の分布 ============
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "指標の分布")
lead(s, "外生収量が平均3.9%増加し、生産者価格は平均2.3%、収穫面積は平均3.0%減少した。結果として、生産量の変化は平均0.4%にとどまった。")
pic(s, FIG + "01_box_nelson_item_basin.png", 0.4, 2.0, w=5.6)
caption(s, "図：各指標の分布（AIM-ALPHA、2050年、RCP7.0−NoCC）。箱：25〜75%、ひげ：5〜95%、太線：中央値、赤点線：平均", 0.4, 6.27, 5.6, 0.6)
tb(s, 6.25, 2.0, 3.35, 4.8, [
    "最終的な収量の分布は、外生収量の分布とほぼ一致する",
    "純輸入の変化は平均1.5%ポイントで、ばらつきが最も大きい",
    "消費量の変化は平均0.8%で、ばらつきが最も小さい",
    "Nelson, Valin, et al. (2014) とは外生収量の変化の符号が逆である（平均−17%）",
], bullet=True, space=10)
page(s)
notes(s, """【論理の流れ】
・全体の傾向：外生収量は平均で上がる → 生産者価格が下がる → 収穫面積が減る → 生産量はほとんど変わらない。
・Nelson では外生収量が下がっていたので、各指標の変化の符号も逆になる。読み方は同じ。

【キーワード】
・平均：YEXO +3.93%、YTOT +3.93%、AREA −2.96%、PROD +0.43%、TRSH +1.50%ポイント、CONS +0.81%、PRICE −2.27%。
・SD：YEXO 9.57、AREA 5.33、PROD 5.61、TRSH 10.94、CONS 1.70、PRICE 4.28。

【必ず言うこと】
・外生収量が平均で上がっているのは、RCP7.0 の 2050 年では高緯度を中心に収量が上がるため（前の Jägermeyr の地図とは条件が違う）。
・ばらつきが大きいので、地域・作物ごとに見る必要がある（次の2枚）。

【想定Q&A】
Q：Nelson と符号が逆なのはなぜか。
A：Nelson は RCP8.5・CO₂施肥なしで、外生収量が平均17%下がる条件。今回は RCP7.0 の 2050 年で、外生収量は平均3.9%上がる。
Q：最終的な収量が外生収量とほぼ同じなのはなぜか。
A：AIM-ALPHA では収量を外生で与えるため。最終的な収量が外生収量と違うのは、灌漑・天水の配分や流域内の配分が変わる場合に限られる。
Q：ばらつきは地域差によるものか、作物差によるものか。
A：今回はどちらが大きいかまでは分けていない。""")

# ============ ④-2 外生収量との関係 ============
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "外生収量の変化と各指標の変化の関係")
lead(s, "外生収量の増加が大きい点ほど、生産者価格・収穫面積・純輸入の減少が大きかった。生産量は外生収量の変化の約半分だけ変化した。")
pic(s, FIG + "02_scatter_yexo_item_basin.png", 0.4, 2.0, w=6.0)
caption(s, "図：外生収量の変化と各指標の変化（点：国×流域×品目、直線：上下5%を除いた点の回帰直線）", 0.4, 6.37, 6.0, 0.5)
table(s, [["指標", "傾き", "R²"],
          ["YTOT", "1.00", "0.99"],
          ["AREA", "−0.34", "0.47"],
          ["PROD", "0.49", "0.69"],
          ["TRSH", "−0.36", "0.49"],
          ["CONS", "0.06", "0.22"],
          ["PRICE", "−0.36", "0.80"]],
      6.65, 2.0, 2.95, [1.15, 0.9, 0.9], rowh=0.42)
tb(s, 6.65, 5.1, 2.95, 1.2, "傾き：外生収量の変化1%あたりの各指標の変化（%、TRSHは%ポイント）", size=14)
page(s)
notes(s, """【論理の流れ】
・前のスライドのばらつきが、外生収量の違いでどの程度説明できるかを見る。
・外生収量が上がる → 生産者価格が下がる（傾き −0.36、R² 0.80）→ 収穫面積が減る（−0.34）、純輸入が減る（−0.36）。
・最終的な収量は外生収量とほぼ同じ（傾き 1.00）。生産量の変化は外生収量の変化の約半分（傾き 0.49）。

【キーワード】
・傾き：外生収量が1%変わったときの各指標の変化。Nelson の Fig. 3 と同じ見方。
・切片：外生収量が変わらない点での変化。収穫面積の切片 −2.02、純輸入の切片 +2.07 は、自分の収量が変わらなくても、他の地域の収量変化を受けた価格の変化で面積が減り、輸入が増えることを示す。

【必ず言うこと】
・Nelson の整理で読むと、AIM-ALPHA では集約化（最終的な収量の調整）はほとんど起きず、収穫面積と純輸入の変化が大きい。
・生産量の変化は外生収量の変化の約半分にとどまる。

【想定Q&A】
Q：なぜ上下5%を除いたのか。
A：外れ値で回帰直線が動くのを避けるため。除いた点は図に灰色の丸で示している。
Q：TRSH の点が0に横一列に並ぶのはなぜか。
A：貿易のない品目・国では TRSH が0になるため。
Q：CONS の R² が低いのはなぜか。
A：消費量は価格に対してあまり変化しないため、変化そのものが小さい。""")

# ============ ④-3 小麦 ============
s = p.slides.add_slide(layout); new.append(s)
title(s, "現在までの進捗", "小麦の地域別の変化")
lead(s, "小麦の生産者価格はパキスタン・サウジアラビアを除く全ての国で低下し、収穫面積はパキスタンを除く全ての流域で減少した。")
pic(s, FIG + "03_map_basin_WHT.png", 0.4, 1.85, h=4.85)
caption(s, "図：小麦の各指標の変化（2050年、RCP7.0−NoCC、%）。赤：増加、青：減少", 0.4, 6.75, 5.3, 0.3)
tb(s, 5.85, 2.0, 3.75, 4.9, [
    "外生収量は北米・欧州・インド・オセアニアで10%以上増加した",
    "外生収量が23%減少したパキスタンでは、生産者価格が11%上昇し、収穫面積が10%前後増加した",
    "純輸入は北米・欧州・オセアニアで減少し、アフリカ・中東・東南アジアで増加した",
], bullet=True, space=10)
page(s)
notes(s, """【論理の流れ】
・前のスライドの関係が、地域ごとにどう表れるかを小麦で確認する。
・見る順番：YEXO（どこで収量が上がるか）→ PRICE（ほぼ全ての国で下がる）→ AREA（ほぼ全ての流域で減る）→ TRSH（収量が大きく上がった地域で減り、それ以外で増える）。

【キーワード（地域の中央値）】
・YEXO：オセアニア +18.8%、米国 +17.0%、インド +17.0%、欧州 +14.0%、カナダ +12.0%。中国・東南アジア・サブサハラアフリカはほぼ0。
・TRSH：サブサハラアフリカ +32.8%ポイント、東南アジア +14.3、中東・北アフリカ +10.6。オセアニア −6.6、米国 −5.9、欧州 −3.7。

【必ず言うこと】
・自分の地域の収量がほとんど変わらなくても（アフリカ・東南アジア）、生産者価格が下がり、収穫面積が減り、純輸入が増えている。前のスライドの切片の話と対応する。
・パキスタンは外生収量が大きく下がった例外で、価格が上がり面積が増えている。

【想定Q&A】
Q：なぜ小麦を例にしたのか。
A：外生収量が上がる地域と変わらない地域がはっきり分かれ、指標の変化が地図で読み取りやすいため。
Q：TRSH の値が大きい国があるのはなぜか。
A：基準の生産量が小さい国では、純輸入の変化を生産量で割った値が大きくなるため。""")

# ============ ⑤ 今後の方針 ============
s = p.slides.add_slide(layout); new.append(s)
title(s, "今後の方針")
lead(s, "AIM-ALPHAの結果を他のモデルの結果と比較し、その後、緩和策のシナリオを分析する。")
steps = [("1", "他のモデルとの比較", ["AIM-ALPHAの結果を、Xia et al. (2026) で用いられたモデルの結果と同じ指標で比べる", "対象：AIM-Hub、ENVISAGE、GCAM、GLOBIOM、IMPACT"]),
         ("2", "緩和策の分析", "RCP26_MITIとRCP26の差（緩和策の影響）を、今回と同じ方法で分析する")]
for i, (n, h, d) in enumerate(steps):
    y = 2.3 + i * 2.1
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.5), Inches(y), Inches(0.8), Inches(0.8))
    c.fill.solid(); c.fill.fore_color.rgb = rgb(B2); c.line.fill.background()
    tf = c.text_frame; tf.margin_left = tf.margin_right = 0
    r = tf.paragraphs[0].add_run(); r.text = n; set_run(r, 28, "FFFFFF", True)
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tb(s, 1.6, y, 8.0, 0.5, h, size=22, bold=True, color=B3)
    tb(s, 1.6, y + 0.55, 8.0, 1.2, d, size=18)
page(s)
notes(s, """【論理の流れ】
・まず他のモデルの結果から同じ指標を求めて比べ、AIM-ALPHA の結果の位置づけを確認する。
・その後、緩和策のシナリオを同じ方法で分析する。

【必ず言うこと】
・比較に使うのは Xia et al. (2026) の公開データ（AIM-Hub、ENVISAGE、GCAM、GLOBIOM、IMPACT）。

【想定Q&A】
Q：他のモデルのデータは国×流域×品目の単位であるのか。
A：他のモデルは17地域・5作物程度の単位なので、比較するときは AIM-ALPHA の結果を同じ単位に集計する。
Q：いつまでに行うか。
A：（日程を入れる）""")

# ============ 参考文献を末尾へ移し、2本を追加 ============
refs = p.slides[6]
for shp in refs.shapes:
    if shp.has_text_frame and shp.text_frame.text.startswith("Hatfield"):
        tf = shp.text_frame
        base = tf.paragraphs[-1]
        for t in ["Totake, R., Yoshida, H., Hasegawa, T., Tsuchiya, K., Fujimori, S.(2026): AIM-ALPHA v1.0: A partial equilibrium model of global agriculture and land use at basin-level resolution（投稿中）",
                  "Xia, S., Hasegawa, T., Jansakoo, T., Mason-D'Croz, D., Tsuchiya, K., Fujimori, S., et al.(2026): Ozone pollution reduction partially offsets the negative impact of climate change mitigation efforts on global hunger Nature Food: https://doi.org/10.1038/s43016-026-01322-3"]:
            np_ = copy.deepcopy(base._p)
            for r in np_.findall(qn("a:r"))[1:]:
                np_.remove(r)
            np_.find(qn("a:r")).find(qn("a:t")).text = t
            base._p.addnext(np_)
            base = tf.paragraphs[-1]
        for pa in tf.paragraphs:
            for r in pa.runs:
                r.font.size = Pt(16)
            pa.space_after = Pt(8)
sldIdLst = p.slides._sldIdLst
ids = list(sldIdLst)
sldIdLst.remove(ids[6])
sldIdLst.append(ids[6])

# ============ ページ番号 ============
N = len(p.slides)
for i, s in enumerate(p.slides, 1):
    for shp in s.shapes:
        if shp.has_text_frame and re.fullmatch(r"\d+ / \d+", shp.text_frame.text.strip()):
            runs = shp.text_frame.paragraphs[0].runs
            runs[0].text = f"{i} / {N}"
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
p.save(OUT)
print("slides", N)
