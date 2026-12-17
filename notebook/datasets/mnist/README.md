# MNIST（手書き数字）— lesson06 の代替データセット

手書き数字 0〜9 の画像データセット。28×28 グレースケール。学習用 60,000 枚・テスト用 10,000 枚。本ディレクトリの 4 ファイルは IDX 形式（gzip 圧縮）の配布ファイルそのものです。`lesson06` の Step 1 で `dataset_name = 'mnist'` にすると使えます。

## 出典

- 原典: Yann LeCun, Corinna Cortes, Christopher J.C. Burges, *The MNIST database of handwritten digits*（公式ページ http://yann.lecun.com/exdb/mnist/ 、2026-12 時点で 404 を返す状態）
- 本ディレクトリのファイルは、PyTorch プロジェクトが運用する公式配布ミラーから取得したコピーです: `https://ossci-datasets.s3.amazonaws.com/mnist/`

## ライセンスに関する注記

- MNIST 自体には明示的なライセンス表記がありません。原データは米国国立標準技術研究所（NIST）の Special Database 3・4 で構成されており、これらは米国政府刊行物として公共パブリックドメインと見なされることが一般的です。PyTorch・TensorFlow・Kaggle などが長年再配布を行っており、実務上のリスクは小さいと判断しています。
- 本リポジトリでは非商用の教育目的で使用し、上記出典情報をここに記録します。

## ファイルと MD5（2026-12-18 に torchvision が公式に指定するチェックサムと一致を確認済み）

| ファイル | MD5 |
|---|---|
| train-images-idx3-ubyte.gz | `f68b3c2dcbeaaa9fbdd348bbdeb94873` |
| train-labels-idx1-ubyte.gz | `d53e105ee54ea40749a09fcbcd1e9432` |
| t10k-images-idx3-ubyte.gz | `9fb629c4189551a2d022fa330f9573f3` |
| t10k-labels-idx1-ubyte.gz | `ec29112dd5afa0611ce80d1b7f02629c` |
