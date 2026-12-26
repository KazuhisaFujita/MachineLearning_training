---
marp: true
theme: default
paginate: true
size: 16:9
title: テーマ7 クラスタリング
description: lesson07のNotebookと併用する講義スライド
lang: ja
style: |
  section {
    font-family: "Hiragino Sans", "Noto Sans JP", "Yu Gothic", sans-serif;
    background: #fffdf8;
    color: #243532;
    padding: 48px 64px;
    font-size: 30px;
    line-height: 1.55;
    justify-content: center;
  }
  h1 { color: #143a36; font-size: 44px; line-height: 1.3; margin-top: 0.3em; margin-bottom: 24px; }
  h2 { color: #143a36; font-size: 34px; }
  strong { color: #9a4d16; }
  p, li { margin-top: 0.35em; margin-bottom: 0.35em; }
  li + li { margin-top: 0.45em; }
  code { background: #f0ece2; color: #143a36; font-size: 0.88em; }
  pre { background: #f0ece2; font-size: 25px; padding: 20px 28px; }
  table { font-size: 27px; margin: 16px 0; }
  th { background: #eaf0ec; }
  td, th { padding: 10px 18px; border-color: #cbd7cf; }
  blockquote { border-left: 6px solid #d98f3d; color: #243532; padding: 8px 22px; margin: 24px 0; }
  section::after { color: #667971; font-size: 18px; }
  section.cover { background: #143a36; color: #fffdf8; }
  section.cover h1 { color: #fffdf8; font-size: 58px; }
  section.cover h2 { color: #e8b578; font-size: 36px; }
  section.cover::after { color: #cbd7cf; }
  section.practice { background: #edf3ef; }
  section.practice h1 { border-bottom: 4px solid #d98f3d; padding-bottom: 14px; }
  section.figure { padding-top: 30px; padding-bottom: 32px; }
  section.figure h1 { margin-bottom: 14px; }
  section.figure p { text-align: center; margin: 6px 0; }
  section.figure img { object-fit: contain; }
  section.figure .caption { font-size: 25px; text-align: left; margin-top: 10px; }
  .small { font-size: 24px; color: #53675e; }
  .flow { display: flex; align-items: center; gap: 18px; margin: 28px 0; }
  .flow.narrow { gap: 14px; margin: 22px 0; }
  .flow.narrow .box { font-size: 24px; padding: 14px 12px; }
  .box { flex: 1; border: 2px solid #b8ccc3; border-radius: 12px; padding: 18px; background: #edf3ef; text-align: center; font-size: 27px; }
  .box strong { display: block; margin-bottom: 8px; }
  .arrow { color: #9a4d16; font-size: 34px; }
  section.compact table { font-size: 25px; }
  section.compact td, section.compact th { padding: 8px 16px; }
  section.dense { font-size: 27px; }
  /* Text-heavy slides use a slightly tighter layout so no content is clipped in PDF/HTML. */
  section.tight {
    padding-top: 28px;
    padding-bottom: 28px;
    font-size: 23px;
    line-height: 1.32;
  }
  section.tight h1 { font-size: 38px; margin-bottom: 14px; }
  section.tight table { font-size: 22px; }
  section.tight td, section.tight th { padding: 6px 12px; }
  section.tight .caption { font-size: 22px; line-height: 1.32; }
  section.tight pre { font-size: 22px; padding: 14px 22px; }
  section.tight .flow { margin: 16px 0; }
  section.tight .box { font-size: 22px; padding: 12px 10px; }
  section.tight .small { font-size: 21px; }
  .twocol { display: grid; grid-template-columns: 1.05fr 1fr; gap: 36px; align-items: center; }
  .twocol img { width: 100%; object-fit: contain; }
  .threecol { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 24px; align-items: center; }
  .threecol img { width: 100%; object-fit: contain; }
  .result { display: flex; align-items: center; gap: 48px; margin: 10px 0 18px 0; }
  .result .big { font-size: 76px; color: #9a4d16; font-weight: bold; line-height: 1; }
  .result .big small { font-size: 30px; color: #243532; font-weight: normal; }
  .pill { display: inline-block; background: #eaf0ec; border: 2px solid #b8ccc3; border-radius: 10px; padding: 2px 14px; font-size: 25px; }
  h1 .src { display: inline-block; background: #9a4d16; color: #fffdf8; border-radius: 8px; padding: 2px 14px; font-size: 21px; font-weight: normal; vertical-align: middle; margin-left: 14px; }
---

<!-- _class: cover -->

<!-- _paginate: false -->

# ラベルなしのデータから<br>まとまりを見つける
## 教師なし学習とk-means

テーマ7

<!-- 対応資料: ../notebook/lesson07_clustering_template.ipynb。講義資料「クラスタリング」（藤田一寿, Ver.20261230, リポジトリ直下 13_clustering.pdf、全44ページ）。スライド中では「資料」と呼び、p数字はこのPDFのページ。lesson06「CNNによる画像分類」に引き続いて、教師あり学習から教師なし学習へ進む。本Deckは資料の章順に復習＋Notebookの実習で構成（導入1〜4／定義と距離5〜8／k-meansの考え方9〜14／目的関数15〜18／性質と応用19〜23／クラスタ数24／実習25〜41／演習42〜43／まとめ44〜45）。全45枚。スライドの数値は .venv で Notebook 本文セルを再実行した結果（slides_07/assets/metrics.json）。演習A・Bのセルは受講者が実行するため資産生成では実行せず、数値は示さない。 -->

---

# 今日、確かめたいこと

1. <strong>ラベルがなくてもグループは分けられるのか</strong> — k-meansは「近い点ほど同じグループ」と仮定して中心を動かす（スライド10〜18）
2. <strong>「誤差」が何を小さくしているのか</strong> — 中心までの距離の2乗の合計（SSE・inertia）。中心の移動でどう減るか、Kを増やすとどうなるか（スライド15〜18・31〜34・39〜41）
3. <strong>得られたグループに「正解」はあるのか</strong> — クラスタと実際の種類は必ずしも一致しない。Kの選び方は分析の目的次第である（スライド22・36〜37・40〜43）

<div class="small">講義「クラスタリング」（<strong>資料</strong>）を章順にたどり、NotebookのIris実習と結びつけるために補足します。</div>

<!-- 学習のゴールを3問で提示（lesson06「今日、確かめたいこと」の形式）。本Deckは資料44ページの章順をたどる構成。 -->

---

<!-- _class: compact dense tight -->

# lesson01〜06からlesson07へ

<table style="font-size:23px">
<thead><tr><th>回</th><th>新しく手にした道具</th></tr></thead>
<tbody>
<tr><td>01〜02</td><td>データ整理とEDA：表とグラフで分布・関係を見る</td></tr>
<tr><td>03</td><td>回帰：数式で連続値を予測し、RMSEで評価する</td></tr>
<tr><td>04</td><td>分類：決定境界を引き、誤りの内訳（混同行列）を読む</td></tr>
<tr><td>05</td><td>ニューラルネットワーク：予測のつくり方そのものを学習する（誤差逆伝播）</td></tr>
<tr><td>06</td><td>CNN：画像の「局所」を見る（畳み込み＋プーリング＋全結合）</td></tr>
<tr><td><strong>07（今日）</strong></td><td><strong>クラスタリング：ラベルなしのデータからまとまりを探す（教師なし学習）</strong></td></tr>
<tr><td>次回</td><td>発表準備：自分のデータでEDA→モデリング→評価→報告を一巡する</td></tr>
<tr><td>期末</td><td>発表会：分析結果のプレゼンテーション</td></tr>
</tbody>
</table>

- lesson03〜06は<strong>「教える」</strong>学習でした：正解を教え、未知データで正しさを測る。今日は<strong>正解を教えない</strong>学習です
- 「分ける → 学習する → 評価する」の主軸は続きますが、評価の基準は<strong>正解率ではなく「中心の周りにまとまっているか」</strong>に変わります

---

<!-- _class: tight -->

# 今日のデータとゴール

Irisの花弁の<strong>長さ・幅</strong>だけを使い、種類を教えずにグループ分けします。

| 項目 | 内容 |
| --- | --- |
| データ | Iris <strong>150輪</strong> × 花弁の長さ・幅（cm）の<strong>2つの特徴量</strong> |
| 入力 | 測定値だけ（<strong>種類のラベルは入力しない</strong>） |
| 作るもの | K=3のクラスタと中心、中心の移動の記録、K=1〜6の誤差の変化 |
| 誤差 | 中心までの距離の2乗の合計（SSE・inertia） |

<strong>今日のゴール:</strong> k-meansが何を繰り返し、何を小さくしているか説明できます。クラスタと実際の種類が<strong>必ずしも一致しない</strong>ことを、表と散布図から読み取れます。

<div class="small">150輪<strong>全体</strong>を使います。学習用・テスト用の分割はしません（未知データへの予測精度を測る演習ではないため）。</div>

<!-- Notebook冒頭の流れに対応。150輪全体を使うのは探索のためで、lesson04・05のような train/test 評価ではないことを明記する。 -->

---

<!-- _class: dense tight -->

# クラスタリングとは

- データを、<strong>似たものどうし</strong>に自動で分けることです
- <strong>クラスタ</strong>とは、データ点のかたまり（グループ）のことです
- 分けたあと、そのグループが<strong>何を意味するか</strong>は後で考える必要があります

<div class="flow narrow">
<div class="box"><strong>データ</strong>150輪の測定値</div><div class="arrow">→</div>
<div class="box"><strong>基準</strong>「近い」＝距離が小さい</div><div class="arrow">→</div>
<div class="box"><strong>グループ</strong>K個のクラスタ</div><div class="arrow">→</div>
<div class="box"><strong>解釈</strong>何のまとまりか考える</div>
</div>

<div class="small">画像を色の類似性で領域に分けるのもクラスタリングの一例です（資料p4）。</div>

<!-- 資料p2の定義とp4の領域分割例。意味づけは分けた後に別途考える、という点を最初に強調する。 -->

---

<!-- _class: tight -->

# 分類とクラスタリングの違い

<table>
<thead><tr><th></th><th>分類（教師あり学習）</th><th>クラスタリング（教師なし学習）</th></tr></thead>
<tbody>
<tr><td><strong>正解</strong></td><td>訓練データにクラスが<strong>あらかじめ与えられている</strong></td><td>どのクラスタかは<strong>与えられていない</strong></td></tr>
<tr><td><strong>やること</strong></td><td>正解に合わせる境界・モデルを作る</td><td>データの特徴から<strong>機械が</strong>グループを分ける</td></tr>
<tr><td><strong>評価</strong></td><td>未知データで正解率を測る</td><td>「まとまっているか」を見る（正解率ではない）</td></tr>
<tr><td><strong>名前</strong></td><td>クラスの意味は最初から決まっている</td><td>クラスタの意味は<strong>後から解釈する</strong></td></tr>
</tbody>
</table>

- 今日のNotebookでは、種類のラベルは<strong>クラスタリングの入力に入れません</strong>
- 種類は最後に<strong>比較するだけ</strong>です（スライド35〜37）

<!-- 資料p3。lesson04の分類（教師あり）との対比。Notebook §1の注記「種類のラベルはクラスタリングの入力に入れません」と対応。 -->

---

<!-- _class: dense tight -->

# グループにまとめる基準 — 距離

機械が点をまとめるには<strong>「近い」の基準</strong>が必要です。今日使うのは<strong>ユークリッド距離</strong>です。

$$d(\mathbf{x}, \mathbf{y}) = \sqrt{(x_1-y_1)^2 + (x_2-y_2)^2 + \cdots}$$

- 2次元では、長さと幅の差の2乗を足して平方根を取るだけです
- <strong>距離</strong>は似ているほど<strong>小さい</strong>値、<strong>類似度</strong>（例：コサイン類似度）は似ているほど<strong>大きい</strong>値です
- ほかの基準：ミンコフスキー距離（$p$乗）、マハラノビス距離（共分散 $\Sigma$ を使う）

<div class="small">基準を変えると、目的関数（スライド15）も変わります（コサイン類似度では目的関数を<strong>最大化</strong>します）。今日はユークリッド距離だけを使います。</div>

<!-- 資料p5。距離と類似度の向きの違いを強調。マハラノビス・ミンコフスキーは名前だけ紹介し、計算は扱わない。 -->

---

<!-- _class: tight -->

# クラスタリング手法の分類

| 種類 | 例 | 考え方 |
| --- | --- | --- |
| <strong>分割型</strong> | <strong>k-means</strong> | K個に直接分ける（今日） |
| 階層型 | 階層クラスタリング | 樹形図（デンドログラム）を作り、切る高さで分ける |
| 密度型 | DBSCAN | 密度の高いところをまとめる |
| モデル型 | GMM | 確率モデルで分布を仮定する |
| グラフ型 | Spectral clustering | 近さのグラフから分ける |

- 今日は<strong>分割型のk-means</strong>だけを扱います
- 階層クラスタリング（資料p43〜44）は発展として名前だけ紹介します

<!-- 資料p6の分類図を表に再構成。本Deckで扱わない手法は「名前と1行」で留め、k-means中心の構成を保つ。 -->

---

<!-- _class: dense tight -->

# 用語の整理

- <strong>データ点</strong>：データセットに含まれる1つのデータ。今日は1輪の花＝長さと幅の<strong>2つの数値</strong>
- <strong>クラスタ</strong>：データ点の集まり（グループ）
- <strong>セントロイド</strong>：クラスタの中心。所属する点の<strong>平均ベクトル</strong>

<div class="flow narrow">
<div class="box"><strong>データ点</strong>1輪の花<br><code>(長さ, 幅)</code></div><div class="arrow">→</div>
<div class="box"><strong>クラスタ</strong>近い点の集まり</div><div class="arrow">→</div>
<div class="box"><strong>セントロイド</strong>集まりの平均<br>（黒いXの位置）</div>
</div>

<div class="small">セントロイドは<strong>実際に測定した花の位置</strong>とは限りません。平均の座標だからです。</div>

<!-- 資料p9。Notebook §2の注記「中心は、実際に測定した花の位置にあるとは限りません」と対応。 -->

---

<!-- _class: dense tight -->

# k-meansの考え方

ユークリッド距離を基準に、<strong>所属クラスタ</strong>と<strong>セントロイド</strong>を繰り返し求めます。

<div class="flow narrow">
<div class="box"><strong>1. 所属を決める</strong>各点を最も近いセントロイドのクラスタに入れる</div><div class="arrow">⇄</div>
<div class="box"><strong>2. セントロイドを求める</strong>各クラスタの点の平均にする</div>
</div>

- セントロイドが動くと、<strong>「一番近い」</strong>も変わります
- 割り当てと中心の更新を繰り返すうちに、まとまりが落ち着きます
- クラスタ数 <strong>Kは自分で指定</strong>します。モデルが自動で見つける数ではありません

<!-- 資料p10。Notebook §2の説明「各点を最も近い中心へ割り当て、グループ内の平均へ中心を動かす操作を繰り返します」と対応。Kの指定はNotebook §2冒頭の注意点。 -->

---

<!-- _class: dense tight -->

# 所属クラスタの決め方 — 一番近い中心へ

- データ点は、<strong>最も近いセントロイド</strong>が所属するクラスタに入ります
- 2つの中心のどちらに近いかで所属が決まるので、境界は<strong>直線</strong>（高次元では超平面）になります

```python
labels = squared_distances.argmin(axis=1)  # 各中心への距離の2乗のうち最小のものを選ぶ
```

- 距離の2乗で比べるので、平方根は取らなくて結果は同じです（小さい順は変わらない）
- この「一番近い中心」という決め方が、後で<strong>Voronoi分割</strong>（スライド19）につながります

<!-- 資料p11。Notebook §4のassign_clustersのargminに対応。距離の2乗で比較できる理由を一言添える。 -->

---

<!-- _class: dense tight -->

# セントロイドの求め方 — 所属点の平均

- クラスタに所属するデータ点の<strong>平均ベクトル</strong>をセントロイドにします
- 長さの平均と幅の平均をそれぞれ取るだけです

$$m_k = \frac{1}{N_k}\sum_{i} r_{ik}\,\mathbf{x}_i$$

- $N_k$：クラスタ$k$に所属する点の数、$r_{ik}$：点$i$がクラスタ$k$に所属していれば1、そうでなければ0

<div class="small">次ページの目的関数で見ると、この「平均」が誤差を最小にする<strong>最適な</strong>中心であることが分かります（スライド17）。</div>

<!-- 資料p12とp17の結果。指示変数r_ikは資料p15の記法。Notebookの手書き実装のnew_centers（所属点の平均）に対応。 -->

---

<!-- _class: dense tight -->

# k-meansのアルゴリズム

<div class="flow narrow">
<div class="box"><strong>1. 初期化</strong>クラスタ数Kとセントロイドを決める</div><div class="arrow">→</div>
<div class="box"><strong>2. 所属を決める</strong>各点を一番近い中心のクラスタへ</div><div class="arrow">→</div>
<div class="box"><strong>3. セントロイドを更新</strong>所属点の平均にする</div><div class="arrow">→</div>
<div class="box"><strong>4. 繰り返す</strong>所属が変わらなければ終了</div>
</div>

- 初期化の仕方で<strong>結果が変わり得ます</strong>（スライド20・34）
- Notebookの追跡例では、初期中心を<strong>明示した3つの実データ点</strong>に固定して1回だけ実行します

<!-- 資料p13・p20の手順。Notebook §4は初期中心を明示し n_init=1 で追跡する点が通常の実行（n_init=10）と異なることをここで予告する。 -->

---

<!-- _class: dense tight -->

# 学習前と学習後

- <strong>初期化直後</strong>：セントロイドはクラスタの中心にないことが多い
- <strong>繰り返した後</strong>：セントロイドは集まりの中心へ移動し、点も所属するクラスタに落ち着く

<div class="small">「学習」とは、ここでは<strong>セントロイドの位置をデータに合わせる</strong>ことです。正解に合わせる学習ではありません。</div>

- Notebookの追跡では、初期中心は次の3点です（実データの行番号98・13・115）

| 初期中心 | 花弁の長さ（cm） | 花弁の幅（cm） |
| --- | ---: | ---: |
| 1つ目 | 3.0 | 1.1 |
| 2つ目 | 1.1 | 0.1 |
| 3つ目 | 5.3 | 2.3 |

<!-- 資料p14。初期中心は metrics.json の k3_explicit_init.initial_centers。Notebook §4で同じ初期中心から追跡するため、ここで値を提示する。 -->

---

<!-- _class: dense tight -->

# 目的関数 — 何を小さくするか

良いクラスタリングとは、点と所属するセントロイドの<strong>距離の2乗の合計が最小</strong>になるものです。

$$J = \sum_{i=1}^{N}\sum_{k=1}^{K} r_{ik}\,\|\mathbf{x}_i - \mathbf{m}_k\|^2$$

- $\mathbf{x}_i$：データ点のベクトル、$\mathbf{m}_k$：クラスタ$k$のセントロイド
- $r_{ik}$：点$i$がクラスタ$k$に所属していれば1、そうでなければ0（<strong>指示変数</strong>）
- 点1がクラスタ2に入っていれば、$r_{11}=0,\ r_{12}=1,\ r_{13}=0,\ \dots$ で、1つだけが1になります

<div class="small">この $J$ が Notebook の<strong>誤差</strong>です（クラスタ内平方和・SSE・inertia）。スライド31で具体例を見ます。</div>

<!-- 資料p15。Notebook §3のJ（所属クラスタだけの和）はこの指示変数形を簡約したもの。講師向け: 2つの表記が同じ量であることを確認させる。 -->

---

<!-- _class: dense tight -->

# 目的関数を小さくする（1）— 所属を決める

<strong>セントロイドを固定</strong>したとき、各点はどう所属すれば $J$ が小さくなるでしょうか。

- $J$ は各点の項に分解できます。点$i$の項は、所属するクラスタの距離の2乗<strong>1つだけ</strong>です
- したがって、点$i$は<strong>距離の2乗が最小のクラスタ</strong>に入れば、その項は最小になります

$$r_{ik} = 1,\quad \text{if } k = \arg\min_j \|\mathbf{x}_i - \mathbf{m}_j\|^2$$

<div class="small">つまり「一番近い中心へ入れる」（スライド11）は、偶然の決め方ではなく<strong>目的関数を最小にする</strong>操作です。</div>

<!-- 資料p16。Notebook §4の割り当て（argmin）に対応。 -->

---

<!-- _class: dense tight -->

# 目的関数を小さくする（2）— セントロイドを求める

<strong>所属を固定</strong>したとき、セントロイドをどこに置けば $J$ が小さくなるでしょうか。

- $J$ を $\mathbf{m}_k$ で微分して0とすると、解は<strong>所属点の平均</strong>になります
- ヘッシアンは $2N_k\mathbf{I}$ で、$N_k>0$ のとき正定値なので、この平均は<strong>唯一の最小</strong>です

$$\mathbf{m}_k = \frac{1}{N_k}\sum_{i} r_{ik}\,\mathbf{x}_i$$

<div class="small">「平均にする」（スライド12）も、目的関数を最小にする操作です（ただし所属点が0の<strong>空のクラスタ</strong>には当てはまらない）。微分の証明は資料p17〜18を参照してください。</div>

<!-- 資料p17〜18。証明の要点（微分=0・ヘッシアン正定値）だけを示し、計算過程は資料に委ねる。 -->

---

<!-- _class: dense tight -->

# 交互最適化 — 繰り返すうちに誤差は減る

2つの操作を交互に繰り返すことで、$J$ の値は<strong>増えません</strong>（減るか、同じ値になります）。

<div class="flow narrow">
<div class="box"><strong>所属を決める</strong>$J$を下げる</div><div class="arrow">→</div>
<div class="box"><strong>セントロイドを更新</strong>$J$を下げる</div><div class="arrow">→</div>
<div class="box"><strong>繰り返す</strong>変化しなくなったら終了</div>
</div>

- 変化しなくなった状態を<strong>収束</strong>と呼びます
- ただし、<strong>大域的最適解（あらゆる分け方の中で最小）とは限りません</strong>。初期値によっては別の結果に落ち着きます

<!-- 資料p19〜20。Notebook §4の注記「収束したからといって、あらゆる分け方の中で誤差が最小とは限りません」と対応。 -->

---

<!-- _class: figure tight -->

# k-meansは空間をVoronoi分割する

![h:330](assets/voronoi_demo.png)

<div class="caption">最も近いセントロイドで分けるので、空間は<strong>Voronoi分割</strong>されます。境界は直線（高次元では超平面）です。複雑な形のクラスタを1つとして取りにくいのはこのためです。</div>

<!-- 資料p25。voronoi_demo.pngは合成データ（3つの正規分布の塊・seed 7）の模式図で、Irisデータではない。metrics.jsonのvoronoi_demoに明記。 -->

---

<!-- _class: tight -->

# k-meansの利点と欠点

<table>
<thead><tr><th>利点</th><th>欠点</th></tr></thead>
<tbody>
<tr><td>実装が簡単で、考え方が分かりやすい</td><td><strong>外れ値</strong>の影響を受けやすい（平均だから）</td></tr>
<tr><td>計算量が比較的少ない</td><td>結果が<strong>初期値</strong>に依存する</td></tr>
<tr><td>セントロイドで空間を分けるので結果を理解しやすい</td><td><strong>細長い・複雑な形</strong>のクラスタを適切に分けにくい</td></tr>
</tbody>
</table>

<div class="small">欠点は「誤差を小さくする」という目的そのものから来ます。目的と合わない形のまとまりは、別の基準・手法が必要です（スライド22）。</div>

<!-- 資料p26。外れ値は平均（セントロイド）が引っ張られるため。 -->

---

<!-- _class: dense tight -->

# k-meansの応用

<strong>1. 新しいデータの所属を決める</strong>

- 学習済みのセントロイドに、新しい点を一番近い中心のクラスタに入れます
- ただしこれは「予測」ではなく、<strong>既存の中心への割り当て</strong>です

<strong>2. 量子化（圧縮）</strong>

- たくさんの点を $K$ 個のセントロイドで代表させます
- データを少数のベクトルに置き換えるので、<strong>圧縮</strong>とも見なせます（細部は失われます）

<!-- 資料p27〜28。新しい点への割り当ては再学習なし。量子化は画像の減色（資料p24）にもつながる。 -->

---

<!-- _class: dense tight -->

# クラスタリングに正解はあるのか

- 同じデータでも、<strong>基準・手法・クラスタ数</strong>によって結果は変わります
- データだけから、唯一の正しい分け方が決まるとは限りません
- <strong>分析の目的</strong>に応じて、特徴量・手法・クラスタ数を選ぶ必要があります

<div class="small">次ページの実習で見ますが、花弁の長さ・幅だけの距離でできるまとまりと、生物学的な種類は<strong>必ずしも一致しません</strong>。</div>

<!-- 資料p29〜34（p30〜33は参加型の問いかけページ）。Notebook §5の結論に対応。 -->

---

<!-- _class: dense tight -->

# スケールと距離

- 特徴量の数値の範囲が<strong>大きいものほど</strong>、距離への影響が大きくなります
- 単位が同じでも、値の広がりが違えば影響は変わります

| Iris（今日のデータ） | 最小 | 最大 | 広がり |
| --- | ---: | ---: | ---: |
| 花弁の長さ（cm） | 1.0 | 6.9 | <strong>5.9</strong> |
| 花弁の幅（cm） | 0.1 | 2.5 | 2.4 |

- 今回は両方ともcmなので、測定値のまま距離を計算します（標準化はしません）
- 単位・広がりが大きく異なる特徴量を足す場合は、<strong>標準化</strong>などが必要か検討します

<!-- 資料p35〜37。範囲は metrics.json の dataset（再実行で確認）。Notebook §2の注記「同じ単位でも値の広がりが違えば距離への影響が変わります」と対応。標準化は発展として扱い、本実習では行わない。 -->

---

<!-- _class: dense tight -->

# クラスタ数をどう決めるか

- k-meansは<strong>クラスタ数を事前に指定</strong>しなければなりません
- しかし、データに何個のまとまりがあるかは最初から分かりません

**誤差だけでは決められない**

- 点の数と同じ数のクラスタにすれば、誤差は<strong>0</strong>になります
- でも「まとめる」という目的は達成できません

**エルボー法**

- Kを増やしながら誤差を描き、<strong>減り方が緩やかになる曲がり角（肘）</strong>を候補にします
- ただし明確な肘がない場合や、肘が複数ある場合もあります

<!-- 資料p39〜42。Notebook §6のエルボー法の導入に対応。Irisの具体的な曲線はスライド39〜40で見る。 -->

---

<!-- _class: compact tight -->

# 実習の進め方

ノートブックは<strong>上から順に実行</strong>します。淡い緑のページでノートブックに移り、実行後にスライドへ戻って結果を共有します。

| 実習スライド | Notebookの見出し | 確認すること |
| --- | --- | --- |
| 26 | 1. まず散布図を見る | まとまりの見え方（ラベルなし） |
| 28 | 2. クラスタリングして、散布図を色分けする | K=3・中心・誤差31.371 |
| 32 | 3〜4. 誤差と中心の移動 | 反復0〜7・誤差の減少 |
| 35 | 5. 実際の花の種類と比べる | クロス集計の読み方 |
| 38 | 6. クラスタ数Kを変える | K=1〜6の誤差・エルボー |
| 42〜43 | 演習A・B（必須） | Penguins・K=3とエルボー |

---

<!-- _class: practice tight -->

# Notebookで実習 ①

Notebookの<strong>1. まず散布図を見る</strong>を進みます。

1. 花弁の長さ・幅の2列だけを使うことを確認
2. すべて同じ色（グレー）の散布図を描く
3. 離れているまとまりと、右上の大きなまとまりを見る

実行したらスライドに戻り、結果を確認します。

---

<!-- _class: figure tight -->

# 散布図をまず見る

![h:355](assets/iris_before.png)

<div class="caption">1点が1輪の花です。左下に離れたまとまりがあり、右上に大きなまとまりがあります。種類のラベルは<strong>まだ使っていません</strong>。</div>

<div class="small">観察すること：右上の大きなまとまりは、さらに分けられそうですか。2グループと3グループでは、どちらが自然に見えますか。</div>

<!-- Notebook §1（cell 2）の図。iris_before.pngは本文セルの再実行。 -->

---

<!-- _class: practice tight -->

# Notebookで実習 ②

Notebookの<strong>2. クラスタリングして、散布図を色分けする</strong>を進みます。

1. `K = 3` を指定し、初期中心を明示して `KMeans` を実行
2. クラスタリング前後の散布図を比べる
3. クラスタ中心の表と「中心までの距離の2乗の合計」を見る

実行したらスライドに戻り、結果を確認します。

---

<!-- _class: figure tight -->

# K=3で色分けする

![h:335](assets/iris_k3.png)

<div class="caption">点の位置は前後で同じです。変わったのは、点に割り当てたクラスタと色です。黒いXは各クラスタの中心（所属点の平均）です。</div>

<div class="small">読み取り：右上の2クラスタは、どのあたりで接していますか。中心は実際に測定した花の位置とは限りません。</div>

<!-- Notebook §2（cell 5）の図。iris_k3.pngは本文セルの再実行。 -->

---

<!-- _class: tight -->

# 中心・件数・誤差を読む

| クラスタ | 件数 | 花弁の長さの平均（cm） | 花弁の幅の平均（cm） |
| --- | ---: | ---: | ---: |
| 0 | 52 | 4.269 | 1.342 |
| 1 | 50 | 1.462 | 0.246 |
| 2 | 48 | 5.596 | 2.038 |

- 中心までの距離の2乗の合計（inertia）：<strong>31.371</strong>
- `0`・`1`・`2` は<strong>グループを区別する番号</strong>です。最初から「クラスタ0＝setosa」のような意味はありません
- 番号を入れ替えても、同じ花どうしがまとまっていれば同じ分け方です

<!-- Notebook §2（cell 7）の集計。metrics.json の k3_explicit_init。件数はクラスタ1が50、0が52、2が48。番号の任意性はNotebook §2の注記に対応。 -->

---

<!-- _class: dense tight -->

# 「誤差」は何を小さくしているのか

ここでいう誤差は、<strong>各点と所属するクラスタ中心との距離の2乗を合計した値</strong>です。

$$J = \sum_{i=1}^{n}\|x_i - \mu_{c_i}\|^2$$

- $x_i$：花$i$の「長さ・幅」、$c_i$：所属するクラスタの番号、$\mu_{c_i}$：その中心
- 例：点が (4.0, 1.0)、中心が (4.5, 1.2) なら、その点の寄与は <code>(4.0−4.5)² + (1.0−1.2)² = 0.29</code>

<div class="small">RMSEや分類の誤分類件数とは違う量です。<strong>同じデータ・同じ尺度・同じK</strong>のときだけ、値が小さいほど中心の周りにまとまっています。</div>

<!-- Notebook §3。資料p15のJと対応。例の数値はNotebook §3の例。 -->

---

<!-- _class: practice tight -->

# Notebookで実習 ③

Notebookの<strong>3〜4. 誤差と中心の移動</strong>を進みます。

1. 同じ初期中心から、割り当てと中心の更新を1回ずつ記録する
2. 反復0〜終了までの誤差の表を見る
3. 初期・1回後・2回後・終了時の散布図と誤差の推移を比べる

実行したらスライドに戻り、結果を確認します。

---

<!-- _class: figure tight -->

# 同じ点の上で、中心と所属が変わる

![h:355](assets/trace_snapshots.png)

<div class="caption">黒いXがその時点の中心です。中心が動くと「一番近い」も変わり、点の所属が変わります。誤差は <strong>88.32 → 39.51 → 33.02 → 31.37</strong> と減っています。</div>

<div class="small">横軸の「反復回数」は固定したK=3で中心を更新した回数です。クラスタ数Kではありません。</div>

<!-- Notebook §4（cell 12）のスナップショット。trace_snapshots.pngは本文セルの再実行。反復は0・1・2・7（len(trace)-1）。 -->

---

<!-- _class: figure tight -->

# 誤差の推移 — 減り方が速いのは最初

![h:330](assets/error_by_iteration.png)

<div class="caption">反復0（初期中心）の誤差 <strong>88.320</strong> から、<strong>6回目の更新</strong>で所属が変わらなくなり、<strong>7回目は中心の移動が0</strong>（誤差は6回目と7回目で同じ <strong>31.371</strong>）でした。誤差は増えることはなく、変化しなくなった状態を<strong>収束</strong>と呼びます。</div>

<div class="small">この追跡は明示した初期中心から<strong>1回だけ</strong>実行したものです（<code>n_init=1</code>）。収束しても大域的最適とは限りません。Kを変えた比較（スライド39〜40）は別の話です。</div>

<!-- Notebook §4（cell 10・12）。error_by_iteration.pngは本文セルの再実行。metrics.jsonのmanual_trace（iterations 0..7）。最終誤差はKMeansのinertia 31.371と一致。 -->

---

<!-- _class: practice tight -->

# Notebookで実習 ④

Notebookの<strong>5. 実際の花の種類と比べる</strong>を進みます。

1. ここで初めて種類のラベルを取り出す
2. 左は得られたクラスタ、右は実際の種類の散布図を比べる
3. クロス集計の表（行＝クラスタ、列＝実際の種類）を読む

実行したらスライドに戻り、結果を確認します。

---

<!-- _class: figure tight -->

# 実際の種類と比べる

![h:335](assets/iris_vs_species_fixed.png)

<div class="caption">左は得られたクラスタ（色＝クラスタ）、右は実際の種類（<strong>記号のみ・色は使っていない</strong>）です。左右を対応させて、集まりの重なりを見てください。</div>

<!-- Notebook §5（cell 15）と同じデータ・所属で再描画した iris_vs_species_fixed.png。cell 15 の図はクラスタと種類で同じ tab10 色を使い、左右で色の意味が異なるため、スライド用には右パネルを記号のみにした（左パネルは Notebook の plot_clusters と同一）。クラスタリングに種類を入力していないことを明記。 -->

---

<!-- _class: tight -->

# クラスタ ≠ 種類

<table>
<thead><tr><th>クラスタ</th><th>setosa</th><th>versicolor</th><th>virginica</th></tr></thead>
<tbody>
<tr><td>0</td><td>0</td><td><strong>48</strong></td><td>4</td></tr>
<tr><td>1</td><td><strong>50</strong></td><td>0</td><td>0</td></tr>
<tr><td>2</td><td>0</td><td>2</td><td><strong>46</strong></td></tr>
</tbody>
</table>

- <strong>この実行では</strong>、クラスタ1は50輪すべてsetosaでした。クラスタ0と2は、2種類が混ざっています
- 花弁の長さ・幅の距離で自然にできるまとまりと、生物学的な種類は<strong>必ずしも一致しません</strong>
- クラスタ番号と種類のラベル番号をそのまま比較して<strong>正解率を計算しません</strong>。種類と違うクラスタに入った点を、分類の「誤分類」と決めつけません

<!-- Notebook §5（cell 15・16）のクロス集計。metrics.jsonのspecies_comparison。クラスタ1=50/50 setosaの記述は「この実行では」と限定する。 -->

---

<!-- _class: practice tight -->

# Notebookで実習 ⑤

Notebookの<strong>6. クラスタ数Kを変える</strong>を進みます。

1. K=1〜6で誤差を計算する（初期値を変えて10回実行し、最も誤差が小さい結果を使う）
2. K=2・3・4・5の散布図を比べる
3. Kと誤差のグラフで、減り方が緩やかになる場所を探す

実行したらスライドに戻り、結果を確認します。

---

<!-- _class: figure tight -->

# Kを変えると、分かれ方はどう変わるか

![h:355](assets/k_sweep_scatter.png)

<div class="caption">各図の番号は任意です。K=2では小さい花弁と大きな花弁に分かれ、K=3では右上のまとまりが2つに分かれます。K=4・5では、もともと1つに見えたまとまりも分けられます。<strong>このK=3の色はスライド29と異なります</strong>（分け方は同じで、番号・色の割り当てだけが変わっています）。</div>

<!-- Notebook §6（cell 18）の散布図。k_sweep_scatter.pngは本文セルの再実行。n_init=10・random_state=42。 -->

---

<!-- _class: figure tight -->

# Kと誤差 — 増やすほど誤差は減る

![h:330](assets/k_sweep_error.png)

<div class="caption">K=1〜6の誤差：<strong>550.895 → 86.390 → 31.371 → 19.466 → 13.917 → 11.040</strong>。一番大きく減るのは <strong>K=1→2</strong> で、K=3以降はほぼ横ばいです。折れ目は2〜3のあいだにあり、<strong>一意な肘はありません</strong>。<strong>誤差が小さいだけでは最適なKとは言えません</strong>（Kを増やすほど中心を点の近くに置けます）。</div>

<!-- Notebook §6（cell 18）。k_sweep_error.pngは本文セルの再実行。metrics.jsonのk_sweep。エルボーの読み方はスライド41でも扱う。 -->

---

<!-- _class: dense tight -->

# クラスタ数をどう考えるか

- <strong>エルボー法</strong>：減り方が緩やかになる曲がり角を候補にします。ただし明瞭な曲がり角がない場合もあります
- <strong>散布図の見え方と分析の目的</strong>も根拠にします。K=2と3では、どのまとまりが分割されたかを確認してください
- 初期値や特徴量を変えると、クラスタ番号も変わり得るので、<strong>番号の一致だけでK間で比べません</strong>
- 今回のK=3は、明示した初期中心（<code>n_init=1</code>）でも、初期値を変えて10回実行（<code>n_init=10</code>）でも、同じ誤差 <strong>31.371</strong> に到達しました（設定が複数異なるため、<code>n_init</code> の効果を比べた実験ではありません）

<div class="small">発展（今回は扱いません）：4つの特徴量への拡張、標準化、シルエットスコア。元の尺度と標準化後では距離の単位が異なるため、誤差の数値をそのまま比べて優劣を付けません。</div>

<!-- Notebook §6の注記に対応。Kの比較はn_init=10・random_state=42（スライド38）。局所解の可能性はmetrics.jsonのk_sweep.noteにも記載。 -->

---

<!-- _class: practice tight -->

# 演習A：ペンギンのくちばしでK=3

`notebook/datasets/penguins.csv` の<strong>くちばしの長さ・厚さ</strong>（mm）を使い、K=3でクラスタリングします。

1. 2列に欠損がある2行を除き、<strong>342件</strong>を使います（品種ラベルは使いません）
2. クラスタリング前後の散布図（図1）、クラスタ中心の表、クラスタサイズの表を作る
3. 各クラスタの特徴を2〜3文で説明する。黒いXの意味と、クラスタ番号が最初から意味を持たない理由も書く

<div class="small">K=3は<strong>演習で固定した値</strong>で、最適なKでも種類数でもありません。実行条件は演習Bと同じにそろえます（<code>random_state=42</code>・<code>n_init=10</code>・<code>max_iter=300</code>・<code>tol=1e-4</code>）。</div>

<!-- Notebook「演習A」（cell 21〜22）の課題文に対応。提出課題セルは受講者が実行するため、スライドでは結果数値（中心・inertia・サイズ）を示さない。 -->

---

<!-- _class: practice tight -->

# 演習B：エルボー法でクラスタ数を推定する

演習Aと同じデータと設定で、K=1〜6のinertiaを計算します。

1. K=1〜6のinertiaの表とグラフ、K=2・3・4・5の散布図（図2）を作る
2. エルボー・散布図・クラスタサイズを根拠に、<strong>自分で推定するKを決める</strong>
3. 推定したKと根拠を2〜3文で書く。inertiaが最小のKだけを選ばない理由、クラスタ番号・色をK間で直接比較できない理由も添える

<div class="small">一意に正しいKがあるわけではありません。コードがKを自動選択することはありません。CSVには品種列もありますが、<strong>読まないでください</strong>（「正解」に合わせる誘惑を避けるため）。</div>

<!-- Notebook「演習B」（cell 23〜24）の課題文に対応。結果数値は示さない。 -->

---

<!-- _class: dense tight -->

# まとめ

1. <strong>k-means</strong>は「一番近い中心へ入れる」と「中心を平均にする」を繰り返します
2. その2つの操作は、どちらも<strong>目的関数 $J$（中心までの距離の2乗の合計）を下げる</strong>操作です
3. 収束しても<strong>大域的最適とは限りません</strong>。初期値とKで結果は変わります
4. <strong>クラスタと実際の種類は必ずしも一致しません</strong>。Kの選び方は分析の目的次第です

<strong>そして今日の実習:</strong> IrisのK=3では誤差が <strong>88.320 → 31.371</strong> に減り、クラスタ1は50輪すべてsetosaでしたが、クラスタ0・2には2種類が混ざっていました。

---

<!-- _class: compact dense tight -->

# まとめとレポート：演習A・B

1. 演習Aのコードを実行し、図1・中心の表・サイズの表から各クラスタの特徴を説明します。
2. 演習Bのコードを実行し、inertiaのグラフと散布図から自分でKを推定します。
3. 特徴量の広がりの違いが距離に与える影響も考察します。

**提出物は Word 形式のレポート1本です。**

- 氏名・提出日・使用データ（342件）と欠損行の扱い
- 演習A・Bの図表と考察、実行コードを付録に掲載
- 推定したKをコードで自動選択せず、inertiaが最小のKだけを選んでいないこと

<div class="small">Notebookの「レポート本文（テンプレート）」を使い、大学の電子メール（kazuhisa_fujita@komatsu-u.ac.jp）へ提出してください。</div>

<!-- Notebookの演習A・Bとレポート本文（cell 25）に対応。 -->
