# Final（最終報告 第4章の図）2026-12-08

## 実行の順番
1. `prog/00_calc_all.py`（Python、gams.transfer）: `OneTime/20261126/data/all_scenario_World.gdx` から `data/*.csv` を作る
2. `prog/fig4-*.R`（R、作業ディレクトリは `prog/`）: `data/*.csv` から `output/*.png` を作る。共通設定は `prog/00_common.R`

## シナリオ（第3章 表3.1）
| 名前 | GDX のシナリオ名 |
|---|---|
| Baseline | SSP2_BaU_CS_NoCC_woO3 |
| RCP7.0 | SSP2_BaU_CS_RCP70_woO3 |
| Baseline_ozone | SSP2_BaU_CS_NoCC_wO3 |
| RCP7.0_ozone | SSP2_BaU_CS_RCP70_wO3 |

## 図と prog・data・output の対応（2026-12-08 更新：4.1.3 と 4.1.4 を入れ替え（図4.11 = 要因分解、図4.12 = 散布図）。4.1.1 に図4.2・図4.3 を加え、以降の図番号を 2 つ繰り下げた。ファイル名は旧番号のまま）
| 図番号 | 内容 | prog | data | output |
|---|---|---|---|---|
| 図4.1 | 世界の 5 指標の推移（2015〜2050 年、5 年ごと） | fig4-1_ts_world.R | fig1_ts_world.csv | fig4-1_ts_world.png |
| 図4.2 | 世界と AgMIP 13 地域別の生産者価格・収穫面積の推移 | fig4-2_ts_region_crop.R | fig1b_ts_region.csv（03_calc_ts_region_crop.py） | fig4-2_ts_region.png |
| 図4.3 | 全作物と作物区分別の生産者価格・収穫面積の推移 | fig4-2_ts_region_crop.R | fig1c_ts_crop.csv（03_calc_ts_region_crop.py） | fig4-3_ts_crop.png |
| 図4.4〜4.10 | 作物 7 区分ごとの外生収量の地図と箱ひげ図（2050 年） | fig4-2_crop_map_box.R | fig2_crop_basin_country.csv | fig4-2_crop_{WHT,RIC,CGR,OSD,SGC,VFN,OCR}.png |
| 図4.12・表4.1 | 外生収量に対する 6 指標の散布図と回帰 | fig4-9_scatter_yexo.R | fig5_item_basin.csv | fig4-9_scatter_yexo.png（増減で分けた版：fig4-9_scatter_yexo_split.png） |
| 図4.11 | 生産量変化の要因分解（AgMIP 13 地域） | fig4-10_decomp_reg13.R | fig6_decomp_reg13.csv | fig4-10_decomp_reg13.png |
| 図4.13 | 世界の作物由来カロリー摂取量の推移 | fig4-11_kcal_world.R | fig3_kcal_world.csv | fig4-11_kcal_world.png |
| 図4.14 | 国別の一人当たりカロリー摂取量の変化率 | fig4-12_kcal_cty_map.R | fig4_kcal_cty.csv | fig4-12_kcal_cty_map.png |
| 図4.15 | オゾン考慮による外生収量の変化率の差 | fig4-13_ozone_yexo_map.R | figO1_yexo_basin.csv | fig4-13_ozone_yexo_map.png |
| 図4.16 | オゾン考慮による生産者価格の変化率の差 | fig4-14_ozone_price_reg13.R | figO2_price_reg13.csv | fig4-14_ozone_price_reg13.png |
| 図4.17 | オゾン考慮による一人当たりカロリー摂取量の変化量の差 D（kcal/人/日、式(4.9)、2026-12-08 変更） | fig4-15_ozone_kcal_reg13.R | figO3_kcal_reg13.csv | fig4-15_ozone_kcal_reg13.png |

数値の確認用 Excel：output/最終報告_第4章_図表数値.xlsx（02_make_excel.py）

## 変数の定義（00_calc_all.py の冒頭にも記載）
- 外生収量：yldWat を 2015 年・Baseline の収穫面積で重み付けた平均
- 生産者価格：pp をそのシナリオ・その年の生産量で重み付けた平均（国の値）
- 純輸入量：(純輸入_比較 − 純輸入_基準) / 生産量_基準 × 100 [%ポイント]（12/2 と同じ）
- 作物合計：一次作物 13 品目（= 作物 7 区分の和、エネルギー作物を除く）

## others
- `others/最終報告_和﨑敦貴_図挿入前.docx`：Word を編集する前の原本の控え

## 4.2 考察用の追加計算（2026-12-09）
- `prog/06_calc_trade_dependency.py`（Python、gams.transfer）: GDX から国別のカロリー摂取量・生産量・消費量・純輸入量（13 品目）と、小麦の 13 地域の値を作る
  - 出力 : `data/disc_trade_cty.csv`、`data/disc_wheat_reg13.csv`
  - Excel : 引数のファイルに 3 シート（考察_カロリーと純輸入_国／考察_カロリーと純輸入_集計／考察_小麦_地域）を追加（同名シートは置き換え）。今回は `OneDrive\藤森研\卒論\最終報告\最終報告_第4章_図表数値.xlsx` に追加した
  - 自給率 = 生産量 / 消費量 × 100、純輸入量の変化は Baseline の消費量に対する %ポイント（図4.4〜4.10 の純輸入量とは分母が異なる）
  - 注意 : `02_make_excel.py` で Excel を作り直すと 3 シートは消えるので、その後にこのスクリプトを再度実行する

## 図4.18・図4.19（2026-12-09 追加、Word 4.1.7 節）
- `prog/07_calc_selfsuff_consprice.py`（Python）: GDX から `data/fig18_selfsuff_cty.csv`、`data/fig19_consprice_cty.csv`、`data/fig19_consprice_reg13.csv` を作る
  - カロリー自給率 = Σ(生産量 qs × k) / Σ(国内需要 qd × k) × 100、k = cal_load / qdFood_load（品目・国ごと、ない場合は品目の中央値）。甘味資源作物は除く
  - 比 = 消費量 qd の変化率 / 生産者価格（生産量で重み付け）の変化率。生産者価格の変化率の絶対値 0.5% 未満は求めない
- `prog/fig4-18_selfsuff_map.R` → `output/fig4-18_selfsuff_map.png`（16 × 18.5 cm）
- `prog/fig4-19_consprice_map.R` → `output/fig4-19_consprice_map.png`（16 × 18.5 cm）
- 数値は `最終報告\最終報告_第4章_図表数値.xlsx` のシート「図4.18」「図4.19_国」「図4.19_地域」に追加した（02_make_excel.py で作り直すと消えるので注意）

## 図番号の変更（2026-12-09）
- 旧図4.16（オゾン考慮の有無による生産者価格の変化率の差、fig4-14_ozone_price_reg13.png）を Word から削除した
- それに伴い、Word の図番号を 旧4.17→4.16、旧4.18→4.17、旧4.19→4.18 に繰り上げた（ファイル名は旧番号のまま）
  - 図4.16 = fig4-15_ozone_kcal_reg13.png、図4.17 = fig4-18_selfsuff_map.png、図4.18 = fig4-19_consprice_map.png
- 図表数値の Excel のシート名（図4.16〜図4.19_地域）は旧番号のまま
