# KMNIST（Kuzushiji-MNIST）— lesson06 で使用

くずし字（日本語の草書かな）の手書き画像データセット。28×28 グレースケール。学習用 60,000 枚・テスト用 10,000 枚。クラス番号 0〜9 は **お・き・す・つ・な・は・ま・や・れ・を** に対応します（公式の `kmnist_classmap.csv` と同じ対応です）。本ディレクトリの 4 ファイルは IDX 形式（gzip 圧縮）の公式配布ファイルそのものです。

## 出典・ライセンス

- 出典: Kuzushiji-MNIST (KMNIST)、山田ほか（後藤孝研）が作成した「くずし字認識用データセット」。公開ページ [https://github.com/rois-codh/kmnist](https://github.com/rois-codh/kmnist)、[http://codh.rois.ac.jp/kmnist/](http://codh.rois.ac.jp/kmnist/)
- 収録元の文献: 黒木悌治蔵・横山政美編『くずし字集篇 前編・後編』（太陽書道研究所, 1970）
- 配布 URL（本ディレクトリのファイルはこのコピー）: `http://codh.rois.ac.jp/kmnist/dataset/kmnist/`
- **ライセンス: CC BY-NC-SA 4.0**（[https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja)）
  - 非商用の利用（本学の授業・レポートを含む）は可。再配布する場合は原典のクレジット表示と同一ライセンスでの共有が必要です。レポートやスライドでこのデータに触れるときは「KMNIST（Kuzushiji-MNIST） https://github.com/rois-codh/kmnist 」の一文を添えてください。

## ファイルと MD5（2026-12-18 に公式公表値と一致を確認済み）

| ファイル | MD5 |
|---|---|
| train-images-idx3-ubyte.gz | `bdb82020997e1d708af4cf47b453dcf7` |
| train-labels-idx1-ubyte.gz | `e144d726b3acfaa3e44228e80efcd344` |
| t10k-images-idx3-ubyte.gz | `5c965bf0a639b31b8f53240b1b52f4d7` |
| t10k-labels-idx1-ubyte.gz | `7320c461ea6c1c855c0b718fb2a4b134` |
