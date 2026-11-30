// build_slides_20261202.js : 12/2 全体ゼミ資料（表紙〜既往研究）を作る（pptxgenjs。2026-11-28）
//   入力 : ../資料に使用/引用図/*.png（論文の図を切り出したもの）
//   出力 : ../20261202_和崎敦貴_全体ゼミ.pptx
const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_4x3"; // 10 x 7.5 in
pres.author = "和崎敦貴";
pres.title = "全体ゼミ 2026/12/2";

const F = "Calibri";
const B1 = "9DB8D8", B2 = "2E5C8A", B3 = "1F3864", TX = "262626";
const OR = "ED7D31", ORL = "FBE5D6", GR = "70AD47", GO = "BF8F00";
const TOTAL = 7;
const IMG = __dirname + "/../資料に使用/引用図/";

function pageNo(s, n) {
  s.addText(`${n} / ${TOTAL}`, { x: 8.6, y: 7.1, w: 1.2, h: 0.3, fontFace: F, fontSize: 11, color: TX, align: "right", margin: 0, isTextBox: true });
}
function title(s, main, sub) {
  s.addText([
    { text: main, options: { fontSize: 28, bold: true, color: B3 } },
    { text: "　" + sub, options: { fontSize: 20, bold: true, color: B2 } },
  ], { x: 0.4, y: 0.3, w: 9.2, h: 0.7, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
}
function lead(s, text, y = 1.1, h = 0.85) {
  s.addText(text, { x: 0.4, y, w: 9.2, h, fontFace: F, fontSize: 18, bold: true, color: TX, valign: "top", margin: 0, isTextBox: true });
}
function caption(s, text, x, y, w, h = 0.3) {
  s.addText(text, { x, y, w, h, fontFace: F, fontSize: 12, color: TX, valign: "top", margin: 0, isTextBox: true });
}

// ---------- 1 表紙 ----------
{
  const s = pres.addSlide();
  s.addText("気候変動及び緩和策の影響評価における\n世界農業経済モデルの応答特性の分析", {
    x: 0.6, y: 2.0, w: 8.8, h: 1.6, fontFace: F, fontSize: 30, bold: true, color: B3, align: "center", valign: "middle", isTextBox: true });
  s.addText("進捗報告：AIM-ALPHA における気候変動影響の伝わり方", {
    x: 0.6, y: 3.7, w: 8.8, h: 0.5, fontFace: F, fontSize: 20, color: B2, align: "center", isTextBox: true });
  s.addText("B4  和崎敦貴\n2026年12月2日(水)　藤森研 全体ゼミ", {
    x: 0.6, y: 5.0, w: 8.8, h: 0.9, fontFace: F, fontSize: 18, color: TX, align: "center", isTextBox: true });
  pageNo(s, 1);
  s.addNotes(
`【論理の流れ】
・前回（中間報告）からの進捗を報告する。今日の主眼は「AIM-ALPHA が気候変動による収量の変化を、経済の中でどう表現するか」。
・ALPHA の特徴（他モデルとの違い）までは踏み込まない。

【必ず言うこと】
・今回扱うのは気候変動のみ（緩和策は今後）。

【メモ】
・タイトルとサブタイトルは仮。発表の主眼に合わせて修正する。`);
}

// ---------- 2 目次 ----------
{
  const s = pres.addSlide();
  title(s, "目次", "");
  const items = [
    ["01", "背景"],
    ["02", "既往研究『Nelson, Valin, et al. (2014)：収量の変化に対する経済モデルの応答』"],
    ["03", "中間報告時点の方針"],
    ["04", "現在までの進捗"],
    ["05", "今後の方針"],
    ["06", "参考文献"],
  ];
  items.forEach(([n, t], i) => {
    const y = 1.35 + i * 0.9;
    s.addText(n, { x: 0.6, y, w: 0.9, h: 0.6, fontFace: F, fontSize: 28, bold: true, color: B2, valign: "middle", margin: 0, isTextBox: true });
    s.addText(t, { x: 1.6, y, w: 7.9, h: 0.6, fontFace: F, fontSize: 20, color: TX, valign: "middle", margin: 0, isTextBox: true });
  });
  pageNo(s, 2);
  s.addNotes(
`【論理の流れ】
・背景 → 既往研究（Nelson の整理）→ 中間報告の方針 → 進捗 → 今後の方針、の順。
・既往研究は Nelson, Valin, et al. (2014, PNAS) の1本。進捗の解釈の枠組みとして使う。`);
}

// ---------- 3 背景1 ----------
{
  const s = pres.addSlide();
  title(s, "背景", "気候変動による収量の変化");
  lead(s, "気候変動は作物の収量を変化させ、変化の向きと大きさは地域と作物によって異なる。", 1.1, 0.5);
  s.addText([
    { text: "収量は最適温度までは気温とともに上がり、それを超えると下がる (Hatfield & Prueger, 2015)", options: { bullet: true, breakLine: true } },
    { text: "トウモロコシは低緯度を中心に広く減り、小麦は高緯度で増える", options: { bullet: true } },
  ], { x: 0.4, y: 1.7, w: 9.2, h: 1.2, fontFace: F, fontSize: 18, color: TX, valign: "top", paraSpaceAfter: 4, margin: 0, isTextBox: true });
  // 図 2210x690
  const w = 9.2, h = w * 690 / 2210;
  s.addImage({ path: IMG + "jag_fig3cd.png", x: 0.4, y: 3.05, w, h, altText: "Jägermeyr et al. (2021) Fig. 3c,d" });
  s.addText("トウモロコシ", { x: 0.45, y: 3.05, fill: { color: "FFFFFF" }, w: 2.0, h: 0.35, fontFace: F, fontSize: 18, bold: true, color: TX, margin: 0, isTextBox: true });
  s.addText("小麦", { x: 4.55, y: 3.05, fill: { color: "FFFFFF" }, w: 1.5, h: 0.35, fontFace: F, fontSize: 18, bold: true, color: TX, margin: 0, isTextBox: true });
  caption(s, "図：2069〜2099年の収量変化（1983〜2013年比、%）。SSP5-8.5、気候モデル×作物モデル（5×12）の中央値、CO₂施肥効果を含む。斜線は符号が一致する組み合わせが70%未満の地域。Jägermeyr et al. (2021) Fig. 3c,d より引用",
    0.4, 3.05 + h + 0.1, 9.2, 0.6);
  pageNo(s, 3);
  s.addNotes(
`【論理の流れ】
・収量は気温に対して山型に応答する → 最適温度との関係で地域差が出る → 地図で確認。
・この収量の変化が、次のスライドの経済モデルの入力になる。

【キーワード】
・最適温度：収量が最大になる気温。これより暑い低緯度では温暖化で収量が下がる。
・SSP5-8.5：最も排出の多いシナリオ。今回の ALPHA（RCP7.0・2050年）とは条件が違う。

【必ず言うこと】
・この図は「向きが地域・作物で違う」ことを示すために使う。条件（今世紀末、SSP5-8.5）は自分の分析と違う。
・CO₂ の施肥効果を含む結果である。

【想定Q&A】
Q：なぜ RCP7.0・2050年の図ではないのか。
A：既往研究に RCP7.0・2050年の収量変化の地図が見当たらなかった。Jägermeyr et al. (2021) は SSP1-2.6 と SSP5-8.5 のみ。ALPHA の入力（RCP7.0・2050年）は進捗の部分で示す。
Q：作物モデルは何か。
A：AgMIP の GGCMI Phase 3（12の作物モデル）。ALPHA の入力（Xia et al., 2026 経由）と同じ作物モデル群。

【用語】
・GGCMI：AgMIP の全球格子作物モデル相互比較。`);
}

// ---------- 4 背景2 ----------
{
  const s = pres.addSlide();
  title(s, "背景", "収量の変化が農業経済へ伝わる流れ");
  lead(s, "収量の変化は、農業経済モデルの中で、収穫面積・消費・貿易などの変化として農業経済に波及する。", 1.1, 0.85);
  // 図 1400x340
  const w = 9.2, h = w * 340 / 1400, y = 2.15;
  s.addImage({ path: IMG + "nelson_fig1.png", x: 0.4, y, w, h, altText: "Nelson, Valin, et al. (2014) Fig. 1" });
  // 経済モデル部分を強調する枠（次スライドとのつながり）
  s.addShape(pres.shapes.RECTANGLE, { x: 0.4 + w * 895 / 1400, y: y - 0.05, w: w * 500 / 1400, h: h + 0.1,
    fill: { type: "none" }, line: { color: OR, width: 2.5, dashType: "dash" } });
  caption(s, "図：気候から作物・経済への影響の連鎖。Nelson, Valin, et al. (2014) Fig. 1 より引用", 0.4, y + h + 0.12, 9.2);
  s.addText([
    { text: "気候モデルの気温・降水量の変化を、作物モデルが収量の変化に変換し、経済モデルに入力する", options: { bullet: true, breakLine: true } },
    { text: "経済モデルは、収量の変化に応じた面積・収量・消費・貿易の変化を出力する", options: { bullet: true, breakLine: true } },
    { text: "地域差のある収量の変化は、生産量や価格の地域差を生む (Müller & Robertson, 2014)", options: { bullet: true } },
  ], { x: 0.4, y: 4.85, w: 9.2, h: 2.1, fontFace: F, fontSize: 18, color: TX, valign: "top", paraSpaceAfter: 6, margin: 0, isTextBox: true });
  pageNo(s, 4);
  s.addNotes(
`【論理の流れ】
・前のスライドの収量の変化は、気候モデル → 作物モデル → 経済モデルの順に受け渡される。
・今日見るのは右端の「経済モデル」（オレンジの点線の枠）の中で何が起きるか。次のスライドで中身を説明する。

【キーワード】
・GCM（気候モデル）：気温・降水量などの将来の変化を計算する。
・GGCM（作物モデル）：気候の変化から収量の変化を計算する。経済の応答は含まない。
・経済モデル：収量の変化を受けて、価格・面積・消費・貿易などを計算する。

【必ず言うこと】
・オレンジの枠の中身が次のスライド。

【想定Q&A】
Q：ALPHA はこの図のどこに当たるか。
A：右端の経済モデル（部分均衡モデル）。`);
}

// ---------- 5 既往研究1 ----------
{
  const s = pres.addSlide();
  title(s, "既往研究", "収量の変化が経済に伝わる4つの経路");
  lead(s, "Nelson, Valin, et al. (2014) は、収量の変化に対する経済モデルの応答を、価格を起点とする4つの経路と7つの指標で整理した。", 1.1, 0.85);

  // 経済モデル内部（オレンジ枠）
  const fx = 0.4, fy = 1.95, fw = 9.2, fh = 2.55;
  s.addShape(pres.shapes.RECTANGLE, { x: fx, y: fy, w: fw, h: fh, fill: { color: "FFFFFF" }, line: { color: OR, width: 2.5 } });
  s.addText("経済モデルの内部（解釈）", { x: fx + 0.1, y: fy + 0.05, w: 3.5, h: 0.32, fontFace: F, fontSize: 14, bold: true, color: OR, margin: 0, isTextBox: true });

  const cy = fy + 0.4; // 内容の上端
  const ch = 1.75;      // 内容の高さ
  const box = (x, w, text, fill, color, line) => s.addShape(pres.shapes.RECTANGLE, {
    x, y: cy + (ch - 0.9) / 2, w, h: 0.9, fill: { color: fill }, line: { color: line || fill, width: 1 } });
  const arrow = (x) => s.addShape(pres.shapes.RIGHT_ARROW, { x, y: cy + ch / 2 - 0.18, w: 0.35, h: 0.36, fill: { color: GO }, line: { color: GO } });

  // YEXO
  box(0.6, 1.3, "", GR, "FFFFFF");
  s.addText([{ text: "YEXO", options: { bold: true, breakLine: true } }, { text: "収量↓" }],
    { x: 0.6, y: cy + (ch - 0.9) / 2, w: 1.3, h: 0.9, fontFace: F, fontSize: 18, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
  arrow(1.95);
  // PRICE
  box(2.35, 1.55, "", OR);
  s.addText([{ text: "PRICE", options: { bold: true, breakLine: true } }, { text: "価格↑" }],
    { x: 2.35, y: cy + (ch - 0.9) / 2, w: 1.55, h: 0.9, fontFace: F, fontSize: 18, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
  arrow(3.95);
  // 4つの経路
  const paths = ["①集約化", "②収穫面積", "③消費", "④貿易"];
  const ph = 0.4, pg = 0.05;
  paths.forEach((a, i) => {
    const y = cy + i * (ph + pg);
    s.addShape(pres.shapes.RECTANGLE, { x: 4.35, y, w: 2.75, h: ph, fill: { color: ORL }, line: { color: OR, width: 1 } });
    s.addText(a,
      { x: 4.45, y, w: 2.6, h: ph, fontFace: F, fontSize: 18, color: TX, valign: "middle", margin: 0, isTextBox: true });
  });
  arrow(7.15);
  // PROD
  box(7.55, 1.85, "", B2);
  s.addText([{ text: "PROD", options: { bold: true, breakLine: true } }, { text: "生産量" }],
    { x: 7.55, y: cy + (ch - 0.9) / 2, w: 1.85, h: 0.9, fontFace: F, fontSize: 18, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText("※変化が順に伝わるという説明は解釈であり、実際のモデルは全ての変数を同時に解いている", {
    x: fx + 0.1, y: fy + fh - 0.3, w: fw - 0.2, h: 0.26, fontFace: F, fontSize: 12, color: TX, margin: 0, isTextBox: true });

  // 定義の表
  const hdr = () => ({ bold: true, color: "FFFFFF", fill: { color: B3 } });
  const rows = [
    [{ text: "指標", options: hdr() }, { text: "定義（2050年、気候変動シナリオと基準シナリオの差）", options: hdr() }],
    ["YEXO", "入力：作物モデルの収量変化を各モデルの作物・地域に集約した値"],
    ["YTOT", "投入の集約化など経済の応答を経た最終的な収量の変化率"],
    ["AREA", "収穫面積の変化率"],
    ["PROD", "生産量の変化率"],
    ["TRSH", "純輸入の変化量 ÷ 基準シナリオの生産量"],
    ["CONS", "消費量の変化率"],
    ["PRICE", "生産者価格の変化率（生産量で加重平均）"],
  ].map((r, i) => i === 0 ? r : [{ text: r[0], options: { bold: true } }, { text: r[1] }]);
  s.addTable(rows, { x: 0.4, y: 4.6, w: 9.2, colW: [1.3, 7.9], rowH: 0.3, fontFace: F, fontSize: 18, color: TX,
    border: { type: "solid", pt: 0.75, color: B1 }, valign: "middle", margin: [0, 0.08, 0, 0.08] });
  pageNo(s, 5);
  s.addNotes(
`【論理の流れ】
・前のスライドのオレンジの枠（経済モデル）の中身。
・収量が下がる → 供給曲線が左に動き価格が上がる → その価格の変化に対して4つの経路で応答する → 結果として生産量が決まる。
・進捗では、この4つの経路と7つの指標で ALPHA の結果を読む。

【キーワード】
・①集約化：価格が上がると、同じ面積により多くの投入をして収量を回復させる。YTOT と YEXO の差に表れる。
　具体例：肥料・農薬の投入を増やす、灌漑を導入・拡大する、労働や機械（資本）を多く投入する、高収量の品種に切り替える。
　一般均衡モデルでは「地代が上がると、土地の代わりに労働・資本の投入が増える」という形で表される（Nelson, van der Mensbrugghe, et al., 2014）。
・②収穫面積：価格が上がると作付けを広げる。
・③消費：価格が上がると消費を減らす。
・④貿易：影響の小さい地域が生産を増やし、影響の大きい地域は輸入で補う。

【必ず言うこと】
・順番に伝わるという説明は解釈。モデルは全ての変数を同時に解いて均衡を求めている。
・TRSH だけは変化率ではなく、純輸入の変化を基準の生産量で割った値。
・YEXO は入力、YTOT は経済の応答を経た後の収量。
・YEXO は「作物モデルの収量変化そのもの」ではない。各経済モデルが、作物モデルの格子ごとの収量変化を、自分の作物区分・地域区分に集約した値。そのため、同じ作物モデルの結果を与えても、モデルによって YEXO の値は少し違う。
　Nelson も、YEXO のばらつきのうち経済モデルによる部分は、作物・地域の区分とショックの与え方の違いによるものだと述べている。

【想定Q&A】
Q：AREA は作付面積か収穫面積か。
A：Nelson の本文は "crop area" とのみ書いている。AgMIP の報告様式は収穫面積。ALPHA の値も収穫面積（qlHarvWat）で計算している。
Q：「集約化」とは具体的に何か。
A：同じ面積あたりの投入を増やして収量を上げること。肥料・農薬、灌漑、労働・機械の追加、品種の切り替えなど。
Q：同じ作物モデルの結果なのに、なぜモデルごとに YEXO が違うのか。
A：格子ごとの収量変化を、各モデルの作物区分・地域区分に集約してから入力するため。区分の切り方と集約の重みがモデルごとに違う。
Q：PRICE は何の価格か。
A：生産者価格。生産量で加重平均し、GDP デフレーターで実質化したもの。

【用語】
・供給曲線：価格と供給量の関係。収量が下がると同じ価格での供給量が減る（左に動く）。`);
}

// ---------- 6 既往研究2 ----------
{
  const s = pres.addSlide();
  title(s, "既往研究", "収量の低下は価格と面積で吸収される");
  lead(s, "9つの経済モデルに同じ収量の変化を与えた結果、外生収量の17%の低下に対して、生産量の減少は2%にとどまった。", 1.1, 0.85);
  // 図 1105x710
  const w = 5.3, h = w * 710 / 1105, y = 2.0;
  s.addImage({ path: IMG + "nelson_fig2.png", x: 0.4, y, w, h, altText: "Nelson, Valin, et al. (2014) Fig. 2" });
  caption(s, "図：7指標の分布（箱：25〜75%、ひげ：5〜95%、太線：中央値、赤点線：平均）。Nelson, Valin, et al. (2014) Fig. 2 より引用",
    0.4, y + h + 0.05, 5.6, 0.45);
  // 数値のコールアウト
  const calls = [["YEXO", "−17%", GR], ["AREA", "+11%", OR], ["PRICE", "+20%", OR], ["PROD", "−2%", B2]];
  calls.forEach(([k, v, c], i) => {
    const cy = 2.0 + i * 0.95;
    s.addText(v, { x: 6.3, y: cy, w: 2.1, h: 0.85, fontFace: F, fontSize: 50, bold: true, color: c, align: "right", valign: "middle", margin: 0, isTextBox: true });
    s.addText(k, { x: 8.5, y: cy, w: 1.1, h: 0.85, fontFace: F, fontSize: 18, bold: true, color: TX, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([
    { text: "応答の向きは全モデル共通、大きさはモデル・作物・地域で大きく異なる", options: { bullet: true, breakLine: true } },
    { text: "条件：RCP8.5、CO₂施肥なし、2050年、4作物群×13地域×7シナリオ×9モデル", options: { bullet: true } },
  ], { x: 0.4, y: 6.0, w: 9.2, h: 0.95, fontFace: F, fontSize: 18, color: TX, valign: "top", paraSpaceAfter: 2, margin: 0, isTextBox: true });
  pageNo(s, 6);
  s.addNotes(
`【論理の流れ】
・前のスライドの経路が、実際の結果ではどう表れるか。
・外生収量 −17% → 価格 +20%、収穫面積 +11% → 生産量は −2% にとどまる。収量の低下の多くは、価格と面積の変化に吸収される。
・進捗では、同じ7指標を ALPHA で作り、同じ見方で読む。

【キーワード】
・YEXO −17%：作物モデルが与えた収量の低下（平均）。
・YTOT −11%：集約化で収量の低下の一部が戻る。
・CONS −3%：消費はあまり動かない（需要は価格に対して非弾力的）。

【必ず言うこと】
・応答の向きは共通だが、大きさはモデルによって大きく違う。
・この研究は CO₂ の施肥効果を含まない。前の地図（Jägermeyr）は含む。

【想定Q&A】
Q：TRSH の平均がほぼ0なのはなぜか。
A：純輸入は地域の間で合計すると0になるため。ばらつき（SD 0.26）は大きい。
Q：n＝2,891 の内訳は。
A：4作物群×13地域×7シナリオ×9モデル。生産・消費がない組み合わせを除くので、全ての積より少ない。

【用語】
・箱ひげ図：箱が25〜75%、ひげが5〜95%の範囲。`);
}

// ---------- 7 参考文献 ----------
{
  const s = pres.addSlide();
  title(s, "参考文献", "");
  const refs = [
    "Hatfield, J.L., Prueger, J.H.(2015): Temperature extremes: Effect on plant growth and development Weather and Climate Extremes: https://doi.org/10.1016/j.wace.2015.08.001",
    "Jägermeyr, J., Müller, C., Ruane, A.C., Elliott, J., Balkovic, J., Castillo, O., et al.(2021): Climate impacts on global agriculture emerge earlier in new generation of climate and crop models Nature Food: https://doi.org/10.1038/s43016-021-00400-y",
    "Müller, C., Robertson, R.D.(2014): Projecting future crop productivity for global economic modeling Agricultural Economics: https://doi.org/10.1111/agec.12088",
    "Nelson, G.C., Valin, H., Sands, R.D., Havlík, P., Ahammad, H., Deryng, D., et al.(2014): Climate change effects on agriculture: Economic responses to biophysical shocks Proceedings of the National Academy of Sciences: https://doi.org/10.1073/pnas.1222465110",
  ];
  s.addText(refs.map((r, i) => ({ text: r, options: { breakLine: i < refs.length - 1 } })), {
    x: 0.4, y: 1.2, w: 9.2, h: 5.2, fontFace: F, fontSize: 16, color: TX, valign: "top", paraSpaceAfter: 12, margin: 0, isTextBox: true });
  s.addText("※著者姓のアルファベット順", { x: 0.4, y: 6.6, w: 5, h: 0.35, fontFace: F, fontSize: 14, color: TX, margin: 0, isTextBox: true });
  pageNo(s, 7);
}

pres.writeFile({ fileName: __dirname + "/../20261202_和崎敦貴_全体ゼミ.pptx" }).then(f => console.log(f));
