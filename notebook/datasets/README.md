# 月平均気温（2025年）

`monthly_mean_temperature_2025.csv` は、広島・津山・金沢の2025年1〜12月の月平均気温をまとめたlesson02用の教材データです。

- 列: `月`（1〜12）、`広島`、`津山`、`金沢`
- 気温の単位: ℃。気象庁の「月ごとの値」の「気温 → 日平均 → 平均」を転記しています。最高気温と最低気温の平均ではありません。
- 各地点の観測値であり、市全域の平均や複数年の平年値ではありません。
- 全36値に欠測や品質に関する付記記号はありません。
- 文字コード: UTF-8（BOM付き）。pandasの `pd.read_csv('datasets/monthly_mean_temperature_2025.csv')` で読み込めます（notebookディレクトリから実行）。
- 確認日: 2026年10月9日。気象庁のデータは後日修正される場合があります。

出典: 気象庁「過去の気象データ検索」、2025年、月ごとの値、詳細（気温・蒸気圧・湿度）。

- [広島（地点番号47765）](https://www.data.jma.go.jp/stats/etrn/view/monthly_s1.php?prec_no=67&block_no=47765&year=2025&month=&day=&view=a2)
- [津山（地点番号47756）](https://www.data.jma.go.jp/stats/etrn/view/monthly_s1.php?prec_no=66&block_no=47756&year=2025&month=&day=&view=a2)
- [金沢（地点番号47605）](https://www.data.jma.go.jp/stats/etrn/view/monthly_s1.php?prec_no=56&block_no=47605&year=2025&month=&day=&view=a2)


# アイスクリームの平均購入額と気象データ

`ice.csv` は、既存教材 `regression/ice.csv` を内容を変更せずコピーしたlesson02の散布図課題とlesson03で使うデータです。`regression/ice.ipynb` の散布図・相関・単回帰の題材を引き継いでいます。

- 期間・件数: 2003年1月〜2012年12月、1行が1か月、計120行。
- 列: `年`、`月`、`アイスクリームの平均購入額`、`日最高気温の平均(℃)`、`降水量の合計(mm)`、`平均湿度(％)`、`日最高気温25℃以上日数(日)`。
- 購入額の単位は元Notebookの表記に従い円としています。気温は日最高気温の月平均です。
- 元教材には地域、購入額の集計対象、一次出典の記載がありません。店舗の売上や個人の購入額と断定せず、既存教材の分析用データとして扱ってください。
- 文字コード: UTF-8。`notebook` ディレクトリから `pd.read_csv('datasets/ice.csv')` で読み込めます。
- lesson03では2003〜2010年を学習期間、2011〜2012年をテスト期間に使います。


# ペンギンの翼の長さと体重

`penguins.csv` はPalmer Penguinsの簡略版データを配布元のCSVから変更せず保存した、lesson02の度数分布表・ヒストグラム課題とlesson03の単回帰導入に使うデータです。

- 全344行・8列。1行が1羽のペンギンで、Adelie・Chinstrap・Gentooの3種を含みます。
- lesson02では体重（`body_mass_g`）の欠損行を除き、Adelie（151羽）と、学生が選んだGentooまたはChinstrapの体重分布を同じ階級・同じ軸で比較します。選んだ種類の度数分布表も表示します。
- lesson04のレポートではAdelieのくちばしの長さ・厚さから雌雄を分類します。使用する2特徴量と`sex`の欠損を除いた146羽（雌雄各73羽）を、学習102羽・テスト44羽に層化分割します（テスト30%、`random_state=42`）。標準化は学習用だけで適合します。提示コードを実行し、決定境界・正解率・混同行列・予測確率を考察します。
- lesson03ではAdelieを選び、`flipper_length_mm`（翼の長さ、mm）と`body_mass_g`（体重、g）の欠損行を除いた151羽を使用します。CSV自体は種の抽出・欠損行の削除をしていません。
- 観測: Kristen Gorman氏、Palmer Station Antarctica LTER。観測年は2007〜2009年。
- ライセンス: CC0。文字コード: UTF-8。取得日: 2026年10月17日。
- [公式ページ・データの説明](https://allisonhorst.github.io/palmerpenguins/)
- [取得したCSV](https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv)
- 元論文: Gorman KB, Williams TD, Fraser WR (2014). Ecological sexual dimorphism and environmental variability within a community of Antarctic penguins (genus Pygoscelis). [PLOS ONE, 9(3), e90081](https://doi.org/10.1371/journal.pone.0090081).


# 日別のレンタサイクルと気象（保存済み参考データ）

`bike_sharing_daily.csv` は、UCI Machine Learning Repositoryの「Bike Sharing」に含まれる `day.csv` を、ファイル名以外は変更せず保存したデータです。Capital Bikeshare（米国ワシントンD.C.地域）の貸出件数と気象を記録しています。ソウルの `seoul_bike.csv` とは別のデータセットです。現在のlesson03のレポート課題では電力需要を使い、このCSVは参考用に保存しています。

- 期間・件数: 2011年1月1日〜2012年12月31日、1行が1日、731行・16列。日付の重複・欠落・空欄はありません。
- 目的変数: `cnt`（1日の合計貸出件数）。`cnt = casual + registered` です。内訳の `casual`・`registered` は説明変数に使いません。
- 演習の説明変数: `temp`（気温）、`hum`（湿度）、`windspeed`（風速）。配布元で正規化された数値をそのまま使い、教材では℃・%・m/sへの変換は行いません。
- その他の列: `instant`（行ID）、`dteday`（日付）、`season`、`yr`、`mnth`、`holiday`、`weekday`、`workingday`、`weathersit`、`atemp`。季節・天気などのコードは量的な大小を表すとは限りません。
- 旧lesson03の演習Bでは2011年の365日を学習、2012年の366日をテストに使います。単回帰は気温、重回帰は気温・湿度・風速を使い、学習期間の平均・同じ月の平均とRMSE（件）で比較します。
- 旧演習Aは全731日の散布図・相関係数・回帰直線で全体の関係を記述します。旧演習Bでは最初に2年間の時系列を表示し、予測モデルの回帰係数と基準となる平均の計算には2011年だけを使います。2012年の結果に合わせて設定や分割を選び直しません。
- 当日の気象観測値を使う条件での推定です。前日の時点での予測には、気象予報の誤差も関係します。
- `bike_sharing_source.zip` は取得したZIPそのもの（`day.csv`・`hour.csv`・`Readme.txt`を含む）、`bike_sharing_source_readme.txt` は配布元の説明そのものです。
- 配布元Readmeと現行UCIページでは気温等の正規化の説明に差があるため、正規化値のまま使います。元CSV・説明ファイルは改変していません。
- 文字コード: UTF-8（ASCII範囲）。読み込み例: `pd.read_csv('datasets/bike_sharing_daily.csv')`。
- 取得日: 2026年10月30日。ライセンス: CC BY 4.0。

出典: Fanaee-T, H. (2013). Bike Sharing [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894.

- [データの説明](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset)
- [取得したZIP](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip)
- 関連論文: Fanaee-T, H. & Gama, J. (2013). Event labeling combining ensemble detectors and background knowledge. https://doi.org/10.1007/s13748-013-0040-3.


# レンタサイクルと気象（保存済み参考データ）

`seoul_bike.csv` は、UCI Machine Learning Repositoryの「Seoul Bike Sharing Demand」です。現在のlesson03の演習は電力需要へ差し替えており、このCSVは参考データとして保存しています。lesson02の必須課題には使用していません。

- 期間・件数: 2017年12月1日〜2018年11月30日。1行が1時間、8,760行・14列。
- 主な列: `Date`、`Hour`、`Rented Bike Count`（時間ごとの貸出件数）、`Temperature(°C)`（気温）、`Rainfall(mm)`（降水量）、`Seasons`、`Holiday`、`Functioning Day`。
- 日付は日/月/年です。日付に変換する際は `pd.to_datetime(df['Date'], format='%d/%m/%Y')` を使います。
- 運用していない時間が295行含まれます。運用中の利用傾向を調べるときは `df[df['Functioning Day'] == 'Yes']` を使います（8,465行）。
- 文字コード: UTF-8（BOM付き）。元CSVをCP1252として読み、文字コードのみ変更しています。列名・値・行の順序は変更していません。
- `seoul_bike_source.zip` は取得したZIPそのものです。中の `SeoulBikeData.csv` の文字コードはCP1252です。
- 読み込み例: `pd.read_csv('datasets/seoul_bike.csv')`（notebookディレクトリから実行）。
- 旧lesson03の設定では、運用している日の18時だけを抽出し、2017年12月〜2018年8月を学習、2018年9〜11月をテストに使っていました。現在の必須演習では使いません。
- 取得日: 2026年10月20日。ライセンス: CC BY 4.0。

出典: Seoul Bike Sharing Demand [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5F62R.

- [データの説明](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand)
- [取得したZIP](https://archive.ics.uci.edu/static/public/560/seoul%2Bbike%2Bsharing%2Bdemand.zip)


# 東京エリアの電力需要（2025年8月・lesson02の課題）

`tepco_power_usage_202508.csv` は、東京電力パワーグリッド「でんき予報」の2025年8月の公開データから、各日CSVの1時間ごとの表を抜き出して結合したものです。lesson02の折れ線グラフ課題では、8月から1日を選び、0〜23時の電力需要の変化を調べます。

- 期間・件数: 2025年8月1日0時〜8月31日23時。1行が1時間、744行・6列。
- 列: `DATE`、`TIME`、`当日実績(万kW)`、`予測値(万kW)`、`使用率(%)`、`供給力(万kW)`。
- 電力需要の実績は `当日実績(万kW)` を使います。単位は万kWで、1時間平均の電力需要です。家庭1軒の電気使用量や電気料金ではありません。
- 文字コード: UTF-8（BOM付き）。日別CSV（CP932）の `DATE,TIME,当日実績(万kW),...` の表だけを日付順に結合しています。表の列名・値は変更していません。更新時刻やピーク情報、5分間隔の表などは結合CSVに含めていません。
- `tepco_power_usage_202508_source.zip` は取得したZIPそのものです。31日分の元CSVを含みます。
- 結合CSVは全31日×24時間が連続し、日時の重複と空欄がないことを確認しています。
- 読み込み例: `pd.read_csv('datasets/tepco_power_usage_202508.csv')`（notebookディレクトリから実行）。日時は `pd.to_datetime(df['DATE'] + ' ' + df['TIME'], format='%Y/%m/%d %H:%M')` で変換できます。
- 演習例: ある平日と日曜日の24時間の折れ線グラフを比較する。8月は祝日やお盆も含むため、曜日だけで営業日・休業日を断定しないでください。
- 取得日: 2026年10月20日。公開実績は後日修正される場合があります。

出典: 東京電力パワーグリッド株式会社「でんき予報」。

- [過去の電力使用実績データ](https://www.tepco.co.jp/forecast/html/download_year-j.html)
- [取得した2025年8月のZIP](https://www.tepco.co.jp/forecast/html/images/202508_power_usage.zip)
- [データの説明](https://www.tepco.co.jp/forecast/html/juyo-j.html)


# 東京エリアの電力需要と東京の気象（2024〜2025年・lesson03の課題）

`tepco_power_weather_2024_2025.csv` は、東京電力パワーグリッド「でんき予報」の電力データを2024〜2025年の2年分に拡張し、気象庁の東京観測地点の時別データを結合したものです。既存の `tepco_power_usage_202508.csv` はそのまま保存しています。lesson03の演習A・Bで使用します。気温・相対湿度・日照時間を使い、必要な列に欠測がある1行を除いた17,543時間を対象にします。Aは2年分全体の関係を調べ、Bは2024年の8,783時間で学習し、2025年の8,760時間で評価します。

- 期間・件数: 2024年1月1日0時台〜2025年12月31日23時台。1行が1時間で、17,544行・18列（2024年8,784時間、2025年8,760時間）。2024年はうるう年です。
- 電力需要は東京エリア全体、気象は東京の1観測地点（`s47662`、地点番号47662、都府県番号44）の値です。気象はエリア全体の平均ではありません。
- 電力には日時の重複・欠落・欠損がありません。気象との結合も全行で成功しています。2025年8月の電力の4つの数値列は、既存教材の744行とすべて一致しています。
- 文字コード: UTF-8（BOM付き）。取得日: 2026年10月30日。公開値は後日修正される場合があります。

## 列と単位

| 列 | 内容 |
| --- | --- |
| `日時` | 電力の集計区間の開始日時（日本標準時） |
| `DATE`・`TIME` | 電力の元CSVの日付・時刻 |
| `当日実績(万kW)` | その1時間の平均電力需要。回帰で予測する値として使う |
| `予測値(万kW)` | 東京電力が公表した予測値。学生が作る回帰モデルの予測値とは別のもの |
| `使用率(%)`・`供給力(万kW)` | 電力の元CSVに含まれる使用率・供給力 |
| `気象観測日時` | 電力の区間開始から1時間後の、気象庁の観測日時 |
| `東京_気温(℃)` | 区間終了時の気温。1時間の平均気温ではない |
| `東京_相対湿度(%)` | 区間終了時の相対湿度 |
| `東京_降水量(mm)` | その区間の前1時間降水量（雨・雪などを水量として観測） |
| `東京_風速(m/s)` | 区間終了時刻前10分間の平均風速 |
| `東京_日照時間(h)` | その区間の前1時間の日照時間。0〜1時間 |
| 各気象列の末尾が `_品質情報` の5列 | 気象庁の品質情報。今回のデータでは8が正常値、1が欠測 |

## 時刻の合わせ方

日時はすべて日本標準時です。電力の `TIME = 0:00` は0時〜1時の1時間平均需要です。気象の降水量・日照時間は、観測日時までの前1時間の値なので、同じ区間になるよう **電力の区間開始日時 + 1時間 = 気象観測日時** で結合しています。

例えば、電力の `2025-08-01 00:00:00` には、気象の `2025-08-01 01:00:00` を対応させています。各日の23時台には、翌日0時の気象を対応させます。気温・湿度は区間終了時の観測値、風速は区間終了前10分の平均であり、電力と同じ長さの時間平均値ではありません。

このデータは、気象の観測値が分かった条件で需要との関係を調べるためのものです。1時間前や前日に実際の予測を行う場合は、その時点で利用できる情報だけで入力を作る必要があります。

## 欠測と分析時の扱い

- 気温1件、相対湿度1件、風速4件が欠測で、欠測を含む行は合計5行です。元の欠測を空欄で保存し、補間や削除はしていません。降水量・日照時間には欠測がありません。
- 使う説明変数に欠測がある行だけを除外してください。単回帰と重回帰のRMSEを比較する場合は、同じテスト行にそろえます。
- `予測値(万kW)`・`使用率(%)`・`供給力(万kW)` は、気象から需要を推定する演習の説明変数には使わず、元データの情報として残しています。特に使用率は需要実績と関係する数値で、予測時点で得られる情報とは限りません。
- 時刻・季節・曜日などによっても需要が変わることを、図を見ながら考察できます。曜日だけで祝日やお盆などの営業日・休業日を断定しないでください。
- 年を分けて評価する場合は、2024年を学習、2025年をテストとする構成が可能です。結果に合わせて期間を選び直さず、使った期間を明記してください。

```python
import pandas as pd

power_weather = pd.read_csv(
    'datasets/tepco_power_weather_2024_2025.csv',
    parse_dates=['日時', '気象観測日時'],
)
# 比較するモデルで、使う行をそろえる例
features = ['東京_気温(℃)', '東京_相対湿度(%)', '東京_日照時間(h)']
analysis_data = power_weather.dropna(subset=['当日実績(万kW)'] + features).copy()
train = analysis_data[analysis_data['日時'] < '2025-01-01'].copy()
test = analysis_data[analysis_data['日時'] >= '2025-01-01'].copy()
```

## 原データと再作成

- `tepco_power_weather_2024_2025_sources.zip`：電力の月別ZIP24件と、東京の気象の月別CSV24件を取得したまま格納しています。内部の `manifest.json` に取得URL・POSTパラメーター・SHA-256を記録しています。
- `tepco_power_weather_2024_2025.json`：件数、欠測箇所、品質情報、結合ルール、元教材との照合結果、データと原データZIPのSHA-256を記録しています。
- `../scripts/build_tepco_power_weather.py`：保存した原データZIPだけからCSVと検証結果を再作成します。ネット接続は不要です。pandasを使用します。

リポジトリのルートからの実行例:

```sh
.venv/bin/python notebook/scripts/build_tepco_power_weather.py
```

出典:

- 東京電力パワーグリッド「でんき予報」[過去の電力使用実績データ](https://www.tepco.co.jp/forecast/html/download_year-j.html)。各月ZIPは `https://www.tepco.co.jp/forecast/html/images/YYYYMM_power_usage.zip`。
- 気象庁[過去の気象データ・ダウンロード](https://www.data.jma.go.jp/risk/obsdl/index.php)。地点は東京、種類は時別値、要素は気温・相対湿度・降水量・風向風速・日照時間を指定しています。結合CSVには風向は含めず、原CSVに保存しています。
- 気象庁[ダウンロードファイルの形式と品質情報](https://ds.data.jma.go.jp/risk/obsdl/top/help3.html)、[気象要素の説明](https://www.jma.go.jp/jma/kishou/know/amedas/kaisetsu.html)。原CSVの現象なし情報・均質番号も原データZIP内に残しています。


# ビール支出額・購入数量と月別気象（回帰教材の試行データ）

家計調査のビールについて、支出額・購入数量と東京の月別気象を組み合わせて回帰を試しています。現在のlesson03本編に使うデータとは別の、題材検討用データです。

| ファイル | 家計調査の対象・目的変数 | 期間・件数 |
| --- | --- | --- |
| `beer_national_tokyo_weather_2015_2025.csv` | 全国、二人以上の世帯の1世帯当たり月間ビール支出額（円） | 2015〜2025年、132か月 |
| `beer_tokyo_weather_2015_2024.csv` | 東京都区部、同じ世帯区分の月間ビール支出額（円） | 2015〜2024年、120か月 |
| `beer_quantity_national_tokyo_weather_2015_2024.csv` | 全国、同じ世帯区分の月間ビール購入数量（L） | 2015〜2024年、120か月 |

- 1行は1か月。支出額は名目額で、飲んだ量・店舗売上・出荷量ではありません。数量も家計が購入した量であり、飲食店で飲んだ分や国内出荷量ではありません。
- 気象はすべて東京の1観測地点（`s47662`）です。東京都区部の支出額は同地域の気象との対応を確認するために使います。全国の支出額・数量に対しては、東京の気温を季節変化の参考指標として組み合わせています。全国平均の気温と同一視しないでください。
- 気象列は月平均気温（℃）・月平均相対湿度（%）・月降水量合計（mm）・月日照時間（時間）・月平均風速（m/s）と、それぞれの品質情報です。列名の `東京_` は観測地点を表します。
- 全ファイルで月の重複・欠落・数値の空欄はありません。気象の正常値（品質8）と準正常値（品質5）を使用し、品質情報を残しています。準正常値を黙って正常値に置換したり、値の補間をしたりしていません。
- `年`・`月` は年月から取り出した値、`12月フラグ` は12月なら1、それ以外なら0です。目的変数から計算した特徴量ではありません。
- 気象はその月の観測値です。月が始まる前に予測する場合には、その時点で使える気象情報を用いる必要があります。
- 家計調査の選択条件は、品目「3X4 ビール」（内部コード `011100030`）、世帯「二人以上の世帯（2000年〜）」（`03`）。地域は全国（`00000`）または東京都区部（`13003`）です。
- 文字コードはUTF-8（BOM付き）。取得日: 2026年10月30日。

## 試行結果

最初に2015〜2022年の96か月で学習し、2023〜2024年の24か月で候補を比較しました。その後、同じモデルのまま2025年の12か月でも確認しています。全国の支出額についてのRMSE（円）は次の通りです。

| 方法 | 2023〜2024年 | 2025年 |
| --- | ---: | ---: |
| 学習期間の平均 | 262.3 | 288.6 |
| 学習期間の同じ月の平均 | 150.4 | 234.2 |
| 気温だけの単回帰 | 232.7 | 276.2 |
| 気温・湿度・降水量の重回帰 | 228.5 | 264.1 |
| 気温・12月フラグの重回帰 | 134.2 | 231.5 |

気温だけでは年末の支出の山を捉えにくく、12月の情報を加えたモデルは2023〜2024年に改善しました。ただし2025年では誤差が増え、年による支出水準の変化も見られます。東京都区部の支出額と全国の購入数量でも、気象変数だけによる改善は小さい結果でした。結果のよい月だけを除外・採用する処理はしていません。

2025年を確認した後の追加検討として、2015〜2024年で「気温・12月フラグ・年」のモデルを学習すると、2025年のRMSEは167.9円でした。これは試行後のモデル変更なので、独立な最終評価としては扱いません。

- `beer_regression_trial.png`：全国の散布図・時系列図と、同じモデルによる2023〜2024年・2025年の比較図。
- `beer_regression_trial.json`：全試行の条件とRMSE、品質・地域の注意点、データのSHA-256。
- `beer_monthly_weather_sources.zip`：e-Statの公開統計表の応答・選択条件・メタデータと、気象庁の元CSV・取得条件を保存。`manifest.json` に各ファイルのSHA-256と取得元を記録。
- `../scripts/build_beer_weather_dataset.py`：保存済み原データからCSV・試行結果・図を再作成。ネット接続は不要です。pandas・NumPy・BeautifulSoup・scikit-learn・Matplotlibを使用します。

```sh
.venv/bin/python notebook/scripts/build_beer_weather_dataset.py
```

出典:

- 総務省統計局「家計調査 家計収支編 二人以上の世帯」[品目分類（2025年改定）（総数：金額）](https://www.e-stat.go.jp/dbview?sid=0004023601)。全国の2015〜2025年を抽出。
- 同[品目分類（2020年改定）（総数：金額）](https://www.e-stat.go.jp/dbview?sid=0003343671)。東京都区部の2015〜2024年を抽出。
- 同[品目分類（2020年改定）（総数：数量）](https://www.e-stat.go.jp/dbview?sid=0003343670)。全国の2015〜2024年を抽出。ビールの単位は原表の「1l」をLと表記。
- 気象庁[過去の気象データ・ダウンロード](https://www.data.jma.go.jp/risk/obsdl/index.php)、東京、月別値、2015〜2025年。

# 紙幣の真贋判定（Banknote Authentication）

`banknote_authentication.csv` は、紙幣を模した真正・偽造の試料画像から得た特徴量を収録したlesson04の課題用データです。UCIの配布ファイルに列名を付け、拡張子を `.csv` にしました。1,372件の値と行順は原資料のままです。

- `variance`、`skewness`、`kurtosis`、`entropy` は、ウェーブレット変換した画像の分散、歪度、尖度、エントロピーです。
- `class` は真贋ラベルです。0が真正（762件）、1が偽造（610件）です。
- lesson04では `variance` と `skewness` を使い、同じ2特徴量とラベルを持つ重複行24件を実行時に除いてから学習用とテスト用に分けます。

出典は Volker Lohweg (2012), *Banknote Authentication*, UCI Machine Learning Repository（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）です。[データセット](https://doi.org/10.24432/C55P57)・[元データ](https://archive.ics.uci.edu/ml/machine-learning-databases/00267/data_banknote_authentication.txt)・[ラベルの対応に関する著者の回答](https://jamesmccaffreyblog.com/2020/08/18/in-the-banknote-authentication-dataset-class-0-is-genuine-authentic/)

# くずし字・手書き数字画像（KMNIST / MNIST）

`kmnist/` と `mnist/` は lesson06（CNN による画像分類）で使う 28×28 グレースケール画像データセットです。IDX 形式（gzip）の公式配布ファイルをそのまま同梱しており、**学生はダウンロード不要**です。

- `mnist/`：手書き数字 0〜9。lesson06 のメインデータ。明示的なライセンス表記がないため、出典と取得経緯を `mnist/README.md` に記録（2026-12-18 時点、公式 URL は 404、PyTorch 公式ミラーから取得）。
- `kmnist/`：Kuzushiji-MNIST。江戸末期のくずし字ひらがな10字（おきすつなはまやれを。公式のクラス対応表に従う）。lesson06 の Step 1 で `dataset_name = 'kmnist'` にした場合に使う発展用代替データ。ライセンス **CC BY-NC-SA 4.0**（出典・クレジットは `kmnist/README.md` 参照）。
- 両ディレクトリとも全ファイルの MD5 を公式公表値（KMNIST は公式 README、MNIST は torchvision のリソース定義）と一致させています。検証は `md5 kmnist/*.gz mnist/*.gz` で再実行できます。
