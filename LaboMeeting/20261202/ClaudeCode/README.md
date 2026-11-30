# LaboMeeting/20261202：12/2 全体ゼミの資料用の図

## インドの作物区分別の収穫面積の差（`output/fig_area_IND.png`。2026-11-27）
- 目的：インドで RIC の面積が増えないのは、価格が上がった SGC・CGR に土地を回したためか、を確かめる
- モデル：AIM-ALPHA（`OneTime/20261126/data/all_scenario_World.gdx` を直接読む。大きいのでコピーしない）
- シナリオ：RCP7.0・オゾンなし（`SSP2_BaU_CS_RCP70_woO3`）− 気候変動なし（`SSP2_BaU_CS_NoCC_woO3`）
- 面積：`qlHarvWat_load`（収穫面積 [1000 ha]）を流域について足す。灌漑・天水は別にも出す
- 作物区分：OneTime/20261126 と同じ（WHT, RIC, CGR = mze + crl, OSD, SGC, VFN = str + pls + nut + vgt + frt, OCR = stm + spc、CRP = 13 品目の和）
- 図：3 パネル（灌漑 + 天水、灌漑、天水）。棒 = 作物区分の差（正は上へ、負は下へ積む）、黒の点と線 = CRP の差。縦軸の範囲は 3 つで同じ。色は OneTime/20261125 の fig3_alpha_region.R と同じ
- 確認：2050 年の灌漑 + 天水の差を NoCC 比にすると、OneTime/20261126 の `fig_ts_region.csv` の IND の AREA（RIC −0.73%、SGC +13.9%、WHT −10.8% など）と一致

## 発表用：灌漑 + 天水だけの版（`output/fig_area_IND_total.png`。2026-11-27）
- `fig_area_IND.png` の左のパネル（灌漑 + 天水）だけを 4:3 に近い形で描いた。データは同じ
- 2050 年の NoCC の収穫面積：灌漑 83,879、天水 96,368（1000 ha。CRP）。RIC は灌漑 23,924、天水 14,107
- 2050 年の差：CRP は灌漑 −2,883、天水 −7。RIC は灌漑 −167、天水 −112

## 13 地域の版（`output/area_region/fig_area_region_<地域>.png`。2026-11-27）
- `fig_area_IND_total.png` と同じ描き方で 13 地域（灌漑 + 天水）。縦軸の範囲は地域ごと
- 計算：`prog/fig_area_region_calc.py` → `data/fig_area_region.csv`（Region, Scenario, Water, Crop, Year, area [1000 ha]）。IND の値は `fig_area_IND.csv` と同じ
- 2050 年の収穫面積の合計の差は、OAS（+1,242）以外の 12 地域で負（地域全体では土地が余る方向）

## 耕地の上限の制約が効いている流域（`output/fig_area_capbind.png`。2026-11-27）
- 制約：AIM-ALPHA_equations の CroCapEq（qlCroCap ≥ QLCro ⊥ MuCroCap ≥ 0）。MuCroCap（gdx の muCroCap_load）> 0 = 耕地が上限に達している
- 2050 年に MuCroCap > 0 の (国, 流域) は 7 つ：EGY・NILE、PAK・SABA、PAK・ASAC、NER・NIGE、NER・LCHA、JOR・SIPE、KWT・ARPA（NoCC と RCP7.0 の両方）。MuCroCap > 0 の国は 2020 年 NER、2030 年 KWT・NER、2040 年 EGY・KWT・NER・PAK、2050 年 EGY・JOR・KWT・NER・PAK
- 図は差の大きい EGY・NILE と PAK・SABA の 2 つ。棒 = 作物区分の収穫面積の差、黒 = 収穫面積の合計の差、赤の破線 = 耕地（qlCro_load）の差
  - EGY・NILE：耕地の差 0、収穫面積の合計の差 −2（2050 年）。CGR +119（mze の生産者価格 +11.2%）が、WHT −64、VFN −37、RIC −25 などを置き換える
  - PAK・SABA：耕地の差は 2035 年まで正、2040 年から 0（制約が効き始める）。収穫面積は休耕地を減らして +207（休耕地 −190）。WHT +160（価格 +11.5%）、SGC +52 が増え、RIC −47（価格 −0.5%）が減る
- 計算：`prog/fig_area_capbind_calc.py` → `data/fig_area_capbind.csv`（Country, Basin, Scenario, Variable = AREA / CRO / CROCUL / CROFAL / MU, Crop, Year, value）

## 経済応答の型の表（`output/tab_response_type.png`。2026-11-27）
- 地域（列）× 作物区分（行）の 2050 年の応答を 4 つの型に分けた（AIM-ALPHA、RCP7.0 − NoCC、オゾンなし）
- 値：OneTime/20261126 の `fig_ts_region.csv`（YEXO, AREA, PRICE, PROD, TRSH, CONS [%]）
- 判定の規則（2026-11-27 改定 2。生産量・消費量の条件としきい値 S を外し、しきい値は T だけにした）
  - T = 1 %ポイント：純輸入（TRSH）。TRSH ≥ T = 増、TRSH ≤ −T = 減、|TRSH| < T = ほぼ変わらない。収量・面積・価格は符号だけで判定する
  - 収量↑（YEXO ≥ 0）：TRSH ≤ −T → A 増狭出、TRSH ≥ T → B 増狭入、|TRSH| < T かつ 面積↓・価格↓ → 1 増狭-
  - 収量↓（YEXO < 0）：TRSH ≥ T かつ 面積↑ → M 減広入、TRSH ≥ T かつ 面積↓（≤ 0）→ 3 減狭入、|TRSH| < T かつ 面積↑・価格↑ → 2 減広-
  - それ以外 = 4 その他（FSU・CGR、MEN・SGC の 2 マス。どちらも「減狭-」）、生産なし = F
  - 改定前（S = max(1, 0.5 × |YEXO|) で |PROD|・|CONS| を判定）と比べて、型 1〜3・A・B・M に入っていたマスは変わらない。手で寄せていた境目（BRA・OSD → 3、CHN・SGC → 1、SSA・CGR → 2）は規則だけでその型に入り、SEA・SGC はその他から 2 に移った。手で寄せる E は使わなくなった
  - 件数：A 21、1 22、B 19、2 9、M 6、3 10、4 2、F 2。同じ色のマスには必ず同じ 3 文字が入る
  - 経緯：最初は TRSH も S で判定していたが、収量が大きく増えた地域の輸出の増加（例：EUR の WHT、TRSH −4.7%、約 −1,000 万 t）が「ほぼ変わらない」に入ったため、TRSH を T で判定するようにした
- 型 3 の根拠（回帰）：その地域・作物区分の点（OneTime/20261125 の `fig3_alpha_region.csv`。AREA は国 × 流域、PRICE・TRSH は国）で、指標 = a + b × YEXO。AREA と PRICE の切片 a < 0、TRSH の切片 a > 0、いずれも p < 0.05 なら「3」、そうでなければ「3*」。点が 3 未満なら回帰しない
- 型 3 で根拠を示せないマスは「3*」（列 Ok3）
- 色（2026-11-27 に変更）：収量の増減（青系 = YEXO ≥ 0、橙系 = YEXO < 0）× 純輸入の変化（薄い = 減、中間 = ほぼ変わらない、濃い = 増）。文字 = 型
  - 純輸入の変化は型から決める：1・2 = ほぼ変わらない、3・B = 増、A = 減、E は Near の型と同じ。4 は TRSH としきい値 S で決める
  - CHN・WHT は YEXO = 0.0000003% なので収量↑の側に入る
  - 型 4（その他）は両方の版で白（2026-11-27）
  - 残った「その他」は SEA・SGC と MEN・SGC の 2 つ（2026-11-27）。サトウキビは原料のまま貿易されず（TRSH = 0）、消費の 8〜9 割が砂糖（swt）への加工用。生産の減少は砂糖の輸出減・輸入増で調整されている（SEA：砂糖の輸出 −7.9%、輸入 +2.2%）。人口・1 人あたり GDP は両シナリオで同じなので、差は人口では説明できない
- 混色の版（`output/tab_response_type_mix.png`。2026-11-27）：収量 = 緑（↓ = 赤み #F4A582、↑ = #9BD17C）、純輸入 = 青（減 = 黄 #FFE680、ほぼ変わらない = #A9CBE8、増 = #3B7DC4）を乗算で混ぜた色。型 4（その他）は白。文字・判定は同じ。同じ `prog/tab_response_type.R` で描く
- 計算：`prog/tab_response_type_calc.py` → `data/tab_response_type.csv`（各指標、S、Type、回帰の n・切片・傾き・p 値）。図：`prog/tab_response_type.R`（日本語の表示に UTF-8 のロケールと Noto Sans CJK JP が必要）

## 型の名前をマスに書いた版（`output/tab_response_type_label.png`。2026-11-27）
- マスの文字 = 列 Label の 3 文字、色 = 型（人が決めた）
  - 赤 → 青のグラデーション（2026-11-27 に変更）：A 濃い赤 #B2182B、1 薄い赤 #F4A582、B 薄い青 #D1E5F0、2 やや薄い青 #92C5DE、M 中間の青 #4393C3、3 濃い青 #2166AC、4 白、生産なし「なし」灰色
- 3 で根拠を示せないマスは文字の後ろに「*」。E（しきい値の境目）は似ている型の色で塗り、「(増-)」のように括弧を付ける

## 型ごとの Fig. 3 型の散布図と回帰（`output/fig3_type.png`。2026-11-27）
- 行 = 型（A 増狭出、1 増狭-、B 増狭入、2 減広-、M 減広入、3 減狭入。色は `tab_response_type_label.png` と同じ）、列 = 指標（YTOT, AREA, PROD, TRSH, CONS, PRICE）、横軸 = YEXO
- 点 = 地域 × 作物区分（2050 年）。4（その他）、生産なしは使わない。改定 2 の型で計算し直した（2026-11-27）
- 回帰 = 型 × 指標ごとの最小二乗（指標 = a + b × YEXO）。パネルに b、a、R²（* = p < 0.05）
- 各パネルは正方形で原点が中心（2026-11-27 に変更）。縦軸 ±Ly（列ごと。列の全ての点の 2〜98% 点の絶対値の最大 × 1.1）、横軸 ±Lx（行ごと。YEXO の絶対値の最大 × 1.1）。範囲の外は縁に三角
- 回帰直線は、三角（範囲の外）を除いた点の YEXO の最小〜最大の線分で描く。傾き・切片の計算には三角の点も含む
- 点が最も多い象限を型の色で薄く塗る（値がちょうど 0 の点は数えない。同数ならすべて塗る）。回帰の数字は点が最も少ない象限の角に書く
- 注意：B の TRSH は ANZ・OCR（TRSH +304%。生産量が 2 千 t と小さい）に引っ張られ、傾き 5.57 になっている。回帰からは除かず、図のパネルに注釈を付けた（2026-11-27）
- 計算：`prog/fig3_type_calc.py` → `data/fig3_type.csv`、`data/fig3_type_regression.csv`。図：`prog/fig3_type.R`

## 分類のフローチャート（`output/flow_response_type.drawio`、`.png`。2026-11-27）
- `prog/flow_response_type.py` が draw.io のファイル（編集用）と、同じ座標で描いた確認用の PNG を作る
- 型の箱に該当件数を書く（地域 × 作物 91 マス、国 × 流域 × 作物 2,062 点。2026-11-27）。その他は、どの判定で外れたかで 3 つの箱に分けて数える
- 背反の確認（2026-11-27）：6 つの型の条件は、収量の符号 → TRSH の 3 区分 → 面積（・価格）の符号で分かれるので、2 つ以上を満たすマスは無い（改定 2 の規則でも同じ）。どれも満たさないマスが「その他」になる
  - 理由：収量で 2 つに分かれる（1・A・B は YEXO ≥ 0、2・3・M は YEXO < 0）。収量↑側は TRSH で 3 つに分かれる。収量↓側は TRSH ≥ T のとき面積の符号で M（> 0）と 3（≤ 0）に分かれ、|TRSH| < T は 2 だけ
  - 収量↓・TRSH ≤ −T（減出）のマスは無い（フローチャートでは「その他（該当なし）」）

## 国 × 流域の単位で分類し直した型と回帰（`output/fig3_basin.png`。2026-11-27）
- 単位：国 × 流域 × 作物区分（2062 点）。収量（YEXO）・面積は流域の値、純輸入（TRSH）・価格・消費は国の値（価格・貿易・消費は国の値しか無いので、同じ国の流域には同じ値を付ける）
- 分類の規則は地域 × 作物の表（改定 2）と同じ。件数：A 501、1 421、B 474、2 168、M 192、3 239、4（その他）67
- 地域 × 作物の型と、その地域・作物に属する流域の型が一致する点は 50.5%（地域の集計で型が変わる点が多い）
- その他 67 点：42 点は |YEXO| < 1%（気候変動の直接の影響がほぼ無い流域）。3 文字は 増広- 26、減狭- 20、減広出 9、減広- 6、増狭- 5、減狭出 1
- 回帰は、型 × 指標ごとに YEXO と指標のどちらかが 5% 点未満・95% 点より大きい点を除いて行う（2026-11-27。列 Trim、回帰の表に n_all と n）。除いた点は図に灰色の白抜きの丸で描き、線分は残った点の範囲で描く
  - 地域 × 作物の版（fig3_type）は型ごとの点が 6〜22 個と少なく、除くと回帰が成り立たない型（減広入など）が出るので除いていない
- 回帰の図は `fig3_type.png` と同じ作り方（点を小さく半透明にした）。TRSH・CONS・PRICE は国の値なので、同じ国の流域が同じ値で並ぶ（点が独立でない）ことに注意
- 計算：`prog/fig3_basin_calc.py` → `data/tab_response_type_basin.csv`、`data/fig3_basin.csv`、`data/fig3_basin_regression.csv`。図：`prog/fig3_basin.R`

## 国 × 流域の型の世界地図（`output/map_response_type_basin.png`。2026-11-27）
- `data/tab_response_type_basin.csv` の型を、作物区分ごとに国 × 流域のポリゴンに塗った（7 枚を 1 枚に。色は表と同じ）
- ポリゴン：`data/Basin_Boundary/Basin_Boundary/Basin_Boundary.shp`（ユーザーが用意。AIM-ALPHA の 400 の生産単位。属性 ISO_A3、MAJ_BAS、Basin。WGS84）
  - データの 382 単位はすべてポリゴンと一致（国コード ISO_A3 と流域コード Basin で結合）。ポリゴンのうち 18 単位はデータが無い
- 灰色 = その作物の生産が無い、または純輸入・価格の値が無い単位。純輸入・価格は国の値なので、同じ国の中で色が違うのは収量と面積の違いによる
- 図：`prog/map_response_type_basin.R`（R の sf パッケージを使う）

## 作物別・指標別の国 × 流域の世界地図（`output/map_basin/map_basin_<作物区分>.png`。2026-11-27）
- 作物区分ごとに 1 枚（7 枚）。1 枚に YEXO, YTOT, AREA, PROD, TRSH, CONS, PRICE の 7 指標の地図と凡例
- 値：`data/tab_response_type_basin.csv`（2050 年、RCP7.0 − NoCC、オゾンなし）。YEXO・YTOT・AREA・PROD は流域、TRSH・CONS・PRICE は国の値
- 色：青 = 減少、赤 = 増加（2026-11-27 に反転）。区切りは全ての作物・指標で共通（±1, ±2, ±5, ±10, ±20 %。TRSH は %ポイント）。±20 の外は端の色。灰色 = 生産なし・データなし
- 図：`prog/map_basin_indicator.R`（ポリゴンは `data/Basin_Boundary`）

## 「資料に使用」フォルダ（12/2 の全体ゼミで使う図。2026-11-27）
- データ：`prog/nelson_item_basin_calc.py` → `data/nelson_item_basin.csv`。国 × 流域 × 品目（13 品目。最も細かい作物の単位）の Nelson の 7 指標（2050 年、RCP7.0 − NoCC、オゾンなし）。YEXO・YTOT・AREA・PROD は流域の値、TRSH・CONS・PRICE は国の値。3,771 点
  - 定義は OneTime/20261125 の fig3_alpha_region_calc.py と同じ。wht の値（流域 253 点、国の値）が fig3_alpha_region.csv の WHT と一致することを確認（差 2.5e−14 以下）
- `01_box_nelson_item_basin.png`：7 指標の箱ひげ図（Nelson Fig. 2 と同じ順番・作り方。箱 25〜75%、ひげ 5〜95%、中央値、平均）。`prog/box_nelson_item_basin.R`
- `02_scatter_yexo_item_basin.png`：YEXO に対する 6 指標の散布図と回帰（YEXO・指標の上下 5% を除いて回帰。原点中心の正方形）。係数は `data/scatter_yexo_item_basin_regression.csv`。`prog/scatter_yexo_item_basin.R`
- `03_map_basin_WHT.png`：小麦の指標別の世界地図（`output/map_basin/map_basin_WHT.png` のコピー）
- 注意：重みは付けていない。YTOT と YEXO はほぼ同じ（中央値の差 2e−14、最大 16 ポイント）。Leontief 型の生産関数で、収量は灌漑・天水の配分と流域内の配分でしか変わらないため

## 全体ゼミ資料（表紙〜既往研究）（`20261202_和崎敦貴_全体ゼミ.pptx`。2026-11-28）
- 7 枚：表紙、目次、背景 2 枚、既往研究 2 枚（Nelson, Valin, et al. 2014）、参考文献。全体ゼミ用フォーマット（4:3、白背景、Calibri、本文 18pt 以上、青系の配色、ページ番号は右下）
- `prog/build_slides_20261202.js`（pptxgenjs）で作成。`prog` で `node build_slides_20261202.js`
- 引用図は `資料に使用/引用図/`：`jag_fig3cd.png`（Jägermeyr et al. 2021 Fig. 3c,d）、`nelson_fig1.png`・`nelson_fig2.png`（Nelson, Valin, et al. 2014 Fig. 1・2）。論文の PDF から 300 dpi で切り出した
- AREA の定義（収穫面積）は OneTime/20261125/prog/fig3_alpha_region_calc.py（qlHarvWat）で確認した
- ページ番号の総数は 7 で固定。スライドを追加したら更新する
- 2026-11-28 追記：③〜⑤（中間報告時点の方針、分析の条件、指標の分布、外生収量との関係、小麦の地図、今後の方針）を `prog/add_slides_20261202.py`（python-pptx）で、手作業の修正を残したまま現在のファイルに追加した。参考文献に Totake et al. (2026)、Xia et al. (2026) を追加。全13枚。ページ番号は自動で振り直す
- 2026-11-29 修正：`prog/edit_slides_20261129.py` で現在のファイルを直接編集。指標名を日本語にした（外生収量・最終収量・収穫面積・生産量・純輸入量・消費量・生産者価格）。方針と分析条件のスライドを1枚に統合（シナリオは Baseline と RCP7.0 のみ）。回帰の数学的補足を非表示スライド2枚（補足1・2）で追加。作物別の地図を補足3〜8に追加。本編12枚＋補足8枚
  - 図の再作成：`box_nelson_item_basin.R`、`scatter_yexo_item_basin.R`（ラベルを日本語に）、`map_basin_indicator.R`（赤＝減少・青＝増加に変更、出力先を `資料に使用/作物別地図/` に変更）
  - Nelson Fig. 2 の軸ラベルを日本語に置き換えた版：`資料に使用/引用図/nelson_fig2_ja.png`
- 2026-11-29 修正その2：`prog/fix_slides_20261129b.py`。スライド4の文言、スライド5の図（供給側と需要・貿易側を分けた）、参考文献の書式（中間報告にそろえ巻号・ページを追加）、小麦の4指標の地図（`prog/map_wheat_main.R` → `資料に使用/作物別地図/map_wheat_main.png`）、回帰の感度確認（非表示の補足3）、補足4に小麦の7指標の地図を追加。R の図から図内タイトル・注記を削除。本編12枚＋補足10枚
- 2026-11-29 修正その3：`prog/fix_slides_20261129c.py`。散布図の回帰を全ての点で行う版に切り替えた（`scatter_yexo_item_basin.R`。点を除く根拠を用意できないため。Nelson et al. 2014 と同じ）。上下5%除外は補足3で比較。ノートに確認結果を追記：中国の小麦 0.00% は入力 ClimateShifters2 で中国本土（CHM）の小麦・大麦・その他の穀物の気候影響がほぼ0（年率 2e-10）、オゾン影響（OZCEXO）に CHM の値がないため。CO2 施肥は ClimateShifters2 に項目・説明がなく判断できない

## ファイル
| 種類 | ファイル | 内容 |
|---|---|---|
| prog | `fig_area_IND_calc.py` | 計算（Python。gamsapi[transfer] と gamspy-base が必要） |
| data | `fig_area_IND.csv` | Scenario（NoCC, RCP70, diff）, Water（Irrigation, Rainfed, Total）, Crop, Year, area [1000 ha] |
| define | `cty_reg_map_AgMIP17.csv` | 国 → 地域（OneTime/20261126 からコピー） |
| prog | `fig_area_IND.R` | 図（R） |
| output | `fig_area_IND.png` | 図（3 パネル） |
| prog | `fig_area_IND_total.R` | 発表用の図（R） |
| output | `fig_area_IND_total.png` | 発表用の図（灌漑 + 天水だけ） |
| prog | `fig_area_region_calc.py`、`fig_area_region.R` | 13 地域の計算と図 |
| data | `fig_area_region.csv` | 13 地域の収穫面積 |
| output | `area_region/fig_area_region_<地域>.png` | 13 地域の図 |
| prog | `fig_area_capbind_calc.py`、`fig_area_capbind.R` | 耕地の制約が効いている流域の計算と図 |
| data | `fig_area_capbind.csv` | その数値 |
| output | `fig_area_capbind.png` | その図 |
| prog | `tab_response_type_calc.py`、`tab_response_type.R` | 応答の型の計算と表の図 |
| data | `tab_response_type.csv` | その数値 |
| output | `tab_response_type.png` | 応答の型の表（青系・橙系の版） |
| output | `tab_response_type_mix.png` | 応答の型の表（緑と青を混ぜた版） |
| prog | `tab_response_type_label.R` | 型の名前をマスに書いた版の図（R） |
| output | `tab_response_type_label.png` | 応答の型の表（型の名前をマスに書いた版。発表用の候補） |

## 実行方法
1. `prog` で `python fig_area_IND_calc.py`
2. `prog` で `Rscript fig_area_IND.R`、`Rscript fig_area_IND_total.R`
3. `prog` で `python fig_area_region_calc.py`、`python fig_area_capbind_calc.py` → `Rscript fig_area_region.R`、`Rscript fig_area_capbind.R`

| prog | `flow_response_type.py` | 分類のフローチャート（draw.io と PNG）を作る |
| output | `flow_response_type.drawio`、`flow_response_type.png` | 分類のフローチャート |

## 修正その4（2026-11-29）

- 散布図（`prog/scatter_yexo_item_basin.R` → `資料に使用/02_scatter_yexo_item_basin.png`）：縦軸の範囲を横軸と同じ ±Lx にし、全てのパネルで縦横の目盛りの比を 1:1 にした。回帰の値は変更なし。スライド9の図を差し替え。
- スライド12（小麦）：説明を 外生収量 → 生産者価格 → 収穫面積 → 生産量・消費量・純輸入量 の順に書き直した。地図を幅 7.4in にし、リード文を3行に広げた。ノートに生産量・消費量の地域の中央値と、サウジアラビアの生産者価格（+0.7%、凡例の0〜1%の区分でほぼ白）の説明を追加。
- 補足3（感度分析）の削除に合わせ、スライド9のノートの補足3への参照を削除し、地図の補足番号を 補足4〜10 → 補足3〜9 に詰めた。

## 修正その5（2026-11-30）：ゼミ資料へのコメント（戸竹さん・大杉さん）への対応

- 資料の置き場所を OneDrive（`藤森研\全体ゼミ資料\20261202_和崎敦貴_全体ゼミ.pptx`）に移した（本人が移動）。以後はこちらを直接編集する。
- 図の文字を大きくし、図の上の説明文を消した
  - `prog/box_nelson_item_basin.R`：res 300 → 400、指標名を mtext で描く（重なり防止）
  - `prog/scatter_yexo_item_basin.R`：res 300 → 420、パネル上の指標名を削除（縦軸にあるため）
  - `prog/map_basin_indicator.R`：パネル名・凡例の文字を大きくした
- `prog/map_crop_main.R`（新規。`map_wheat_main.R` の後継）：小麦・粗粒穀物の 4 枚の地図（外生収量・生産者価格・収穫面積・カロリー摂取量）→ `資料に使用/作物別地図/map_main_<WHT|CGR>.png`
  - 純輸入量の地図をカロリー摂取量（1 人 1 日あたり、全品目の合計、国の値）に替えた。区切りは ±0.1, 0.25, 0.5, 1, 2 [%]
  - 入力 `data/foodcal_cty.csv`：all_scenario_World.gdx の foodCal_load、2050 年、SSP2_BaU_CS_RCP70_woO3 / SSP2_BaU_CS_NoCC_woO3 − 1（158 か国）
- スライド
  - 4：流れ図のラベルを「経済モデルの内部（Nelson, Valin, et al. (2014) の整理）」に変更
  - 5：Nelson Fig. 2 を原図（PDF から切り出し）に差し替え、キャプションに YEXO などの対応を追記
  - 7・8・9：タイトルを「結果」に。7 は「気候変動による各指標の変化（2050年）」
  - 10（新規）：粗粒穀物。11（新規）：考察（作成中の枠のみ）。13（新規）：AI 利用申告（内容は要確認）
  - ページ番号を振り直した（本文 14 枚）。補足の地図を文字を大きくした図に差し替え
- 未対応：スライド 8 のリード文（保留）、モデルの説明の追加

## 修正その6（2026-11-30）

- スライド 6：「今回の対象は162か国・382生産ユニット」を削除（13 品目の収穫面積がある全ての単位で、絞り込みではないため）
- AI 利用申告：研究室の様式（使用ツール・使用目的・採用・修正した内容・本人による確認状況・記録と保存先）に合わせた。「本人による確認状況」は本人が記入
- 差し替えた古い画像がファイルに残り 27MB になっていたので、使っていない画像を削除

## 修正その7（2026-11-30）

- 小麦・粗粒穀物のスライドのカロリー摂取量を、その作物由来の分に変更（`prog/map_crop_main.R`）
  - 入力 `data/calpc_crop_cty.csv`：all_scenario_World.gdx の calPc_load、2050 年、RCP7.0 / NoCC − 1。group：WHT = wht、CGR = mze + crl、CRP = 一次作物 13 品目の合計
  - 区切りは ±0.25, 0.5, 1, 2, 5 [%]
- 補足 10（新規）：カロリー摂取量の変化（作物全体 = 一次作物 13 品目の合計、全品目の合計）（`prog/map_kcal_total.R` → `資料に使用/作物別地図/map_kcal_total.png`）
- 対応したコメント 14 件を「解決済み」にした。未解決のまま：モデルの説明（スライド6）、地域別・財別（スライド7）、スライド8 のリード文、考察（2 件）
