---
marp: true
theme: default
paginate: true
size: 16:9
title: テーマ6 CNNによる画像分類
description: lesson06のNotebookと併用する講義スライド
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

# CNNで<br>手書き数字を分類する
## 画像の局所を見る畳み込みとプーリング

テーマ6

<!-- 対応資料: ../notebook/lesson06_cnn_digits_template.ipynb。講義資料「人工知能と学習理論8 畳み込みニューラルネットワーク」（藤田一寿, Ver. 20240715, リポジトリ直下 08_CNN.pdf）。スライド中では「資料」と呼び、p数字はこのPDFのページ。lesson05「ニューラルネットワーク」（slides_05）に引き続いて、表形式データ→画像へ進む。本Deckは資料47枚を章順に復習＋補足する構成（導入1〜5／基礎6〜9／畳み込み10〜15／プーリング16〜18／全結合と学習19〜21／表現の理論22〜26／実習27〜47（34〜35にlesson05接続の復習を挿入、45にCNN vs MLP、46〜47に学習済みフィルタ）／発展48〜52／任意の発展課題53〜54／まとめ55／提出課題56）。全56枚。スライドの数値は .venv で Notebook を初期設定（torch.manual_seed(42)）で再実行した結果（slides_06/assets/metrics.json）。表現の理論の実モデル図（22・25・26枚目）は、別途 generate_representation_assets.py で再学習したモデルの結果（slides_06/assets/representation_metrics.json）です。 -->

---

# 今日、確かめたいこと

1. <strong>CNNは画像をどう見ているのか</strong> — 畳み込みとプーリングは何を計算しているか（スライド10〜18）
2. <strong>フィルタの数値の中身は何か</strong> — 人が設計した値ではなく学習で得られたもの。実際の値と反応を見る（スライド20・22・25・26・46〜47）
3. <strong>モデルはどこで当たり、どこで間違えるか</strong> — テスト正解率・混同行列・誤分類の画像を読む（スライド40〜44）

<div class="small">講義「人工知能と学習理論8 畳み込みニューラルネットワーク」（<strong>資料</strong>）を章順にたどり、Notebookの実習と結びつけるために補足します。</div>

<!-- 学習のゴールを3問で提示（lesson02「今日、確かめたいこと」の形式）。本スライドDeckは資料47枚の構成（p2-6導入/p7-13・22畳み込み/p14-20プーリング/p21・23-24全結合と学習/p25-32表現/p33-45発展/p46-47まとめ）を順に復習する構成。-->

---

<!-- _class: compact dense tight -->

# lesson01〜05からlesson06へ

<table style="font-size:23px">
<thead><tr><th>回</th><th>新しく手にした道具</th></tr></thead>
<tbody>
<tr><td>01〜02</td><td>データ整理とEDA：表とグラフで分布・関係を見る</td></tr>
<tr><td>03</td><td>回帰：数式で連続値を予測し、RMSEで評価する</td></tr>
<tr><td>04</td><td>分類：決定境界を引き、誤りの内訳（混同行列）を読む</td></tr>
<tr><td>05</td><td>ニューラルネットワーク：予測のつくり方そのものを学習する（誤差逆伝播）</td></tr>
<tr><td><strong>06（今日）</strong></td><td><strong>CNN：画像の「局所」を見る</strong>（畳み込み＋プーリング＋全結合）</td></tr>
<tr><td>次回</td><td>クラスタリング：ラベルなしのデータからまとまりを探す（教師なし学習）</td></tr>
<tr><td>期末</td><td>発表会：自分のデータでEDA→モデリング→評価→報告を一巡する</td></tr>
</tbody>
</table>

- lesson03以降は同じ<strong>主軸</strong>の反復です：<strong>分ける → 学習する → 未知データで評価する → 強みと弱みを読む</strong>。今日はこれを画像に適用します
- lesson05のNN（重み付き和＋活性化関数＋誤差逆伝播）は、今日の<strong>畳み込み層・全結合層の土台</strong>です

<!-- 学習の方向性の可視化。コース全体（intro→Python→EDA→回帰→分類→NN→CNN→クラスタリング→発表会）の中でのlesson06の位置と、方法論の主軸（分割-学習-評価-読み解き）の継続を明示。次回のクラスタリングは教師なし＝今日はラベルありの教師あり分類である点との対比も示す。 -->

---

<!-- _class: figure tight -->

# 今日のネットワークの構造

![h:375](assets/cnn_architecture.png)

<div class="caption">1枚の<strong>28×28の画像</strong>から始めて、<strong>畳み込み＋ReLU</strong>で局所特徴を取り出し、<strong>MaxPool</strong>で地図を小さくし、最後に<strong>Linear（全結合層）</strong>で10種類の数字を判別します。<code>Conv2d</code>はlesson05に無かった新しい層、<code>Linear</code>と<code>ReLU</code>はlesson05と同じもの です。</div>

<!-- 対応するコードは Notebook Step 3 の class SimpleCNN。形の流れ（1×28×28 → 8×28×28 → 8×14×14 → 16×14×14 → 16×7×7 → 784 → 32 → 10）は metrics.json の model.shape_flow。conv1=Conv2d(1,8,3,padding=1), conv2=Conv2d(8,16,3,padding=1), Linear(784,32), Linear(32,10)。 -->

---

<!-- _class: tight -->

# lesson05からlesson06へ — 何が変わるか

lesson05では<strong>表形式データ</strong>を入力しました。今日は<strong>画像</strong>を入力します。

| | lesson05（アイスクリーム・Iris） | lesson06（手書き数字） |
| --- | --- | --- |
| 入力 | 気温1個／花弁の長さ・幅2個 | 28×28 = 784個のピクセル値 |
| 入力の形 | 特徴量を横に並べた行 | <strong>縦横のグリッド</strong>（位置関係がある） |
| モデル | 隠れ層はLinear＋ReLU | 畳み込み＋ReLU＋<strong>MaxPool</strong>＋全結合 |

- 画像もピクセル値を並べた数値データなので、<strong>lesson05の多層パーセプトロンでも分類はできます</strong>（45枚目で確認）
- しかし表の形にすると「どのピクセルがどこにあるか」が失われ、<strong>局所的な特徴や位置関係を活かせません</strong>

<!-- 資料p2の論点は7枚目の復習スライドに譲り、ここでは入力の形とモデルの違いの対比に絞る。 -->

---

<!-- _class: tight -->

# MLPで画像認識、「深くすれば」大丈夫？

- 画像は<strong>画素の値を並べた数値データ</strong>です。したがってlesson05の<strong>多層パーセプトロンでも分類はできます</strong>
- ただしピクセルを横に並べた行にすると、MLPは<strong>画像の局所的な特徴や画素の位置関係を利用する構造にはなっていません</strong>
- かといって<strong>層の数を増やせば性能が上がるわけではない</strong>、と資料は先に述べています
- 画像の性質（局所特徴・特徴の組み合わせ）を<strong>構造に取り入れる</strong>ことで性能が上がります。その代表が<strong>CNN</strong>です

<div class="small">資料には「深層ニューラルネットワークはCNNだけではない。畳み込みという構造的なバイアスなしに性能を高める方法もある」とも明記しています。今日は「画像の構造を使う代表例」としてCNNを扱います。</div>

<!-- 資料p2「多層パーセプトロンによる画像認識」＝画像は画素値の数値データでMLPでも分類可能だが局所特徴・位置関係を利用する構造になっていない。p3「深層ニューラルネットワークはうまく動くのか」＝単に層を増やしても性能は上がらない／画像の性質を利用する構造が有効／代表がCNN／ただしCNNだけが深層NNではない、の4点。 -->

---

<!-- _class: figure tight -->

# 画像は「ピクセルのグリッド」

![h:355](assets/mnist_grid.png)

<div class="caption">MNIST（本家手書き数字）データセットです。1枚は<strong>28×28のピクセル</strong>、各ピクセルは明るさの値を持ちます。ラベルは0〜9の<strong>10種類</strong>。データセット先頭の10枚で、上段が 5,0,4,1,9、下段が 2,1,3,1,4（先頭は順不同）。</div>

<!-- 学習用60,000枚＋公式テスト10,000枚。画像の形は (60000, 28, 28)。ピクセル値は元のデータで 0〜255（Notebookで /255.0 して 0〜1 に正規化）。クラス数は10。クラスごとの件数は 5421〜6742 とほぼ均等（metrics.json dataset.class_counts）。ファイルは datasets/mnist/ 同梱の公式配布（IDX形式・チェックサム検証済み）で、ダウンロード不要。 -->

---

# 画像の特徴と性質

資料では文字Aで「特徴」を考えます: <strong>分解</strong>すると斜めの線・横線・尖った形状。逆に<strong>推論</strong>して「これらの特徴を持つならAだろう」。

- <strong>局所的な特徴</strong>：画像のある一部分に特徴（線・角・濃淡の変わり目）が存在する
- <strong>特徴の位置</strong>：同じ特徴が画像のいろいろな場所に現れる
- <strong>特徴の組み合わせ</strong>：複雑な形は、単純な特徴の組み合わせでできている

784個を横に並べた表にすると、<strong>近くにあるピクセルの関係</strong>や<strong>位置</strong>が薄れます。そこで、CNNは<strong>2次元のまま</strong>小さな範囲を見て特徴を取り出します。

<!-- 資料p4「画像の特徴」：文字Aは斜めの線・横線・尖った形状から構成される（分解→推論の図）。資料p5「画像の性質」：局所的な特徴・特徴の位置・特徴の組み合わせの3点＋「CNNはこれらの性質を利用したニューラルネットワーク」。 -->

---

# CNNを構成する3つの部品

<div class="flow narrow">
<div class="box"><strong>畳み込み層</strong>画像の局所特徴を捉える。<br>資料の例では文字Aの「上の尖り」「中央のT字・横線」「下部の斜め線」</div>
<div class="arrow">→</div>
<div class="box"><strong>プーリング層</strong>AがずれてもAだが、ずれで特徴の場所もずれる。<strong>ズレを吸収</strong>する</div>
<div class="arrow">→</div>
<div class="box"><strong>全結合層</strong>捉えた特徴を使って画像を識別する。<strong>通常は多層パーセプトロン</strong>（=lesson05）</div>
</div>

<div class="small" style="margin-top:12px">上位の畳み込み層は「<strong>下層で捉えた特徴のさらに特徴</strong>」を捉えます。つまり<strong>特徴の組み合わせ</strong>を捉えることになります。</div>

<!-- 資料p6「畳み込みニューラルネットワークの構造」の4つの注記（特徴を捉える／ズレを吸収する／捉えた特徴の更に特徴＝組み合わせ／下層で捉えた特徴で識別・通常MLP）をそのまま対応させた。今日のSimpleCNN（conv1→pool→conv2→pool→全結合）も同じ部品順。 -->

---

<!-- _class: figure tight -->

# 畳み込みの計算

![h:355](assets/convolution_demo.png)

<div class="caption">画像に<strong>3×3のフィルタ</strong>を当て、重なった部分の各要素を<strong>掛けて足します</strong>。資料の実例（画像A・フィルタ）で、描いた特徴マップは<strong>資料の値と完全一致</strong>します（コードで検証）。このフィルタは<strong>頂部（とんがり）の形</strong>に反応し、頂部を覆う位置で最大の応答 <strong>3</strong> が出ます。</div>

<!-- 資料p7（画像A 9×9）・p8（フィルタ）→ p10（特徴マップ7×7）の実例そのもの。generate_slides_assets.py が特徴マップを計算し、資料p10の印刷値と完全一致を assert で検証（metrics.json convolution_demo.feature_map / peak_value=3 / peak_position_rc=[0,3]）。特徴マップの値が大きい場所＝そのフィルタが表す形に強く反応した場所（資料p10-11「特徴マップの値が大きい場所は、フィルタが表す画像特徴がある場所と一致する」）。この画像・フィルタは説明用の実例であり、MNISTの実データではない。 -->

---

<!-- _class: tight -->

# 特徴マップを読む — どこに、どれだけ反応したか

前スライドの特徴マップ（7×7）を読むと:

- <strong>頂部を覆う位置だけ値が3</strong>（最大）。フィルタの形（∧字型）が<strong>最も強く一致した場所</strong>です
- 脚の線分に重なる位置は2、わずかに重なる位置は1、<strong>形がない場所は0</strong>
- 資料の結論: 「<strong>特徴マップの値が大きい場所は、フィルタが表す画像特徴がある場所と一致する</strong>」

1つのフィルタは1枚の地図しか作れません。<strong>異なる形を見るにはフィルタの数だけ地図が要ります</strong>。今日のconv1は8フィルタ＝<strong>8枚の特徴マップ</strong>を作ります（46〜47枚目）。

<!-- 資料p10-11「特徴マップの値が大きい場所は、フィルタが表す画像特徴がある場所と一致する」。図の数値は metrics.json convolution_demo.feature_map（資料p10と完全一致を検証済み）。ピーク位置は peak_position_rc=[0,3]。 -->

---

<!-- _class: tight -->

# 畳み込みは lesson05の「重み付き和」

資料のとおり、畳み込みの計算は<strong>人工ニューロンと同じ</strong>です。lesson05で見た <code>nn.Linear</code> の重み付き和が、画像の上で<strong>位置をずらしながら</strong>繰り返されているものと考えるとつながります。

$$y = f\left(\sum_{i=1}^{9} w_i x_i + b\right)$$

- <strong>フィルタの数値＝人工ニューロンの重み</strong>（9個の $w_i$）
- 畳み込み層の出力は、通常<strong>バイアスを足し、活性化関数 $f$（今日はReLU）</strong>を通します
- つまり conv1 の出力は「<strong>8種類のReLU付き重み付き和</strong>を画像全体で計算したもの」です

<!-- 資料p9「畳み込みと人工ニューロン」: 畳み込みは画像の一部の画素値とフィルタの値を掛けて足す＝人工ニューロンの重み付き和と同じ、フィルタの値は重みに相当、通常バイアスを加え活性化関数で出力、y=f(Σw_i x_i + b)。lesson05スライド「Linearによる重み付き和」（a=Σw_i x_i + b）とReLU（活性化関数）の続き。conv1は8フィルタ＝8組の重み付き和、conv2はconv1の8chを受け取り16フィルタ（Conv2d(8,16,...)）。 -->

---

# 受容野 — 層を重ねると広く見る

あるユニットの出力に影響する<strong>入力画像の範囲</strong>を<strong>受容野</strong>と呼びます。

- 畳み込み層を重ねると、<strong>上位層のユニットは入力画像のより広い範囲</strong>の情報を利用できます
- conv1のユニットは3×3の範囲だけ見ますが、その上conv2が乗ると、<strong>conv2の1ユニットは元の画像のもっと広い範囲</strong>を見ています
- そのため上位層では、<strong>より大きな形状や特徴の組み合わせ</strong>を捉えられます

<!-- 資料p12「受容野」: あるニューロンの出力に影響を与える入力画像の範囲を受容野、畳み込み層を重ねることで上位層のニューロンはより広い範囲の情報を利用でき、より大きな形状や特徴の組み合わせを捉えられる。今回のconv1(3×3)→pool→conv2(3×3)で、conv2のユニットの受容野は元の画像のより広い範囲になる。 -->

---

# 畳み込み層の役割 — 局所結合と重み共有

<div class="flow narrow">
<div class="box"><strong>局所結合</strong>各ユニットは前の層の一部分とだけ接続</div>
<div class="arrow">＋</div>
<div class="box"><strong>重みの共有</strong>同じフィルタを画像中にスライドして同じ重みを使う</div>
</div>

- 重みを共有することで、<strong>同じ特徴を画像のどこからでも</strong>取り出せます
- <strong>異なるフィルタ</strong>を使えば、異なる特徴（異なる方向の線など）を取り出せます
- 1つのフィルタが画像全体で作り出す、応答の地図を<strong>特徴マップ</strong>と呼びます

<!-- 資料p13「畳み込み層の役割」: 局所結合・重みの共有・同じ特徴をさまざまな場所から抽出・異なるフィルタで異なる特徴・特徴マップ(feature map)。conv1は8フィルタ→8枚の特徴マップ、conv2は16フィルタ→16枚（Notebook の SimpleCNN）。重み共有はパラメータ数削減にも効く（conv1は 8×1×3×3+8＝80 パラメータだけで画像全体をカバー）。 -->

---

<!-- _class: tight -->

# ストライドとパディング — 出力サイズ

 convolutionの出力サイズは、フィルタサイズ $K$・ストライド $S$・パディング $P$ から決まります。

$$H_{out} = \frac{H + 2P - K}{S} + 1$$

- 今回のconvは $K=3, S=1, P=1$ なので $H_{out}=\frac{28+2-3}{1}+1=28$ → <strong>大きさは不変</strong>（28×28のまま）
- <strong>パディング</strong>：入力の周囲に値を補う。端もフィルタで見て、サイズを維持する役割
- <strong>ストライド</strong>：フィルタを何ピクセルずつ動かすか。大きいほど出力は小さくなる

<!-- 資料p22「ストライドとパディング」: Hout=(H+2P-K)/S+1。図の説明は本モデルの条件 K=3,S=1,P=1。MaxPool2d(2)はストライド2で高さ・幅が半分（28→14→7）。padding=1がなぜ28×28を保つかをこの式で示す。資料の並びではp21全結合層の直後だが、畳み込みの部品の話としてこの章にまとめている。 -->

---

<!-- _class: figure tight -->

# Maxプーリング

![h:345](assets/pooling_demo.png)

<div class="caption"><strong>MaxPool2d(2)</strong>は、特徴マップを<strong>2×2の範囲</strong>に分け、それぞれから<strong>最大の値</strong>を取り出して地図を小さくします。資料の4×4の特徴マップの実例で、右上のブロックの最大値<strong>4</strong>はそのまま残ります。出力は資料の値 <code>[[3,4],[2,3]]</code> と完全一致します（コードで検証）。</div>

<!-- 資料p19の4×4特徴マップ→2×2 Maxプーリングの実例そのもの。generate_slides_assets.py が出力を計算し、資料の印刷値 [[3,4],[2,3]] との一致を assert で検証（metrics.json pooling_demo.input / output）。本モデルでは conv 後の 28×28 を MaxPool2d(2) で 14×14 に、conv2 後の 14×14 をもう一度 MaxPool2d(2) で 7×7 にしている（Notebook の SimpleCNN）。 -->

---

# 画像がずれると、何が起きるか

資料は画像Aと、<strong>それを1ピクセル右にずらした画像</strong>で比べます。

- 畳み込みだけだと、とんがりの位置は<strong>ピンポイント</strong>で分かります（最大応答3の位置）。しかし<strong>画像がずれると、最大応答の位置もピクセル単位でずれます</strong>
- 同じ2つの画像を<strong>プーリング後</strong>の荒い地図で比べると、<strong>最大値はどちらも3のまま・最大値の位置は2か所共通</strong>（ピーク域全体も1マスずれるだけ）です
- つまり「特徴がある場所」は粗くなりますが、<strong>少しのずれでは結果が変わらない</strong> → ズレに強い

<div class="small">「細部の位置は失うが、少しのずれは許す」。プーリングの得るものと失うものは表裏一体です（次のスライド）。</div>

<!-- 資料p17「プーリングの役割」：畳み込みで特徴の場所がピンポイントに分かる→最大値を取る場所が広く、場所が特定できないのでは、という問い。p18：横にずれた画像では畳み込み特徴マップの最大値の場所がずれるが、プーリングした特徴マップの最大値の場所・値は2つの画像で同じ。この比較が「ずれに強い」の根拠。なお厳密には、最大値3のマスは元の画像が0行目の列1〜3・右にずれた画像が列2〜4で、共通は列2〜3の2か所（ピーク域は1マスずれる）。p18の「同じ」は大まかな言い回しなので、本文は「2か所共通」と正確に述べている（数値検証済み）。 -->

---

# プーリングがする仕事と、あきらめること

<div class="flow narrow" style="margin-top:6px">
<div class="box"><strong>得られること</strong>少しの位置ズレに強くなる<br>地図が小さくなり計算量が減る</div>
<div class="arrow">⇄</div>
<div class="box"><strong>失われること</strong>特徴の細かい位置情報は<br>粗くなる</div>
</div>

- 「Aが横や縦にずれてもAである」。ズレを吸収することで、<strong>画像がずれても同じ特徴</strong>として扱いやすくなります
- 特徴マップを小さくすると、<strong>後続の層の計算量が減ります</strong>
- 引き換えに「とんがりが<strong>どこにあるか</strong>」の精度は落ちます。おおよその位置は残ります

<!-- 資料p17-p20「プーリングの役割」: 畳み込みで特徴がある場所がピンポイントに分かる→プーリングで場所がぼやける(位置の情報は粗くなる)、しかし画像がずれてもMaxの場所は変わらずズレに強い、特徴マップを小さくして計算量削減、「特徴の細かな位置情報は失われるがおおよその位置に関する情報は残る」(p19)。 -->

---

# 全結合層は lesson05のニューラルネットワーク

畳み込みとプーリングで画像の特徴が取り出せたら、それを<strong>Flat</strong>してベクトルにし、<strong>lesson05と同じ全結合層</strong>に渡します。

- 抽出された特徴を受け取り、<strong>「どのクラスか」を判別</strong>するのが全結合層です
- 今回の全結合層は <code>Linear(784, 32) → ReLU → Linear(32, 10)</code>。lesson05の隠れ層と同じ形です
- 10クラスの<strong>スコア</strong>が出て、最大のクラスを予測します（<code>argmax</code>）

<!-- 資料p21「全結合層の役割」: 抽出された特徴を全結合層のNNに入力し、特徴とラベルの関係を学習＝識別問題を解く、特徴マップを入力し分類結果が出力。資料p31「表現学習」: CNNの最終層は分類を行うMLP、CNNはMLPがタスクを容易に行えるよう入力と特徴の変換を学習で獲得＝表現学習。lesson05では入力そのものだった特徴量を、CNNは前段の畳み込みで「作り出す」。 -->

---

# CNNは「フィルタを自分で学習する」

- 画像の特徴を捉える良いフィルタを、<strong>人が最初から設計できれば良い</strong>が、そうではない
- CNNでは、<strong>フィルタの数値（重み）も誤差逆伝播で学習</strong>します
- 全結合層の重みだけでなく、<strong>畳み込み層のフィルタも更新</strong>される。lesson05の <code>loss.backward()</code>・<code>optimizer.step()</code> が、そのままフィルタにも効いています

<!-- 資料p23「畳み込みニューラルネットワークの学習」: フィルタの値は人工ニューロンの重み、MLPと同様に誤差逆伝播で重みを修正できる、全結合層の重みだけでなく畳み込み層のフィルタも修正される。資料p24: 効果的なフィルタを事前に用意できれば良いがそうではない、学習により獲得する。lesson05スライド「学習の4ステップ」の backward()/step() がフィルタまで含めて全パラメータを更新する、という接続。 -->

---

# 層の形が変わっていく流れ（このモデル）

<table style="font-size:26px">
<thead><tr><th>層</th><th>出力の形 (ch, 高さ, 幅)</th><th>なぜその大きさに</th></tr></thead>
<tbody>
<tr><td>入力</td><td>1 × 28 × 28</td><td>白黒1チャンネル・28×28</td></tr>
<tr><td>conv1 + ReLU</td><td>8 × 28 × 28</td><td>フィルタ8個・padding1でサイズ不変</td></tr>
<tr><td>MaxPool(2)</td><td>8 × 14 × 14</td><td>2×2で半分の大きさ</td></tr>
<tr><td>conv2 + ReLU</td><td>16 × 14 × 14</td><td>フィルタ16個・padding1で不変</td></tr>
<tr><td>MaxPool(2)</td><td>16 × 7 × 7</td><td>2×2で半分</td></tr>
<tr><td>Flatten</td><td>784（＝16×7×7）</td><td>全結合に入れたいため1本に</td></tr>
</tbody>
</table>

<!-- 形の流れは metrics.json model.shape_flow と一致。ストライド1・パディング1で conv は大きさが変わらない（15枚目のストライドとパディングの式）。conv1: Conv2d(1,8,3,padding=1)、conv2: Conv2d(8,16,3,padding=1)。Flattenは classifier の1層目。資料p6の構造図に対応する本実習モデルの具体化。 -->

---

<!-- _class: figure tight -->

# フィルタの最大応答例

![h:330](assets/max_activating_examples.png)

<div class="caption">Notebookと同じ条件で<strong>再学習</strong>したモデル（今回<strong>0.977</strong>・235枚。既存の0.973・274枚とは<strong>別実行</strong>）について、テスト10,000枚から全フィルタの最大応答例を描画しました。発火する各フィルタで画像が異なり、<strong>層間比較や典型的な選好刺激の証明には使いません</strong>。色は各マップ独立スケールです。</div>

<div class="small">この選択例では conv1 は線、conv2 は疎な斑点に見えますが、上層が抽象化されているとは<strong>断定できません</strong>。conv1 の 1本（c1-2）・conv2 の 5本（c2-0・3・4・6・10）は全テストで 0 の<strong>死んだフィルタ</strong>でした。</div>

<!-- 資料p25「畳み込みニューラルネットワーク」：入力に近い層では線分の特徴、上位層で組み合わせ→抽象的（Zeiler and Fergus 2013）。p26は convolutional deep belief network（Lee et al. 2009）の図。今日のモデルでの実測は assets/generate_representation_assets.py が Notebook Step 0〜4 と同条件（シード42・学習10,000枚・8エポック）で CPU 再学習して作ったもの（representation_metrics.json の max_activating。この実行のテスト正解率 0.9765・誤分類235枚。既存資産の metrics.json（0.973）とは別実行・別環境のため重みは同一ではない）。最大応答は全フィルタについてテスト10,000枚の空間最大活性の最大値1枚で、発火する各フィルタで異なる画像を選ぶため、典型的な選好刺激や層間比較の証拠ではありません。特徴マップの色は各マップ独立スケールです。死んだフィルタ（全テストで最大活性がちょうど0）には画像を出さず「死んだフィルタ」と記す。 -->

---

# データ多様体

<div class="twocol">
<div>

- 高次元データは、たいてい<strong>低次元の構造（データ多様体）</strong>を作っています
- 資料の例: 「5」の画像を<strong>位置と角度だけ</strong>変える場合、変わる要素は<strong>水平位置・垂直位置・回転角度の3つだけ</strong>
- <strong>数値の数（784ピクセルなど）と、データの実質的な自由度は違う</strong>

</div>
<div>

- データ多様体はデータ空間より遥かに低次元 → <strong>多様体に合った基底関数</strong>なら低次元上で分類できる
- <strong>ニューラルネットワークは多様体に適応した基底関数のセットを学習</strong>し、出力に必要な次元も学習する
- これが高い次元の画像分類で性能が出る理由

</div>
</div>

<!-- 資料p27「データ多様体」：5の画像の例（水平・垂直・回転の3自由度。高次元空間に埋め込まれた3次元多様体）。p28：多様体に適合した基底関数、NNは基底関数のセットと出力に必要な次元を学習。補足として、MNISTの28×28=784次元も「書き方」程度の自由度しかない点に触れられる。 -->

---

# 階層表現

- 初期の層で<strong>エッジなどの低レベル特徴</strong>を検知し、後続の層で<strong>タスクに必要な組み合わせ</strong>から高レベル特徴を作ります
- 顔＝目、目＝エッジというように、世界が<strong>構成</strong>されているという考え方に対応します。<strong>構成的帰納バイアス</strong>（compositional inductive bias）
- 特徴・要素の<strong>組み合わせの可能性は、深さが増すにつれて指数関数的に増えます</strong>
- ニューラルネットワークはこの階層的表現を通じて、<strong>出力と入力空間を関連付け</strong>ます。「単純な特徴を組み合わせて複雑な特徴を表現する」
- 今日のモデルでは、22枚目の最大応答例は個々のフィルタの反応例、26枚目の PCA 散布図は fc1 での分離の傾向を示す<strong>補助</strong>として見ます。どちらも「特徴の組み合わせを学習した」ことを直接証明するものではありません

<!-- 資料p29「階層表現」の全要点：低レベル→高レベルの構成、構成的帰納バイアス、組み合わせの指数的増加、階層表現による入出力の関連付け。今日のモデルでの実測は22枚目（max_activating_examples.png）と26枚目（representation_pca.png、representation_metrics.json 参照）。22枚目は発火する各フィルタで異なる画像を選ぶ可視化であり、26枚目も2次元PCAとkNNの結果に依存するため、階層的特徴の組み合わせを直接証明する図ではありません。 -->

---

<!-- _class: figure tight -->

# 分散表現と局所表現

![h:360](assets/fc1_class_heatmap.png)

<div class="caption">fc1 の 32ユニット × 10クラス（真の数字）の平均活性です（<strong>生の値</strong>・正規化なし）。<strong>死</strong>＝テスト全件で0、<strong>微</strong>＝発火率0.1%未満のほぼ常時0です。平均活性は外れ値の影響を受けやすいため、活動の強さだけから選択性を判断しません。</div>

<div class="small"><strong>局所表現</strong>＝1つの情報を1ユニットで表す（「犬」ユニット）。<strong>分散表現</strong>＝複数のユニットの活動パターンで表す。今日のモデルでは常時0が<strong>13個</strong>、ほぼ常時0が<strong>1個（#3）</strong>で、実質的に発火するユニットは<strong>18個</strong>です。クラス別の平均活性のパターンはユニットによって異なり、複数の数字に非零の平均を持つユニットも、特定の数字に強く偏るユニットもあります。</div>

<!-- 資料p30「分散表現」：顔のメガネ・ヒゲのニューロン例、活性の独立性、層ごとの分散表現。p32「局所表現と分散表現」：個々のニューロンで表現 vs 活動パターンで表現。今日のモデルでの実測は assets/generate_representation_assets.py が再学習したモデルの fc1 32ユニットの真のラベル別平均活性（representation_metrics.json の fc1_class_heatmap）。dead_fc1 は max==0 の13ユニット、near_dead_fc1 は発火率0.1%未満の #3 です。JSONの n_active_fc1=19 は厳密に0でないユニット数、n_robust_active_fc1=18 は near_dead を除いた数です。units_at_half_of_unit_best は各ユニット内でのクラス平均の相対的な大きさを数える指標であり、クラスの一意性や選択性を直接示すものではないため、本文の結論には使いません。この図だけでは分散表現の優劣も断定しません。正規化すると弱いユニットが強く見えるため生の値で描きます。 -->

---

<!-- _class: figure tight -->

# 表現学習

![h:300](assets/representation_pca.png)

<div class="caption">テストからseed 42で層化ランダム抽出した2,000枚を fit／評価に分け、<strong>評価用1,000枚</strong>を各層の PCA 2次元で可視化しました（色＝真の数字）。fc1でまとまりが見える傾向です。PCA 10次元・5近傍分類（テスト画像内のfit／評価分離）は <strong>0.852 → 0.871 → 0.916 → 0.968</strong> です。2D図の座標は層間で直接比較できず、input→pool1の差も小さいため、単調な向上や階層性は断定しません。</div>

<div class="small">CNNの最終層は全結合層＝<strong>分類を行う多層パーセプトロン（MLP）</strong>です。MLPは直前の層で抽出された特徴を使って分類します。つまりCNNは「<strong>MLPがタスクを容易に行えるよう、入力と特徴の変換を学習で獲得</strong>」しています。<strong>これが表現学習</strong>です。lesson05では特徴量（気温・花びらの長さ）を<strong>人が与えたデータのまま</strong>MLPに通しました。今日はCNNが<strong>分類しやすい特徴への変換そのものを学習</strong>します。</div>

<!-- 資料p31「表現学習」：CNNの最終層は分類のMLP／MLPは直前層の特徴で分類／CNNはMLPがタスクを容易に行えるよう入力と特徴の変換を学習で獲得＝表現学習／「問題を解くのに適したデータの表現を学習する」。階層的表現（p29）や分散表現（p30）は、この「学習で獲得される表現」の性質の説明。今日のモデルでの実測は assets/generate_representation_assets.py が再学習したモデルの各段階の表現を PCA したもの（representation_metrics.json の representation_pca）。テストからseed 42で層化ランダム抽出した各クラス200枚・計2,000枚を各クラス100枚ずつ fit／評価に分け、PCAと5近傍は fit側だけでfit、評価側で評価しています。散布図は評価側1,000枚のみを、fit側でfitした2次元PCAで投影しています。このprobeはテスト画像のfit半分でPCA/kNNをfitする表現内部の比較であり、CNNのtrain→test汎化推定ではありません。input→pool1の差は小さく、単調な向上とは断定しません。2Dの説明分散は入力17.6%・pool1 18.8%・pool2 20.9%・fc1 42.1%で、層間で情報量や軸の意味が異なります。fc1はラベル付きで学習される層でもあるため、PCA-kNNの向上を階層的特徴の組み合わせの証拠とはしません。 -->

---

<!-- _class: tight -->

# 今日のデータとゴール

手書き数字（MNIST）をCNNで分類します。

| 項目 | 内容 |
| --- | --- |
| データ | 手書き数字 学習用<strong>10,000枚</strong>＋公式テスト<strong>10,000枚</strong>（28×28ピクセル・10クラス） |
| 入力 | 1枚＝縦横28×28のピクセル値（0〜1に正規化） |
| 予測するもの | 数字 <strong>0〜9</strong>（10クラスのスコア→argmax） |
| 損失関数 | 交差エントロピー（<code>CrossEntropyLoss</code>）＝lesson05の分類と同じ |

<strong>今日のゴール:</strong> 画像に対してCNNが何を計算しているかを構造で説明できます。テスト正解率と<strong>誤分類画像</strong>から、モデルの<strong>得意・苦手</strong>を語れます。

---

<!-- _class: tight -->

# データを2つに分ける — ここがlesson05と違う

| データ | 役割 | 件数 |
| --- | --- | --- |
| <strong>学習用</strong> | 重み・フィルタを更新する | <strong>10,000枚</strong>（60,000枚から層化抽出） |
| 検証用 | （今回は作らない） | — |
| <strong>テスト用</strong> | 最後に一度だけ評価する | <strong>10,000枚</strong>（公式テストセットそのもの） |

- 今回のNotebookは<strong>学習用・テスト用の2分割</strong>です。lesson05のような<strong>検証用データは使いません</strong>
- 学習用10,000枚を<strong>batch 64</strong>で回すので、1エポックに<strong>157回</strong>更新します（10,000÷64＝156.25）
- <strong>検証用がないので、学習曲線（次以降）は「学習用」だけ</strong>です。過学習の有無をこの曲線から直接は判断できません

<!-- 分割は train_test_split(train_images, train_labels, train_size=10000, random_state=42, stratify=train_labels)。層化抽出で各クラス比率を維持（学習用はクラス904〜1124枚）。テストはMNIST公式 t10k の10,000枚（クラス892〜1135枚）で、学習に使った60,000枚と完全に非交差。lesson05は学習/検証/テストの3分割で「検証用の値で重みを選んだ」が、lesson06のNotebookは検証用を作らず8エポック固定で学習し、テストで一度だけ評価する。この差を正直に示す（検証用の選別がない＝「最も良かった時点を選ぶ」手順はない）。バッチ更新（mini-batch）で lesson05のbatch learning（全件1回更新）とも違う。 -->

---

<!-- _class: compact tight -->

# 実習の進め方

ノートブックは<strong>上から順に実行</strong>します。淡い緑のページでノートブックに移り、実行後にスライドへ戻って結果を共有します。

| 実習スライド | Notebookの見出し | 確認すること |
| --- | --- | --- |
| 30 | Step 0〜Step 2（読み込み・分割） | 形 (60000, 28, 28)・train batch 数=157 |
| 33 | Step 3〜Step 4（モデル定義・学習） | 8エポックのloss・train正解率 |
| 39 | Step 5（評価・誤分類） | Accuracy・誤分類数・画像 |
| 45 | Step 5.5（CNN vs MLP・任意） | MLPとの正解率差 |
| 53 | 発展課題（任意） | フィルタ数比較の読み方 |
| 56 | 提出課題・振り返り | 誤分類画像の観察・レポート |

<!-- ページ番号は表紙を1枚目として数える（本Deckの実際の枚数）。PyTorch導入（%pip install torch）と %matplotlib の確認もStep 0で。 -->

---

<!-- _class: practice tight -->

# Notebookで実習 ①

Notebookの<strong>Step 0〜Step 2</strong>（ライブラリ読み込み・データ読み込み・分割）を進みます。

1. `device = cpu`（または cuda）と表示されることを確認
2. 「画像データの形 = (60000, 28, 28)」「テスト画像の形 = (10000, 28, 28)」を見る
3. サンプル画像（最初の数字）と、10枚のグリッド表示を見る
4. 「train batch 数 = 157」の確認（データはリポジトリ同梱。ダウンロード不要）

実行したらスライドに戻り、結果を確認します。

---

<!-- _class: dense tight -->

# 画像をテンソルの形に整える

<!-- datasets/mnist/ 同梱ファイルからの読み込み。図は学習用最初の1枚（label=5） -->
![h:100](assets/mnist_sample.png)

PyTorchのCNNは、入力を <strong>(データ数, チャンネル数, 高さ, 幅)</strong> の4次元で受け取ります（資料「画像データの形」解説）。

```python
X_train_tensor = torch.tensor(X_train, dtype=torch.float32).unsqueeze(1)
```

- `unsqueeze(1)` で「チャンネル数」の軸を1本足し、<strong>(10000, 28, 28) → (10000, 1, 28, 28)</strong> に
- 白黒画像なので<strong>チャンネル数は1</strong>。カラー画像ならRGBの<strong>3</strong>になる（資料の解説）
- ラベルは整数のまま `torch.long`（交差エントロピーが求める形）

<div class="small">同梱データ: <code>datasets/mnist/</code>（IDX・gzip、ダウンロード不要）。発展: <code>dataset_name = 'kmnist'</code> でKMNISTも実行できます。</div>

<!-- Notebook Step 1 解説「画像データの形」: (データ数, チャンネル数, 高さ, 幅)、白黒は1ch、カラーはRGBの3ch。X_testも同様に (10000,1,28,28)。図 mnist_sample.png は学習用最初の1枚（label=5）。Step 1 に dataset_name = 'kmnist' に切り替えるセルがあり、発展用にくずし文字（KMNIST）も同梱。 -->

---

<!-- _class: compact tight -->

# CNNモデルを定義する

```python
class SimpleCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 8, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(8, 16, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Linear(784, 32), nn.ReLU(), nn.Linear(32, 10),
        )
```

- `Conv2d(1, 8, 3, padding=1)`＝入力1ch→フィルタ8個、3×3、パディング1
- `features`が画像を見て特徴を取り出す部分、`classifier`がlesson05型の全結合で判別する部分
- 損失は <code>nn.CrossEntropyLoss</code>、optimizerは <code>Adam(lr=0.01)</code>。パラメータ数は<strong>26,698個</strong>

<!-- Notebook Step 3。modelのrepr（保存済み・再実行共通）: Conv2d(1,8,3,padding=1)→ReLU→MaxPool2d(2)→Conv2d(8,16,3,padding=1)→ReLU→MaxPool2d(2)→Flatten→Linear(784,32)→ReLU→Linear(32,10)。n_params=26,698（metrics.json model.n_params）。conv1の重み(8,1,3,3)+バイアス8、conv2(16,8,3,3)+バイアス16、fc1 784*32+32＝25,120、fc2 32*10+10 の合計。 -->

---

<!-- _class: practice -->

# Notebookで実習 ②

Notebookの<strong>Step 3〜Step 4</strong>（モデル定義・学習8エポック）を実行します。

1. `print(model)` の層構成がスライド32のコードと同じことを確認
2. `Epoch 1/8 … Epoch 8/8` の loss と train正解率（acc）が動いていくのを確認
3. 学習曲線（LossとAccuracyの2枚）の図が出ることを確認

学習は8エポックで数十秒程度です（環境により変わります）。終わったらスライドに戻り、結果を共有します。

---

<!-- _class: compact tight -->

# 復習 — エポックと損失関数 <span class="src">lesson05への接続</span>

| | lesson05（前回） | lesson06（今日） |
| --- | --- | --- |
| エポック | 学習用<strong>全件で1回</strong>更新（batch learning） | 1エポック＝<strong>64枚ずつ157回</strong>更新（mini-batch） |
| 損失関数 | 分類は交差エントロピー | <strong>同じ</strong> `CrossEntropyLoss` |
| エポック数 | 分類<strong>200</strong>（回帰は600） | <strong>8固定</strong>（検証選びなし） |

- <strong>エポック</strong> ＝ 学習データを「1周」使う回数。今日は学習用10,000枚を1周、<strong>64枚ずつ156回＋最後の1回は16枚</strong>、計157回の更新です（10,000÷64＝156.25）
- <strong>損失関数</strong> ＝ 「予測と正解がどれほど離れているか」の1つの score。<strong>小さいほど良い</strong>値です。10クラスをランダム（全クラス等確率）だと交差エントロピーは <strong>ln(10)≈2.30</strong>
- 実行例 `Epoch 1/8, loss=0.5005, acc=0.836`： **loss＝157バッチの平均**、**acc＝全10,000枚の正解率**。1バッチ目は初期重みでloss≈2.30 だが、2バッチ目以降で急下落するため1エポック目の平均は2.30よりずっと低い

<!-- lesson05スライド「エポックとバッチ — 今回は全件で1回」（学習データ全体を使う回数、1エポック＝全件で1回更新=batch learning）・「分類の学習 — 200エポック、検証損失で選ぶ」（検証損失最小はepoch 22＝0.155。回帰は600エポック）への接続。lesson06は mini-batch（DataLoader batch_size=64, shuffle=True。10000/64=156.25→64枚×156回＋最後16枚の157バッチ、metrics.json split.n_train_batches=157）。損失は nn.CrossEntropyLoss、Adam lr=0.01、epochs=8（Notebook Step 4）。ln(10)=2.3026。epoch 1 の loss 0.5005 は 157 バッチの loss.item() の単純平均。outputs（loss・バッチ正解率）は各バッチ optimizer.step() 前のモデルで計算されるので、バッチ1は初期重み（loss≈2.3）、以降は前までの更新が効く。だから1エポック目でも平均は大きく下がる。acc 0.836 は correct/total ＝ エポック中全10,000枚の正解率。表示値は本資料の実行（シード42）の例で、環境により多少変わる（README環境差の項）。 -->

---

<!-- _class: tight -->

# 学習曲線の読み方 <span class="src">lesson05への接続</span>

グラフを見たら、まず<strong>3つ</strong>を確認します。

<div class="flow narrow">
<div class="box"><strong>1. 軸は何か</strong>横軸＝エポック（周）、縦軸＝損失・正解率</div>
<div class="box"><strong>2. 誰の線か</strong>学習用か検証用か。今日は学習用のみ</div>
<div class="box"><strong>3. 何が変わったか</strong>まだ改善中か、横ばいか。変化の速さも見る</div>
</div>

- lesson05は<strong>各グラフに2本</strong>（学習用・検証用）の線があり、<strong>検証損失</strong>が最小の時点（200エポック中 epoch 22）の重みを選びました
- 今日は<strong>検証用がない</strong>ので各グラフに<strong>学習用の線が1本ずつ</strong>、エポック数<strong>8固定</strong>です。この図から<strong>学習が進んでいること</strong>（損失↓・正解率↑）は読めますが、<strong>過学習は判断できません</strong>
- 未知データでの成績は、<strong>この後</strong>モデルが一度も見ていない<strong>テスト</strong>で判断します

<!-- lesson05の分類は検証損失最小 epoch 22（0.155）、最終200エポックは 0.214（slides_05「正解率と損失の推移」「数字で見る — 正解率と損失は別のもの」。lesson05の図は正解率・損失の各パネルに学習用=青・検証用=緑の2本）。lesson06の曲線は学習用のみ（metrics.json training.note: この曲線からは過学習は読み取れない。learning_curve.png は Loss パネル=赤・Accuracy パネル=緑の各1本。色は図ごとに決まっているので、lesson05の「緑＝検証用」を持ち込まないよう口頭で補足するとよい）。lesson06は最後のエポック（8）の重みをそのまま採用し、その後にテストを一度だけ評価する（Notebook Step 4→5）。 -->

---

<!-- _class: figure tight -->

# 学習曲線 — ここでは「学習用」だけ

![h:335](assets/learning_curve.png)

<div class="caption">左が<strong>学習用の損失</strong>（0.50 → 0.05）、右が<strong>学習用の正解率</strong>（0.84 → 0.98）。横軸はエポック（1〜8）。lesson05と違い<strong>検証用の曲線はありません</strong>。Notebookは検証用データを分割しておらず、この曲線は学習用データを測ったものです。</div>

<!-- 値は metrics.json training.train_loss_per_epoch / train_acc_per_epoch（シード42の再実行）。Notebook Step 4.1の図そのもの（学習用のみ）。lesson05では毎エポックの検証値を測り「検証で一番良かった重みを選んだ」が、lesson06は検証用を作らず8エポックで学習を終え、最後にテストを一度評価するだけ。 -->

---

<!-- _class: compact tight -->

# 数字で見る学習曲線（学習用）

| エポック | 学習用 損失 | 学習用 正解率 |
| --- | --- | --- |
| 1 | 0.5005 | 0.836 |
| 2 | 0.1430 | 0.956 |
| 4 | 0.0903 | 0.970 |
| 6 | 0.0563 | 0.980 |
| 8（最後） | 0.0532 | 0.982 |

- 損失は<strong>1エポック目0.50 → 8エポック0.05</strong>へ下がり、正解率は<strong>0.84 → 0.98</strong>へ上昇します
- <strong>1エポック目で既に0.84</strong>。バッチ更新が1エポックで157回あり、1周のうちに何度も更新されるため学習が速く進みます
- <strong>これは学習用の数値です。</strong>未知データで同じように良いかは、次に見る<strong>テスト</strong>で初めて分かります

<!-- 値は metrics.json training.train_loss_per_epoch / train_acc_per_epoch。1エポック＝157バッチの更新（mini-batch、資料pには無いがNotebookの条件）。lesson05スライド「RMSEの数字で見る・検証用で選ぶ」では検証値でエポックを選んだが、lesson06は検証用がなくエポック数は8で固定（Notebook Step 4 の epochs=8）。最終エポックのlossが7→8で 0.042→0.0532 と僅かに上がった区間は、ミニバッチ学習では普通のこと。 -->

---

# 学習ループ — lesson05と同じ4ステップ

```python
for batch_images, batch_labels in train_loader:    # 1エポック＝157バッチ
    optimizer.zero_grad()
    outputs = model(batch_images)                  # 1. 予測（順伝播）
    loss = criterion(outputs, batch_labels)        # 2. 損失
    loss.backward()                                # 3. 勾配（誤差逆伝播）
    optimizer.step()                               # 4. 更新
```

- lesson05と同じ <strong>予測 → 損失 → backward → step</strong>。今回はこれを<strong>バッチ単位</strong>で回します
- `backward()` は全結合層だけでなく<strong>畳み込み層のフィルタにも勾配を伝える</strong>
- 評価時（次スライド）は <code>model.eval()</code> と <code>torch.no_grad()</code> で予測します

<!-- Notebook Step 4 の学習ループ。lesson05スライド「学習の4ステップ」・「学習ループもまったく同じ」の続き。mini-batch learning（資料2で現在最も使われる、lesson05スライド「エポックとバッチ」で触れた）。評価は Step 5 の with torch.no_grad() のループ。 -->

---

<!-- _class: practice -->

# Notebookで実習 ③

Notebookの<strong>Step 5</strong>（評価と誤分類の可視化）を実行します。

1. 表示される `Accuracy` と `誤分類数` を書き取る
2. 誤分類した画像が1枚表示されるので、実際の数字と予測を見る
3. 正解例（追加演習のセル）も1枚表示して見比べる

実行したらスライドに戻り、結果を確認します。

---

# テストの評価

8エポック学習したモデルを、<strong>使っていないテスト用10,000枚</strong>で一度だけ評価します。

<div class="result">
<div class="big">97.3<small>%</small></div>
<div>テスト正解率（<strong>9,726 / 10,000枚</strong>正解）<br><span class="small">誤分類は274枚。1枚あたり0.01ポイント動きます</span></div>
</div>

- `accuracy = (all_preds == all_labels).mean()` の値です
- <strong>検証用がないため、これがこのモデルの成績の評価</strong>になります（テストは選びに使っていません）

<!-- 値は metrics.json test（accuracy 0.973, correct 9726, total 10000, n_misclassified 274）。テストはMNIST公式 t10k。この環境（torch 2.6.0・CPU・シード42）の再実行値はノートブック保存出力（0.973・274）と完全一致。受講者の環境ではtorchのバージョン・OS違いで変わる。 -->

---

<!-- _class: figure tight -->

# どの数字で間違えるか — 混同行列

![h:405](assets/confusion_matrix.png)

<div class="caption">縦が<strong>実際の数字</strong>、横が<strong>モデルの予測</strong>。対角（左上〜右下）が正解。数は枚数、色は<strong>その行に占める割合</strong>。数字<strong>4</strong>の行が最も薄く、982枚中922枚しか正解していません。誤分類274枚のうち<strong>60枚が「実際の4」</strong>で、そのうち<strong>47枚が「9」</strong>です。</div>

<!-- 混同行列は metrics.json test.confusion_matrix（rows=実際の数字, cols=予測）。対角和=9726=正解数。色の濃淡は行内割合（行で割って正規化）。行4（実際の4）: 正解922、4→9が47、4→1が6、4→2が2、4→8が2。行8: 8→5が11、8→9が8、8→0が7、8→3が7。行6: 6→5が16。5との混同（6→5・8→5・9→5など）が目立つ。この図は Notebook 本文には無い補足図（同じ学習済みモデル・同じテスト結果から計算）。 -->

---

<!-- _class: compact tight -->

# クラス別に見る — 4が最も苦手

| 数字 | 正解 / テスト | 再現率(recall) | 主な誤答 |
| --- | --- | --- | --- |
| 0, 1 | 970・1124 / 980・1135 | <strong>0.990</strong> | ほぼ完璧 |
| 3 | 998 / 1010 | 0.988 | 5・8 に各3枚 |
| 5 | 874 / 892 | 0.980 | <strong>3</strong> に11枚 |
| 9 | 979 / 1009 | 0.970 | 3・7 に各6枚 |
| 7 | 998 / 1028 | 0.971 | <strong>2</strong> に12枚 |
| 2 | 1008 / 1032 | 0.977 | <strong>1</strong> に10枚 |
| 6・8 | 919・934 / 958・974 | 0.959 | <strong>5</strong> に16枚・11枚 |
| <strong>4</strong> | <strong>922 / 982</strong> | <strong>0.939</strong> | <strong>9 に47枚</strong> |

- <strong>数字4が最も再現率が低く（0.939）、誤答60枚のうち47枚が「9」</strong>です。4の閉じた三角形が9の丸に似て見える書き方があります
- 6・8 は「5」との混同が目立ちます（6→5が16枚・8→5が11枚）。0・1・3 はほぼ完璧です

<!-- 再現率=metrics.json test.per_class_recall、主な誤答=test.confusions（4→9=47件が最多、6→5=16、7→2=12、5→3=11、8→5=11、2→1=10）。テストはクラス892〜1135枚。この実行の傾向であり、環境違いで変わる。 -->

---

<!-- _class: tight -->

# 正解例と誤分類例を比べる

<div class="threecol">
<div style="text-align:center">
<img src="assets/correct_example.png" style="width:82%"><br>
<span class="pill">正解例</span>
</div>
<div style="text-align:center">
<img src="assets/misclassified_example.png" style="width:82%"><br>
<span class="pill">誤分類の1枚目</span>
</div>
<div>
<strong>見比べるポイント</strong>
<ul style="font-size:23px">
<li>線が薄い・太い・途切れている</li>
<li>他の数字と形が似ている</li>
<li>書き方に個人差がある</li>
<li>28×28でも線の途切れ・閉じ方で判定が変わる</li>
</ul>
</div>
</div>

誤分類画像だけでなく、<strong>正しく分類できた画像とも比べる</strong>のがコツです（Notebook「追加観察」）。モデルの限界は、データの難しさとセットで考えると説明しやすくなります。

<!-- correct_example.png=Notebook 追加演習（正解例の最初の1枚、metrics.json correct_example: test_index=0, true=7 → pred=7）。misclassified_example.png=Notebook Step 5（誤分類の最初の1枚、この実行では true=3 → pred=8、metrics.json test.misclassified_detail[0]）。図の右のポイントは Notebook「追加観察: 正解例と誤分類例を比べる」本文の4項目。 -->

---

<!-- _class: figure -->

# 誤分類ギャラリー（最初の5枚）

![h:250](assets/misclassified_gallery.png)

<div class="caption">この実行で誤分類したテスト画像のうち最初の5枚です（3→8, 4→9, 4→9, 9→8, 4→1）。見ると<strong>確かに紛らわしい</strong>ものが多いですが、丸の閉じ方・線が交差する位置で判定が分かれていることもあります。1枚選び、予測された数字に似て見える部分を探してみてください。</div>

<!-- misclassified_gallery.png は metrics.json test.misclassified_detail の先頭5件: test_index 18(3→8), 115(4→9), 121(4→9), 151(9→8), 160(4→1)。この実行（この環境）の誤分類であり、別の環境・シードでは別の画像になる。提出課題で画像の見方を説明する例。 -->

---

<!-- _class: tight -->

# CNN vs MLP（テーマ5の全結合ネット） <span class="src">Step 5.5・任意</span>

同じ<strong>MNIST・同じ分割・同じAdam（lr=0.01）・同じ損失関数・同じ8エポック</strong>で、ピクセルをそのまま784個入力に渡す全結合ネットワーク（MLP）も学習させました。

| モデル | 構造 | パラメータ数 | テスト正解率 |
| --- | --- | --- | --- |
| <strong>CNN</strong>（今日） | 3×3フィルタ→MaxPool→…→全結合 | 26,698 | <strong>0.973</strong> |
| MLP（おさらい） | 784→16→16→10 の全結合のみ | 13,002 | 0.903 |

- この1回の実行では、CNNが<strong>約7ポイント</strong>上回りました
- MLPの隠れ層は16×2、CNNの全結合部の隠れ層は32です。<strong>パラメータ数とバッチ順は完全には揃っていません</strong>（MLPは初期化前にシードを戻し、初期化時の乱数消費も異なるため）
- CNNは<strong>局所の形＋プーリング</strong>で位置の揺れに強くなる見込みです。シードを0・7に変える演習では、CNNとMLPの初期化シードを同じ値にして再実行します（Notebookの手順を参照）

<!-- Notebook Step 5.5（任意実行）。metrics.json mlp に本実行値（MLP 0.903・誤分類967・13,002個）。生の正解率の差は6.93ポイント（表示値では約7ポイント）。Notebookの保存済み出力に3シード比較の raw results はないため、範囲を主張しない。MLP学習セルだけのシード変更ではCNNは再学習されない。CNNとMLPの初期化シードを揃える場合は、Notebook cell 25の手順どおりStep 0とMLP学習セルの両方を同じ値にしてStep 0からStep 5.5まで再実行する。構造だけでなくバッチ順・隠れ層数も異なることを明示する。 -->

---

<!-- _class: figure tight -->

# CNNが「自分で見つけた」フィルタ

![h:340](assets/learned_filters.png)

<div class="caption">学習後、conv1の8フィルタ（各3×3）とconv2の16フィルタ（入力chを2乗和で1枚に集約）に、実際にどんな<strong>重みの値</strong>が入ったかを描きました。conv1は<strong>白=0・赤=正・青=負</strong>、conv2は2乗和で集約しているため<strong>値は0以上（濃いほど強い）</strong>です。人が設計した値ではなく、<strong>誤差逆伝播で学習された値</strong>です。図の形が明瞭な「線分」に見えるかどうかは、実際の描画を見て判断します。</div>

<!-- learned_filters.png は学習済みモデルの conv1.weight(8,1,3,3) と conv2.weight(16,8,3,3)（入力chでL2集約）を描いた補足図。資料p24「学習により獲得する」の実例。注意: 28×28・8エポック・フィルタ数が少ないため、大きなCNN（資料p25のZeiler & Fergus）のような明瞭なエッジにはならないことがある。スライドでは「こう見えているはず」と断定せず、実際の図を観察する。conv2は入力8chを1枚に集約しているため元の多様さが潰れて見える点に注意。 -->

---

<!-- _class: tight -->

# 1枚の画像を通した特徴マップ

![h:255](assets/activation_maps.png)

<div class="caption">誤分類された1枚の数字をCNNに通し、conv1の<strong>8枚の特徴マップ</strong>（上段・各28×28）とconv2の<strong>16枚の特徴マップ</strong>（下段・各14×14）を描きました。各マスは「その場所がそのフィルタに<strong>どれだけ反応したか</strong>」です。<strong>色はマップごとに独立のスケール</strong>。統計を見ると、<strong>c1-2 はテスト全10,000枚で出力が0</strong>（conv2では16本中5本）＝テストでは一度も使われなかった<strong>死んだフィルタ</strong>です。</div>

<!-- activation_maps.png は誤分類の最初の画像（この実行では test_index 18: true=3→pred=8）を model.features で途中まで通した中間出力を可視化した補足図。conv1+ReLU の8マップ(28×28)と conv2+ReLU の16マップ(14×14)。死んだフィルタの判定は図の色ではなく metrics.json activation_maps.conv1_max_over_test（conv1各フィルタのテスト全画像上の最大活性: [1.78,1.57,0,2.16,1.56,1.62,1.75,1.24], dead_conv1=[2]; conv2は dead_conv2=[0,3,4,6,10]）。ReLU付きフィルタが一度も発火しない状態は初期化と学習の運で起きる。資料p13「特徴マップ」の実例。反応パターンは「この1枚ではどこに反応したか」の定性的な読み物として扱う。 -->

---

<!-- _class: compact tight -->

# 事前学習・転移学習・ファインチューニング

| 言葉 | 意味 |
| --- | --- |
| <strong>事前学習</strong>（pre-training） | あらかじめ<strong>別のデータやタスク</strong>で学習しておく |
| <strong>転移学習</strong>（transfer learning） | 既に学習した<strong>知識を別のタスクに利用</strong>する |
| <strong>ファインチューニング</strong> | 学習済みモデルの<strong>重みを目的のタスクに合わせて調整</strong>する |

- 理由: <strong>画像にはタスクによらない共通の特徴がある</strong>（特に低レベル特徴）。だからあるタスクで得た内部表現は別の関連タスクにも役立つ
- 資料の例: 病変画像だけの<strong>小さなデータセット</strong>では訓練しても精度が出ないかもしれない。<strong>自然画像で事前学習</strong>したネットワークの<strong>分類層だけを再学習</strong>（ファインチューニング）すると精度が向上しうる

<div class="small">本実習は1から学習しますが、実務では事前学習済みモデルの再利用が標準です。lesson06の「フィルタを自分で学習する」（20枚目）が土台にある話です。</div>

<!-- 資料p33の3定義＋p34の転移学習の理屈と病変画像の例（分類層＝青のみ再学習）。 -->

---

<!-- _class: tight -->

# 敵対的攻撃と FGSM

- 学習済みCNNに<strong>誤分類させるための、ごく小さな画像の改変</strong>。人間には知覚できないレベルで十分です
- <strong>FGSM</strong>（Fast Gradient Sign Method）: 各ピクセルを、<strong>損失の勾配の符号</strong>の方向に<strong>固定量 ε だけ</strong>動かす

$$\boldsymbol{x'} = \boldsymbol{x} + \epsilon \,\operatorname{sign}(\nabla_{\boldsymbol{x}} E(\boldsymbol{x}, t))$$

- 資料の例: パンダ 57.7% → <strong>テナガザル 99.3%</strong>。勾配は<strong>学習と同じバックプロパゲーション</strong>で計算できます
- 深刻な点: <strong>特定の学習済みネットワークに対して作られた偽画像は、他のネットワークにも同じく誤出力を与えうる</strong>（転移する）。<strong>線形モデルでも</strong>同じ種の現象が起き、<strong>物理的な物体</strong>（速度制限標識に見えてしまう物）でも可能。<strong>理解と軽減は未解決の研究課題</strong>です

<!-- 資料p36: x'=x+ε sign(∇x E(x,t))、tは真のラベル、Eはxの負の対数尤度など。p37: 重みは固定のまま入力を誤差が大きくなる方向へ微量変化、変更量を小さく保てば人間に検出されない。panda/gibbon例。p38「誤認識問題」: オーバーフィットだけのように見えるが、転移性・線形モデルでも起きる・物理物体・未解決、と明記。補足：勾配は学習では「重み」に対して作るもの。同じbackward()を「入力」に対して使う点がlesson05との接続。 -->

---

<!-- _class: dense -->

# CNNのアイデアと、脳の視覚

- 脳の視覚野は<strong>階層的な多段構成</strong>で、網膜から<strong>2つの経路</strong>が伸びます: 頭頂葉後部へ（<strong>動き・奥行き・空間</strong>）、側頭葉下部へ（<strong>形・色</strong>）
- <strong>単純型細胞</strong>は<strong>ガボールフィルタに似た受容野</strong>（メキシカンハット型）で<strong>線分</strong>を捉えます。<strong>深層NNの下層にもガボールに似たフィルタが形成</strong>されます
- <strong>複雑型細胞</strong>は線分に<strong>横断的</strong>に反応します。<strong>単純型細胞→CNNのフィルタ（畳み込み）</strong>、<strong>複雑型細胞→CNNのプーリング</strong>、への対応が示されます
- <strong>ネオコグニトロン</strong>（福島邦彦, 1980）: Us層（S-cells＝単純型細胞相当）＝<strong>畳み込み層</strong>、Uc層（C-cells＝複雑型細胞相当）＝<strong>プーリング層</strong>。Hubel & Wieselがベース
- <strong>下側頭葉（IT）</strong>でも上位の層で<strong>抽象化</strong>が起こります（単純な図形特徴で表現・カラム構造）

<!-- 資料p39-40「脳の視覚処理」：p40の図（二経路）＝網膜からのP/M経路が視覚野の階層を経て、頭頂葉後部（動き・奥行き・空間）と側頭葉下部（形・色）へ。p41「単純型細胞と複雑型細胞」：メキシカンハット型受容野→線分、ガボール類似、深層NN下層でも確認、CNNのフィルタ／プーリングに対応。p42「Neocognitron(Biol Cybern 1980)」：Us層=S-cells=畳み込み層、Uc層=C-cells=プーリング層。p43「下側頭葉での情報表現(IT)」：単純な図形・カラム構造・上位の抽象化。 -->

---

<!-- _class: compact tight -->

# CNNの歴史

| 年代 | 出来事 |
| --- | --- |
| 1950〜60年代 | <strong>Hubel と Wiesel</strong>: 脳の視覚野における<strong>特徴選択的な細胞</strong>の研究 |
| 1980年 | <strong>Neocognitron</strong>（福島邦彦）: 視覚野の研究を基にした<strong>階層的な画像認識モデル</strong> |
| 1998年 | <strong>LeNet-5</strong>: <strong>誤差逆伝播法で学習するCNN</strong>。<strong>手書き数字</strong>などの認識に利用 |
| 2012年 | <strong>AlexNet</strong>: 大規模画像認識コンテストで高い性能。<strong>深層学習の普及</strong>を促した |

<strong>今日私たちが分類した「28×28の手書き数字」は、LeNet-5と同じ系譜の問題です。</strong>資料で見た「畳み込み＋プーリングの階層」というアイデアが、40年かけてこの精度になっています。

<!-- 資料p44「CNNの歴史」の4項目そのまま。今日の題材とLeNet-5をつなげ、発想の系譜（脳研究→Neocognitron→バックプロップCNN→ディープラーニング）を確認する。 -->

---

# 画像以外にも使える

| 畳み込み | データの例 |
| --- | --- |
| <strong>1次元畳み込み</strong> | 心電図・音声・時系列データ |
| <strong>2次元畳み込み</strong> | 画像・スペクトログラム |
| <strong>3次元畳み込み</strong> | CT・MRI・動画など |

- 畳み込みは「<strong>データの局所的な特徴を捉えるための計算</strong>」です
- だから、<strong>画像でなくても「局所的な構造」を持つデータ</strong>なら適用できます。1次元なら、隣のサンプルとの関係（時間など）を見るフィルタになります

<!-- 資料p45「画像以外にも使える畳み込みニューラルネットワーク」の表＋「畳み込みはデータの局所的な特徴を捉えるための計算／局所的な構造を持つデータであれば画像以外にも適用できる」。lesson03の時系列データ（月次）などとの接続を話題にできる。 -->

---

<!-- _class: figure tight -->

# 発展課題（任意） フィルタ数を変えてみる

![h:230](assets/notebook_filter_sweep.png)

<div class="caption">Notebookの<strong>解答例コードをそのまま実行</strong>した結果（シード42）です。conv1のフィルタ数は16・32・64、conv2はその2倍、全結合の隠れ層は<strong>32固定</strong>です。左のテスト正解率は<strong>0.973・0.971・0.963</strong>、右は学習時間（実行環境により変動）です。パラメータ数は<strong>55,338・119,530・275,562</strong>個です。</div>

<div class="small">この1回の実行では学習時間とパラメータ数が増えました。精度の順序だけから因果関係は断定できません。cell 33の出力には訓練精度がないため、過学習の程度や最適なフィルタ数もこの出力だけでは判断できません。</div>

<!-- notebook_filter_sweep.png はNotebook cell 33の図そのもの。保存済み出力: Filters=16/32/64 → test_acc=0.973/0.971/0.963、学習時間=13.8/25.7/47.6秒、パラメータ=55,338/119,530/275,562。再実行値と学習時間は metrics.json notebook_filter を参照。単一実行の順序16>32>64を「フィルタ数を増やすと精度が下がる」の証拠とはしない。cell 33の出力はテスト正解率・学習時間・パラメータ数のみで、訓練精度は記録していないため、過学習の程度や最適なフィルタ数をこの出力から判断しない。 -->

---

<!-- _class: figure tight -->

# 発展: 別プロトコルの追加スキャン

![h:245](assets/filter_sweep.png)

<div class="caption">前ページのNotebook結果とは<strong>別の追加実験</strong>です。conv1=8・16・32・64、conv2=その2倍、全結合の隠れ層も4×conv1に連動させ、シード42・0・1で実行しました。点が1シード、線が平均と範囲、上の灰色の数字がパラメータ数です。</div>

<div class="small">3シードのテスト正解率は全体で<strong>0.944〜0.975</strong>で、設定ごとの範囲も重なります。パラメータ数は増えますが、「フィルタ数だけ」の効果や精度の優劣は断定できません。</div>

<!-- metrics.json filter_sweep。シード42・0・1、バッチ順は共通ジェネレータseed1234。3シード平均: 8→0.967, 16→0.968, 32→0.961, 64→0.951。範囲: 8=[0.958,0.973], 16=[0.955,0.975], 32=[0.949,0.969], 64=[0.944,0.963]。パラメータ数 26,698→105,866→421,642→1,682,954。全結合を4nfへ連動させる別プロトコルなので、前ページのNotebook結果（全結合32固定）とは直接比較しない。 -->

---

<!-- _class: dense tight -->

# まとめ

<strong>資料のまとめの4点:</strong>

1. <strong>畳み込み層</strong>は画像の<strong>局所的な特徴</strong>を捉える
2. <strong>プーリング層</strong>は特徴の<strong>位置の情報を粗く</strong>する（ズレに強くなる・計算量が減る。引き換えに細部の位置は失う）
3. <strong>層を重ねる</strong>ことで、より<strong>複雑な特徴</strong>を捉える（受容野が広がり、特徴の組み合わせを見る）
4. 画像の識別に有効な特徴を捉える<strong>フィルタを、学習によって獲得</strong>する

<strong>そして今日の実習:</strong> テスト正解率 <strong>0.973（9,726/10,000枚）</strong>。数字<strong>4</strong>の再現率は0.939で、誤答60枚中47枚が9。conv1の1本（c1-2）はテスト全画像で無反応でした。MLPとの差は約7ポイント（バッチ順などは完全統制ではありません）。誤分類画像と混同行列から、モデルの強みと弱みを読みます。

<!-- 資料p46はまとめの区切りページ、p47の4要点（畳み込み層＝局所特徴／プーリング層＝位置情報を粗く／層を重ねる＝複雑な特徴／フィルタを学習で獲得）を可視に再構成し、5番目として本実習の結果（metrics.json test・activation_maps・mlp）を対応させた。表現学習（p31）はまとめのスライド55の「学習によって獲得」に含まれる。 -->

---

<!-- _class: compact dense tight -->

# まとめとレポート「CNNは何の数字と見間違えた？」

1. ノートブックを Step 5 まで実行し、課題のセルで候補画像を並べます。
2. `image_number = ...` の `...` に選んだ候補番号を入れ、画像を1枚表示します。
3. 正解（`true`）と予測（`pred`）を書き、予測された数字に似て見える部分を1文で説明します。

<div class="twocol">
<div>

<strong>提出物：Word レポート1本</strong>
<ul style="font-size:22px">
<li>大学のメール <code>kazuhisa_fujita@komatsu-u.ac.jp</code> 宛て</li>
<li>氏名・提出日・使用データ</li>
<li>自分で表示した図1枚と考察</li>
<li>「候補画像を並べる」「選んだ画像を1枚表示する」の2コードセルを付録に各1回</li>
</ul>

</div>
<div>

<strong>振り返り</strong>
<ul style="font-size:22px">
<li>CNNが画像に向いている理由</li>
<li>誤分類の原因</li>
<li>lesson05との違い</li>
<li>MLP比較の差・再現性・構造の違い</li>
</ul>

</div>
</div>

<div class="small">フィルタ数の比較は任意です。次回は、ラベルのないデータからまとまりを見つけるクラスタリングを学びます。</div>

<!-- Notebook cell 26〜31の振り返り質問・提出課題・レポートテンプレートに対応。提出先・付録の2コードセルまで明記。フィルタ数の比較は任意。クラスタリング（教師なし）への接続と発表会への道筋を示す（3枚目のコースマップの回収）。 -->
