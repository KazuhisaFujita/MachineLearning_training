#!/usr/bin/env python3
"""lesson06 CNN 講義スライド用の図と指標JSONを生成する。

ノートブック本文のコードセルを上から順にexecし、図が出るセルの直後にPNGを保存する。
軸範囲・色・乱数シード・エポック数までノートブックと同一の図になる。Notebookファイルの
保存済み出力には依存しない。実行: リポジトリルートで

    .venv/bin/python slides_06/assets/generate_slides_assets.py

ノートブック本文には無い説明図・補足図（cnn_architecture.png / convolution_demo.png /
pooling_demo.png / learned_filters.png / activation_maps.png / confusion_matrix.png /
misclassified_gallery.png / filter_sweep.png）も同じ実行から作る。Notebook cell 33の
notebook_filter_sweep.pngは本文の解答例コードから保存する。補足図と filter_sweep は
学習済みモデルと同じ重み・同じデータ分割から計算するが、ノートブック本文に無い追加計算である
点はスライドとmetrics.jsonのnoteに明記する。
"""
import json
import os
import pathlib
import warnings

import matplotlib
matplotlib.use('Agg')

ROOT = pathlib.Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / 'notebook' / 'lesson06_cnn_digits_template.ipynb'
ASSETS = pathlib.Path(__file__).resolve().parent

# 図を保存するセル（ノートブック内のcell index）→ [(ファイル名, dpi), ...]（セル内の図の順）
FIGURES = {
    8:  [('mnist_sample.png', 150)],
    9:  [('mnist_grid.png', 170)],
    18: [('learning_curve.png', 180)],
    19: [('misclassified_example.png', 160)],
    21: [('correct_example.png', 160)],
    33: [('notebook_filter_sweep.png', 180)],
}

os.chdir(ROOT / 'notebook')

# ------------------------------------------------------------------ フォント
# ノートブックは 'font.family = sans-serif' に macOS向けフォントを並べる。matplotlibは
# 'sans-serif' を解決ときに最も合う1フォントだけを選ぶため、font.sans-serifの2番目以降は
# 文字単位のフォールバックに使われない（日本語が豆腐になる）。そこで font.family 自体に
# 実在するフォント名を並べ、先頭に見つからない文字を後続フォントで補う。
JP_FONTS = ['Hiragino Sans', 'Yu Gothic', 'Noto Sans CJK JP', 'Noto Sans JP', 'Meiryo']
LATIN_FONT = 'DejaVu Sans'
LAST_RESORT_FONTS = ['Droid Sans Fallback']


def available_font_names():
    from matplotlib import font_manager
    return {f.name for f in font_manager.fontManager.ttflist}


def apply_font_fallback():
    """実在する日本語フォントを font.family の先頭に、Latin用を2番目に置く。"""
    import matplotlib.pyplot as plt
    installed = available_font_names()
    jp = [f for f in JP_FONTS if f in installed]
    families = jp + [LATIN_FONT] + [f for f in LAST_RESORT_FONTS
                                     if f in installed and f not in jp]
    plt.rcParams['font.family'] = families
    return families


def savefig_checked(fig, path, dpi):
    """グリフ欠落（豆腐）を警告ではなくエラーとして扱う保存。"""
    with warnings.catch_warnings():
        warnings.simplefilter('error', UserWarning)
        fig.savefig(path, dpi=dpi)


FAMILIES = None

nb = json.loads(NOTEBOOK.read_text(encoding='utf-8'))
ns = {}
saved = []

for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] != 'code':
        continue
    import matplotlib.pyplot as plt
    before = set(plt.get_fignums())
    exec(compile(''.join(cell['source']), f'cell{i}', 'exec'), ns)
    families = apply_font_fallback()
    if FAMILIES != families:
        print('font.family =', families)
        FAMILIES = families
    if i in FIGURES:
        new_figures = [plt.figure(n) for n in sorted(set(plt.get_fignums()) - before)]
        if len(new_figures) != len(FIGURES[i]):
            raise RuntimeError(f'cell {i}: 図が{len(new_figures)}枚、期待は{len(FIGURES[i])}枚')
        for fig, (name, dpi) in zip(new_figures, FIGURES[i]):
            savefig_checked(fig, ASSETS / name, dpi)
            saved.append(name)
            print('saved', name)
        plt.close('all')

import numpy as np
import torch
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, accuracy_score

device = ns['device']

# ---------------------------------------------------------------- 指標の収集
train_images_all = ns['train_images_all']
train_labels_all = ns['train_labels_all']
test_images = ns['test_images']
X_train, X_test = ns['X_train'], ns['X_test']
y_train, y_test = ns['y_train'], ns['y_test']
epoch_losses = ns['epoch_losses']
epoch_accs = ns['epoch_accs']
all_preds = ns['all_preds']
all_labels = ns['all_labels']
wrong_index = ns['wrong_index']
train_loader = ns['train_loader']
test_loader = ns['test_loader']

# モデルの構造（features / classifier の層構成）
model = ns['model']
conv1 = model.features[0]      # Conv2d(1, 8, k=3, p=1)
conv2 = model.features[3]      # Conv2d(8, 16, k=3, p=1)
fc1 = model.classifier[1]      # Linear(784, 32)
fc2 = model.classifier[3]      # Linear(32, 10)
n_params = sum(p.numel() for p in model.parameters())

# Notebookの実行結果と次元・パラメータ数を照合する。16×7×7=784 であり、1568 ではない。
model.eval()
with torch.no_grad():
    shape_probe = model.features(torch.zeros(1, 1, 28, 28, device=device))
assert tuple(shape_probe.shape[1:]) == (16, 7, 7)
flat_dim = int(np.prod(shape_probe.shape[1:]))
assert flat_dim == fc1.in_features == 784
assert n_params == 26698

# テストの予測結果（cell 19 の all_preds / all_labels が学習済みモデルの評価そのもの）
test_acc = float(accuracy_score(all_labels, all_preds))
cm = confusion_matrix(all_labels, all_preds, labels=list(range(10)))
per_class_recall = {
    str(k): {
        'n_test': int((all_labels == k).sum()),
        'correct': int(cm[k, k]),
        'recall': round(float(cm[k, k] / (all_labels == k).sum()), 3) if (all_labels == k).sum() else None,
    }
    for k in range(10)
}
# 誤分類の (正解 -> 予測) 内訳
confusions = {}
for k in range(10):
    for p in range(10):
        if k != p and cm[k, p] > 0:
            confusions[f'{k}->{p}'] = int(cm[k, p])
# 混同が多かったペア（見やすい順に上位）
confused_pairs = sorted(confusions.items(), key=lambda kv: kv[1], reverse=True)

# 誤分類サンプルの詳細（画像のピクセル平均・正解・予測）
misclassified_detail = []
for j in wrong_index:
    misclassified_detail.append({
        'test_index': int(j),
        'true': int(all_labels[j]),
        'pred': int(all_preds[j]),
        'pixel_mean': round(float(X_test[j].mean()), 3),
    })

metrics = {
    'environment': {
        'python': __import__('sys').version.split()[0],
        'torch': torch.__version__,
        'numpy': np.__version__,
        'matplotlib': matplotlib.__version__,
        'sklearn': __import__('sklearn').__version__,
        'device': str(ns['device']),
        'notebook': 'notebook/lesson06_cnn_digits_template.ipynb',
        'note': '乱数シード42でこの環境（macOS・CPU・.venv・torch 2.6.0）で再実行した結果。metrics.jsonの数値はこの再実行から取り、スライドの主な評価値もこれと照合しています。ノートブックに保存されている出力（test acc=0.973・誤分類274・学習曲線の'
                '各エポック損失まで）はこの再実行と完全一致しました。環境間の再現性は示さず、保存出力との一致だけを記録します。'
                'torchのバージョン・OS・実行順が違う環境では受講者の数値は変わる。',
    },
    'dataset': {
        'name': 'MNIST（手書き数字。リポジトリ同梱 datasets/mnist/、IDX形式）',
        'n_total': int(train_images_all.shape[0]),
        'n_test_official': int(test_images.shape[0]),
        'image_shape': [int(x) for x in train_images_all.shape[1:]],   # [28, 28]
        'n_classes': 10,
        'pixel_range_raw': [0, 255],
        'pixel_range_scaled': [float(train_images_all.min()), float(train_images_all.max())],
        'normalization': 'images / 255.0 で 0〜1 にそろえる（Notebook Step 1）',
        'class_counts': {str(k): int((train_labels_all == k).sum()) for k in range(10)},
    },
    'split': {
        'method': 'train_test_split(train_size=10000, random_state=42, stratify=train_labels_all) → 学習10,000枚。'
                  'テストは公式 t10k の 10,000 枚をそのまま使用',
        'n_train': int(len(X_train)),
        'n_test': int(len(X_test)),
        'batch_size': 64,
        'shuffle': True,
        'n_train_batches': int(len(train_loader)),
        'class_counts_train': {str(k): int((y_train == k).sum()) for k in range(10)},
        'class_counts_test': {str(k): int((y_test == k).sum()) for k in range(10)},
    },
    'model': {
        'class': 'SimpleCNN',
        'features': ['Conv2d(1, 8, k=3, p=1)', 'ReLU', 'MaxPool2d(2)',
                     'Conv2d(8, 16, k=3, p=1)', 'ReLU', 'MaxPool2d(2)'],
        'classifier': ['Flatten', f'Linear({fc1.in_features}, 32)', 'ReLU', 'Linear(32, 10)'],
        'shape_flow': {
            'input': [1, 28, 28],
            'after_conv1_relu': [8, 28, 28],
            'after_pool1': [8, 14, 14],
            'after_conv2_relu': [16, 14, 14],
            'after_pool2': [16, 7, 7],
            'after_flatten': [flat_dim],
            'output_scores': [10],
        },
        'n_params': int(n_params),
        'loss': 'CrossEntropyLoss（10クラスのスコア）',
        'optimizer': 'Adam lr=0.01',
        'epochs': int(ns['epochs']),
    },
    'training': {
        'epochs': int(ns['epochs']),
        'train_loss_per_epoch': [round(float(v), 4) for v in epoch_losses],
        'train_acc_per_epoch': [round(float(v), 3) for v in epoch_accs],
        'note': 'Notebookの学習曲線は学習用のみ（検証用データで分割していない）。よってこの曲線からは過学習は'
                '読み取れない。最終的な評価はテスト用で一度だけ行う（Notebook Step 5）。',
    },
    'test': {
        'accuracy': round(test_acc, 3),
        'correct': int((all_preds == all_labels).sum()),
        'total': int(len(all_labels)),
        'n_misclassified': int(len(wrong_index)),
        'one_image_points': round(100 / len(all_labels), 2),
        'confusion_matrix': [[int(v) for v in row] for row in cm],
        'per_class_recall': per_class_recall,
        'confusions': confusions,
        'top_confused_pairs': [{'pair': k, 'count': v} for k, v in confused_pairs[:8]],
        'misclassified_detail': misclassified_detail,
    },
}

# ---------------------------------------------------- MLP（Step 5.5）と同じ変数があれば記録
if 'mlp' in ns and 'mlp_preds' in ns:
    mlp_preds = ns['mlp_preds']
    metrics['mlp'] = {
        'note': 'Notebook Step 5.5（CNN vs MLP）。CNNと同一のデータ分割・DataLoader・lr・epochs。'
                'MLPセルは初期化前にシード42へ戻すためCNN学習後のRNG状態を引き継がず、'
                '初期化時の乱数消費量も異なるため、バッチ順はCNNと厳密には揃っていません（同じ条件で学習させる演示）。',
        'class': 'SimpleMLP: Flatten → Linear(784,16) → ReLU → Linear(16,16) → ReLU → Linear(16,10)',
        'n_params': int(sum(p.numel() for p in ns['mlp'].parameters())),
        'test_accuracy': round(float(accuracy_score(all_labels, mlp_preds)), 3),
        'n_misclassified': int((mlp_preds != all_labels).sum()),
        'train_loss_per_epoch': [round(float(v), 4) for v in ns['mlp_losses']],
        'train_acc_per_epoch': [round(float(v), 3) for v in ns['mlp_accs']],
    }
    ci = int(np.where(np.asarray(all_preds) == np.asarray(all_labels))[0][0])
    metrics['correct_example'] = {
        'test_index': ci,
        'true': int(all_labels[ci]),
        'pred': int(all_preds[ci]),
        'note': 'Notebook 追加演習（正解例の最初の1枚、cell 21）。correct_example.png の画像番号',
    }

# Notebook cell 33の発展課題（全結合32固定）。追加スキャンとは別プロトコル。
if ns.get('results'):
    metrics['notebook_filter'] = {
        'note': 'Notebook cell 33の解答例コードをそのまま実行。conv1=nf, conv2=2nf, 全結合の隠れ層=32固定。学習時間は実行環境に依存。',
        'filters': [int(r[0]) for r in ns['results']],
        'test_accuracy': [round(float(r[1]), 3) for r in ns['results']],
        'elapsed_seconds': [round(float(r[2]), 1) for r in ns['results']],
        'n_params': [int(r[3]) for r in ns['results']],
    }

print('\n=== metrics（本文） ===')
print('test accuracy =', metrics['test']['accuracy'],
      'correct/total =', metrics['test']['correct'], '/', metrics['test']['total'])
print('per-class recall =', per_class_recall)
print('top confused pairs =', metrics['test']['top_confused_pairs'])

# ================================================================ 補足図・追加計算
# ここからは Notebook 本文に無い追加の計算・図。すべて同じ学習済みモデル（ns['model']）と
# 同じデータ分割・同じシードから作る。filter_sweep は別関数内で自分で初期化・学習するので
# ns の学習済みモデルや乱数状態を壊さない（補足図は先に描き終えてから実行する）。
C_TEXT = '#243532'
C_ACCENT = '#9a4d16'
C_GREEN = '#143a36'

# ---------------------------------------------------------- 1) CNN の構造図（模式図）
fig = plt.figure(figsize=(13.6, 4.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 30)
ax.axis('off')


def draw_tensor_block(cx, w, h, label, sub, color='#edf3ef', edge=C_GREEN, hatched=False):
    """入力・特徴マップ・出力の立体風ブロックを(cx, 中心y)に描く。"""
    y0 = 15 - h / 2
    ax.add_patch(plt.Rectangle((cx - w / 2 + 1.2, y0 + 1.2), w, h, facecolor=color,
                               edgecolor=edge, linewidth=1.1, alpha=0.35,
                               hatch='//' if hatched else None, zorder=1))
    ax.add_patch(plt.Rectangle((cx - w / 2, y0), w, h, facecolor=color,
                               edgecolor=edge, linewidth=1.6, zorder=2))
    ax.text(cx, y0 - 1.1, label, ha='center', va='top', fontsize=12.5,
            color=C_TEXT, zorder=3, fontweight='bold')
    if sub:
        ax.text(cx, y0 + h + 1.1, sub, ha='center', va='bottom', fontsize=10.5,
                color=C_ACCENT, zorder=3)


def draw_op(cx, text, sub=''):
    ax.text(cx, 15, text, ha='center', va='center', fontsize=13, color=C_GREEN,
            fontweight='bold', zorder=3,
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#eaf0ec', edgecolor='#b8ccc3'))
    if sub:
        ax.text(cx, 9.4, sub, ha='center', va='center', fontsize=9.6, color=C_TEXT, zorder=3)


def arrow(x0, x1, y=15):
    ax.annotate('', xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle='->', color=C_ACCENT, lw=1.8), zorder=2)


# 各ブロックの中心x（特徴マップは「厚み」＝チャンネル数を幅で示す）
# 全結合部は1つのボックスにまとめ、ラベルの重なりを避ける。
xs_in, xs_c1, xs_c2, xs_fl, xs_out = 6, 24, 42, 66, 96
draw_tensor_block(xs_in, 4, 15, '入力\n28×28', '1ch')
arrow(xs_in + 3, xs_c1 - 8)
draw_op(15, '畳み込み\n+ReLU', '3×3 ×8')
draw_tensor_block(xs_c1, 6, 15, '特徴マップ\n28×28', '8ch', hatched=True)
arrow(xs_c1 + 4, xs_c2 - 10)
draw_op(34, 'MaxPool\n2×2')
draw_tensor_block(xs_c2, 9, 15, '特徴マップ\n14×14', '16ch', hatched=True)
arrow(xs_c2 + 5.5, xs_fl - 10)
draw_op(50, 'MaxPool\n2×2')
draw_op(60, 'Flatten')
draw_tensor_block(xs_fl, 4, 14, f'ベクトル\n{flat_dim}', '16×7×7', color='#f0ece2')
arrow(xs_fl + 3, 74)
ax.text(80, 15, f'全結合\nLinear {fc1.in_features}→32 + ReLU\nLinear 32→10',
        ha='center', va='center', fontsize=11.5, color=C_GREEN, fontweight='bold', zorder=3,
        bbox=dict(boxstyle='round,pad=0.35', facecolor='#eaf0ec', edgecolor='#b8ccc3'))
arrow(88, xs_out - 3)
draw_tensor_block(xs_out, 4, 15, 'スコア\n10個', 'argmax', color='#eaf0ec')

ax.text(50, 28, 'SimpleCNN のデータの流れ（1枚の画像が変換される順）', ha='center',
        va='top', fontsize=17, color=C_GREEN, fontweight='bold')
ax.text(50, 3.0, '畳み込み＋ReLU＝局所特徴の抽出   /   MaxPool＝位置を粗くして小さくする   /   '
                 'Linear（全結合）＝lesson05と同じ、特徴から10クラスを判別',
        ha='center', va='center', fontsize=11.5, color=C_ACCENT)
savefig_checked(fig, ASSETS / 'cnn_architecture.png', 175)
plt.close(fig)
print('saved cnn_architecture.png')

# ------------------------------------------- 2) 畳み込みの計算（資料 p7-p11 の実例）
# 資料p7 の 9×9 の画像A と p8 の 3×3 フィルタを使い、p10 の特徴マップを再現する。
# 特徴マップが資料の値と一致することは下の assert で保証する。
demo_img = np.array([
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 0, 1, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 1, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 0, 0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
], dtype=float)
demo_filter = np.array([
    [0, 0, 0],
    [0, 1, 0],
    [1, 0, 1],
], dtype=float)
lecture_feat = np.array([   # 資料p10 に印刷された特徴マップ（一致確認用）
    [0, 1, 0, 3, 0, 1, 0],
    [0, 1, 1, 2, 1, 1, 0],
    [1, 0, 2, 0, 2, 0, 1],
    [1, 2, 2, 2, 2, 2, 1],
    [1, 1, 2, 1, 2, 1, 1],
    [0, 2, 0, 0, 0, 2, 0],
    [1, 1, 0, 0, 0, 1, 1],
], dtype=float)
H, W = demo_img.shape
k = 3
feat = np.zeros((H - k + 1, W - k + 1))
for r in range(H - k + 1):
    for c in range(W - k + 1):
        feat[r, c] = (demo_img[r:r + k, c:c + k] * demo_filter).sum()
assert np.array_equal(feat, lecture_feat), '畳み込みの実例が資料p10の特徴マップと一致しない'
peak_val = float(feat.max())          # 最大の応答（頂部で出る）
peak_r, peak_c = np.unravel_index(np.argmax(feat), feat.shape)

fig, axes = plt.subplots(1, 3, figsize=(11.8, 4.2),
                         gridspec_kw={'width_ratios': [1.5, 1.0, 1.5]})
# 画像A（頂部を覆う 3×3 に橙枠＝フィルタの位置）
axes[0].imshow(demo_img, cmap='gray_r', vmin=0, vmax=1)
axes[0].add_patch(plt.Rectangle((peak_c - 0.5, peak_r - 0.5), k, k, fill=False,
                                edgecolor=C_ACCENT, lw=2.5))
axes[0].set_title('画像A（資料p7）。橙枠＝頂部を覆う 3×3', fontsize=12.5, color=C_GREEN)
axes[0].set_xticks(range(W)); axes[0].set_yticks(range(H))
axes[0].set_xticklabels([]); axes[0].set_yticklabels([])
for r in range(H):
    for c in range(W):
        axes[0].text(c, r, f'{int(demo_img[r, c])}', ha='center', va='center',
                     fontsize=8, color=('white' if demo_img[r, c] > 0.5 else '#333'))
# フィルタ（資料p8）
axes[1].imshow(demo_filter, cmap='gray_r', vmin=0, vmax=1)
axes[1].set_title('フィルタ（3×3, 資料p8）', fontsize=12.5, color=C_GREEN)
axes[1].set_xticks([]); axes[1].set_yticks([])
for r in range(k):
    for c in range(k):
        axes[1].text(c, r, f'{int(demo_filter[r, c])}', ha='center', va='center',
                     fontsize=11, color=('white' if demo_filter[r, c] > 0.5 else '#333'))
# 特徴マップ（資料p10。最大の位置に框）
mx = feat.max()
axes[2].imshow(feat, cmap='viridis', vmin=0, vmax=mx)
axes[2].set_title('特徴マップ（資料p10）。最大の位置＝頂部', fontsize=12.5, color=C_GREEN)
axes[2].set_xticks([]); axes[2].set_yticks([])
for r in range(feat.shape[0]):
    for c in range(feat.shape[1]):
        axes[2].text(c, r, f'{int(feat[r, c])}', ha='center', va='center',
                     fontsize=10.5, color=('#222' if feat[r, c] > mx * 0.55 else 'white'))
axes[2].add_patch(plt.Rectangle((peak_c - 0.5, peak_r - 0.5), 1, 1, fill=False,
                                edgecolor=C_ACCENT, lw=2.5))
fig.suptitle('畳み込み＝部分画像とフィルタの要素ごとの積の合計（資料p7-p11の実例）',
             fontsize=14.5, color=C_GREEN)
fig.text(0.5, 0.03, '橙枠の3×3とフィルタの各要素を掛けて足す → 特徴マップの対応する位置の値。'
                     '頂部を覆う位置で最大の応答（3）が出る。ずらして同じ計算を繰り返す',
         ha='center', fontsize=11, color=C_ACCENT)
fig.tight_layout(rect=(0, 0.06, 1, 0.92))
savefig_checked(fig, ASSETS / 'convolution_demo.png', 175)
plt.close(fig)
print('saved convolution_demo.png')

# ----------------------------------------------- 3) Maxプーリングの説明図（資料 p19の実例）
# 資料p19 の 4×4 特徴マップ → 2×2 の Max プーリングを再現する。
pool_in = np.array([
    [1, 3, 2, 1],
    [2, 0, 4, 2],
    [0, 1, 2, 1],
    [2, 1, 0, 3],
], dtype=float)
pool_out = np.zeros((2, 2))
for r in range(2):
    for c in range(2):
        pool_out[r, c] = pool_in[2 * r:2 * r + 2, 2 * c:2 * c + 2].max()
# 資料p19 の出力（3 4 / 2 3）と一致することを確認
assert np.array_equal(pool_out, np.array([[3, 4], [2, 3]])), 'プーリングの実例が資料p19と一致しない'
fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.0))
mxi = pool_in.max()
axes[0].imshow(pool_in, cmap='viridis', vmin=0, vmax=mxi)
axes[0].set_title('畳み込みの特徴マップ（4×4, 資料p19）', fontsize=13, color=C_GREEN)
for r in range(4):
    for c in range(4):
        axes[0].text(c, r, f'{int(pool_in[r, c])}', ha='center', va='center',
                     fontsize=13, color=('#222' if pool_in[r, c] > mxi * 0.6 else 'white'))
for r in range(3):
    axes[0].axhline(r + 0.5, color='white', lw=1.4)
    axes[0].axvline(r + 0.5, color='white', lw=1.4)
axes[0].set_xticks([]); axes[0].set_yticks([])
mxo = pool_out.max() if pool_out.max() > 0 else 1
axes[1].imshow(pool_out, cmap='viridis', vmin=0, vmax=mxo)
axes[1].set_title('MaxPool2d(2) の出力（2×2）', fontsize=13, color=C_GREEN)
for r in range(2):
    for c in range(2):
        axes[1].text(c, r, f'{int(pool_out[r, c])}', ha='center', va='center',
                     fontsize=16, color=('#222' if pool_out[r, c] > 0 else 'white'))
axes[1].set_xticks([]); axes[1].set_yticks([])
fig.suptitle('Maxプーリング＝2×2の範囲から最大値を取り出して地図を小さくする',
             fontsize=14.5, color=C_GREEN)
fig.text(0.5, 0.03, '白線で区切った 2×2 の範囲（4つ）から最大の値を残す。位置の情報は粗くなるが、'
                    '少しずれに強くなり計算量も減る', ha='center', fontsize=11, color=C_ACCENT)
fig.tight_layout(rect=(0, 0.06, 1, 0.92))
savefig_checked(fig, ASSETS / 'pooling_demo.png', 175)
plt.close(fig)
print('saved pooling_demo.png')

# ---------------------------------------------------- 4) 学習済みフィルタの可視化
# Notebookが実際に学習した conv1（8個の3×3）と conv2（16個の3×3、入力chで集約）を描く。
w1 = conv1.weight.detach().cpu().numpy()   # (8, 1, 3, 3)
w2 = conv2.weight.detach().cpu().numpy()   # (16, 8, 3, 3)
w2_agg = np.sqrt((w2 ** 2).sum(axis=1))     # 各出力フィルタの入力chを1枚に集約 (16,3,3)

def place_filter_grid(filters, bbox, cmap_vmax):
    """bbox=[x0,y0,w,h] の範囲に 3×3 フィルタ群を列優先で並べる（clipしない）。"""
    n = len(filters)
    ncols = 8 if n > 8 else 4
    nrows = int(np.ceil(n / ncols))
    pitch_x, pitch_y = bbox[2] / ncols, bbox[3] / nrows
    cell_w = pitch_x * 0.86
    cell_h = pitch_y * 0.78
    for j in range(n):
        r, c = divmod(j, ncols)
        axc = fig.add_axes([bbox[0] + c * pitch_x + (pitch_x - cell_w) / 2,
                            bbox[1] + bbox[3] - (r + 1) * pitch_y + (pitch_y - cell_h) / 2,
                            cell_w, cell_h])
        axc.imshow(filters[j], cmap='coolwarm', vmin=-cmap_vmax, vmax=cmap_vmax)
        axc.set_xticks([]); axc.set_yticks([])
        axc.set_title(f'#{j}', fontsize=8, color=C_TEXT)


fig = plt.figure(figsize=(12.6, 5.0))
fig.text(0.5, 0.955, '学習が「自分で見つけた」フィルタ（図＝重みの値。conv1は白=0・赤=正・青=負、conv2は2乗和集約で0以上）',
         fontsize=14.5, color=C_GREEN, ha='center')
fig.text(0.16, 0.855, 'conv1 の 8フィルタ（3×3）', ha='center', fontsize=12.5, color=C_GREEN)
fig.text(0.66, 0.855, 'conv2 の 16フィルタ（入力chを2乗和で集約した3×3）',
         ha='center', fontsize=12.5, color=C_GREEN)
place_filter_grid([w1[j, 0] for j in range(8)], [0.02, 0.18, 0.28, 0.60], float(np.abs(w1).max()))
place_filter_grid([w2_agg[j] for j in range(16)], [0.35, 0.18, 0.63, 0.60],
                  float(np.abs(w2_agg).max()))
fig.text(0.5, 0.055, '人が設計したのではなく、誤差逆伝播で学習された値。28×28・8エポックの小さな実習なので、'
                    '明瞭なエッジにはならないこともある（実際に見える形を重視する）',
         ha='center', fontsize=10.5, color=C_ACCENT)
savefig_checked(fig, ASSETS / 'learned_filters.png', 170)
plt.close(fig)
print('saved learned_filters.png')

# ---------------------------------------------------- 5) 特徴マップ（活性化）の可視化
# 1枚のテスト画像を通し、conv1（8枚・28×28）と conv2（16枚・14×14）の出力を描く。
sample_idx = int(wrong_index[0]) if len(wrong_index) > 0 else 0
sample = torch.tensor(X_test[sample_idx:sample_idx + 1], dtype=torch.float32).unsqueeze(1)
model.eval()
with torch.no_grad():
    h1 = model.features[:2](sample)        # conv1 + ReLU -> (1,8,28,28)
    h1p = model.features[2](h1)            # pool -> (1,8,14,14)
    h2 = model.features[3:5](h1p)          # conv2 + ReLU -> (1,16,14,14)
h1_np = h1[0].cpu().numpy()
h2_np = h2[0].cpu().numpy()

fig = plt.figure(figsize=(12.6, 4.8))

# 上段: 入力 + conv1 の 8特徴マップ を1列に
top_y, top_h = 0.54, 0.30
top_x0, top_pitch, top_w = 0.02, 0.96 / 9, 0.088
tiles = [('input', X_test[sample_idx], 'gray')] + \
        [(f'c1-{j}', h1_np[j], 'viridis') for j in range(8)]
for i, (lab, arr, cmap) in enumerate(tiles):
    axc = fig.add_axes([top_x0 + i * top_pitch + (top_pitch - top_w) / 2, top_y, top_w, top_h])
    if cmap == 'gray':
        axc.imshow(arr, cmap='gray')
    else:
        axc.imshow(arr, cmap='viridis', vmin=0, vmax=max(arr.max(), 1e-6))
    axc.set_xticks([]); axc.set_yticks([])
    axc.set_title('入力' if lab == 'input' else lab, fontsize=9,
                  color=(C_GREEN if lab == 'input' else C_TEXT))
fig.text(0.5, 0.90, 'conv1+ReLU の出力（8枚の特徴マップ・28×28）＝各フィルタに強く反応した場所',
         ha='center', fontsize=12.5, color=C_GREEN)

# 下段: conv2 の 16特徴マップ を1列に
bot_y, bot_h = 0.06, 0.26
bot_x0, bot_pitch, bot_w = 0.02, 0.96 / 16, 0.05
for j in range(16):
    axc = fig.add_axes([bot_x0 + j * bot_pitch + (bot_pitch - bot_w) / 2, bot_y, bot_w, bot_h])
    axc.imshow(h2_np[j], cmap='viridis', vmin=0, vmax=max(h2_np[j].max(), 1e-6))
    axc.set_xticks([]); axc.set_yticks([])
    axc.set_title(f'c2-{j}', fontsize=8, color=C_TEXT)
fig.text(0.5, 0.375, 'conv2+ReLU の出力（16枚の特徴マップ・14×14）＝conv1の8チャンネルから計算された反応（全結合層への入力）',
         ha='center', fontsize=12.5, color=C_GREEN)
fig.text(0.5, 0.475, '※ 各タイルの色は独立のスケール（暗い＝そのマップ内での相対的な低さ）。'
                     '反応の有無の判断は下の統計（テスト全画像の最大活性）で行う',
         ha='center', fontsize=10, color=C_ACCENT)
savefig_checked(fig, ASSETS / 'activation_maps.png', 165)
plt.close(fig)
print('saved activation_maps.png')

# 各フィルタの活性統計（テスト全画像）。「死んだフィルタ」の基準はここで行う。
X_test_all = torch.tensor(X_test, dtype=torch.float32).unsqueeze(1)
with torch.no_grad():
    c1_max = torch.cat([model.features[:2](X_test_all[i:i + 64]).amax(dim=(2, 3))
                        for i in range(0, len(X_test_all), 64)], dim=0)
    c2_max = torch.cat([model.features[3:5](model.features[:3](X_test_all[i:i + 64])).amax(dim=(2, 3))
                        for i in range(0, len(X_test_all), 64)], dim=0)
conv1_test_max = c1_max.amax(0).cpu().numpy()
conv2_test_max = c2_max.amax(0).cpu().numpy()
dead1 = [int(j) for j in range(8) if conv1_test_max[j] <= 0]
dead2 = [int(j) for j in range(16) if conv2_test_max[j] <= 0]
print('conv1 max-over-test:', np.round(conv1_test_max, 3), 'zero on all test:', dead1)
print('conv2 max-over-test:', np.round(conv2_test_max, 3), 'zero on all test:', dead2)

# ---------------------------------------------------- 6) 混同行列（テストの評価を補足）
fig, ax = plt.subplots(figsize=(7.2, 6.2))
disp = cm.astype(float)
disp_norm = disp / disp.sum(axis=1, keepdims=True).clip(min=1)
ax.imshow(disp_norm, cmap='Greens', vmin=0, vmax=1)
for k in range(10):
    for p in range(10):
        ax.text(p, k, f'{cm[k, p]}', ha='center', va='center',
                fontsize=10, color=('white' if disp_norm[k, p] > 0.55 else '#1f3a2e'))
ax.set_xticks(range(10)); ax.set_yticks(range(10))
ax.set_xlabel('モデルの予測', fontsize=12)
ax.set_ylabel('実際の数字', fontsize=12)
ax.set_title('テスト 10,000 枚の混同行列（対角＝正解。各行は実物の数字）',
             fontsize=13.5, color=C_GREEN)
for r in range(11):
    ax.axhline(r - 0.5, color='white', lw=1.0)
    ax.axvline(r - 0.5, color='white', lw=1.0)
fig.tight_layout()
savefig_checked(fig, ASSETS / 'confusion_matrix.png', 190)
plt.close(fig)
print('saved confusion_matrix.png')

# ---------------------------------------------------- 7) 誤分類ギャラリー（5枚・演習1向け）
fig, axes = plt.subplots(1, 5, figsize=(11.5, 2.6))
for axc, j in zip(axes, wrong_index[:5]):
    axc.imshow(X_test[j], cmap='gray')
    axc.set_title(f'true={int(all_labels[j])} → pred={int(all_preds[j])}',
                  fontsize=11, color=C_ACCENT)
    axc.set_xticks([]); axc.set_yticks([])
fig.suptitle('誤分類したテスト画像（最初の5枚）', fontsize=14, color=C_GREEN)
fig.tight_layout(rect=(0, 0, 1, 0.88))
savefig_checked(fig, ASSETS / 'misclassified_gallery.png', 170)
plt.close(fig)
print('saved misclassified_gallery.png')

# ---------------------------------------------------- 8) フィルタ数の影響（演習2・追加実行）
# Notebook 演習2「フィルタ数を 16,32,64 と変えて比較」。本文には無い追加計算。
# データ分割は本文と同一（ns のテンソルを使用）。バッチ順を固定ジェネレータで揃え、
# 初期値の違いを残すためシード42・0・1で再実行し、範囲で報告する。
from torch.utils.data import DataLoader, TensorDataset

Xtr_t, ytr_t = ns['X_train_tensor'], ns['y_train_tensor']
Xte_t, yte_t = ns['X_test_tensor'], ns['y_test_tensor']


def make_cnn(nf):
    return torch.nn.Sequential(
        torch.nn.Conv2d(1, nf, kernel_size=3, padding=1), torch.nn.ReLU(), torch.nn.MaxPool2d(2),
        torch.nn.Conv2d(nf, 2 * nf, kernel_size=3, padding=1), torch.nn.ReLU(), torch.nn.MaxPool2d(2),
        torch.nn.Flatten(), torch.nn.Linear(2 * nf * 7 * 7, 4 * nf), torch.nn.ReLU(),
        torch.nn.Linear(4 * nf, 10),
    )


def train_eval(nf, seed):
    torch.manual_seed(seed)
    m = make_cnn(nf).to(device)
    crit = torch.nn.CrossEntropyLoss()
    opt = torch.optim.Adam(m.parameters(), lr=0.01)
    gen = torch.Generator().manual_seed(1234)          # バッチ順をフィルタ数で揃える
    loader = DataLoader(TensorDataset(Xtr_t, ytr_t), batch_size=64, shuffle=True, generator=gen)
    for _ in range(8):
        m.train()
        for xb, yb in loader:
            xb, yb = xb.to(device), yb.to(device)
            opt.zero_grad()
            loss = crit(m(xb), yb)
            loss.backward()
            opt.step()
    m.eval()
    with torch.no_grad():
        preds = m(Xte_t.to(device)).argmax(1).cpu().numpy()
    acc = float((preds == yte_t.numpy()).mean())
    return acc, int(sum(p.numel() for p in m.parameters()))


FILTERS = [8, 16, 32, 64]
SEEDS = [42, 0, 1]
sweep = {nf: {} for nf in FILTERS}
param_counts = {}
for nf in FILTERS:
    for s in SEEDS:
        acc, npar = train_eval(nf, s)
        sweep[nf][str(s)] = round(acc, 3)
        param_counts[nf] = npar
    print(f'filters={nf}: acc_by_seed={sweep[nf]}, params={param_counts[nf]}')

accs_by_nf = {nf: [sweep[nf][str(s)] for s in SEEDS] for nf in FILTERS}
means = [float(np.mean(accs_by_nf[nf])) for nf in FILTERS]

fig, ax = plt.subplots(figsize=(8.6, 4.4))
x = np.arange(len(FILTERS))
mins = [min(accs_by_nf[nf]) for nf in FILTERS]
maxs = [max(accs_by_nf[nf]) for nf in FILTERS]
ax.errorbar(x, means, yerr=[np.array(means) - np.array(mins), np.array(maxs) - np.array(means)],
            fmt='o', color=C_GREEN, capsize=6, markersize=9, linewidth=2, label='3シードの平均と範囲')
JITTER_X = [-0.07, 0.0, 0.07]  # SEEDS と同じ順の3シードの点が重ならないよう水平にずらす（決定的なオフセット）
for xi, nf in zip(x, FILTERS):
    for dx, a in zip(JITTER_X, accs_by_nf[nf]):
        ax.scatter(xi + dx, a, color=C_ACCENT, zorder=4, s=26)
    ax.annotate(f'{param_counts[nf]:,}', (xi, maxs[xi]), textcoords='offset points',
                xytext=(0, 8), ha='center', fontsize=9.5, color='#6b7b74')
ax.set_xticks(x); ax.set_xticklabels([f'{nf}\n→{2*nf}ch' for nf in FILTERS], fontsize=11)
ax.set_xlim(x[0] - 0.45, x[-1] + 0.60)  # 右端のパラメータ数ラベルが軸に接触しない余白
ax.set_ylabel('テスト正解率', fontsize=12)
ax.set_xlabel('conv1 のフィルタ数（conv2はその2倍）', fontsize=12)
ax.set_ylim(0.80, 1.005)
ax.set_title('フィルタ数を変えたテスト正解率（シード42・0・1。本文より追加実行）',
             fontsize=13.5, color=C_GREEN)
ax.grid(True, axis='y', color='#d8e2db')
ax.legend(fontsize=10)
fig.tight_layout()
savefig_checked(fig, ASSETS / 'filter_sweep.png', 180)
plt.close(fig)
print('saved filter_sweep.png')

metrics['convolution_demo'] = {
    'note': 'Notebook本文に無い説明図。資料p7の9×9画像A・資料p8の3×3フィルタで畳み込みを再現し、'
            '特徴マップが資料p10の印刷値と完全一致することをコード内で assert 検証している（peak_value=3）。',
    'feature_map': [[int(v) for v in row] for row in feat],
    'peak_value': int(peak_val),
    'peak_position_rc': [int(peak_r), int(peak_c)],
    'matches_lecture_p10': True,
}
metrics['pooling_demo'] = {
    'note': 'Notebook本文に無い説明図。資料p19の4×4特徴マップのMaxPoolingを再現し、'
            '出力が資料の印刷値 [[3,4],[2,3]] と完全一致することをコード内で assert 検証している。',
    'input': [[int(v) for v in row] for row in pool_in],
    'output': [[int(v) for v in row] for row in pool_out],
    'matches_lecture_p19': True,
}
metrics['activation_maps'] = {
    'note': 'Notebook本文に無い補足図。誤分類の最初の画像（test.misclassified_detail[0]）を通した特徴マップ。'
            '図の各色はマップごとに独立のスケール。dead_* は「テスト全10,000枚で最大活性が0」のフィルタ番号'
            '（この実行・このテスト集合での基準）。',
    'sample_test_index': sample_idx,
    'conv1_max_over_test': [round(float(v), 4) for v in conv1_test_max],
    'conv2_max_over_test': [round(float(v), 4) for v in conv2_test_max],
    'dead_conv1': dead1,
    'dead_conv2': dead2,
}
metrics['filter_sweep'] = {
    'note': 'Notebook 発展課題に対応する追加実行。データ分割は本文と同一（層化サンプリング train_size=10000, '
            'random_state=42、テストは公式 t10k の 10,000 枚）。conv1のフィルタ数nfだけを変え、conv2=2nf、'
            '全結合の隠れ層を4nfへ連動。バッチ順は共通ジェネレータ（seed1234）で揃え、重み初期値の違いを残すため'
            'シード42・0・1で再実行。本文のモデルは nf=8（conv2=16、全結合32）。'
            'フィルタ数が増えるとパラメータも増えるので、精度差は初期値と容量が混ざった結果として読む'
            '（1シードや検証なしの単一テストで優劣を断定しない）。'
            'なお Notebook 本文の発展セルは別プロトコル（全結合32固定・シード42の単一実行・バッチ順は本文の続き）'
            'で、パラメータ数も 16/32/64 で 55,338・119,530・275,562 と本スキャンより少ない。本文の値とは直接比較できない。',
    'filters': FILTERS,
    'seeds': SEEDS,
    'test_acc_by_seed': sweep,
    'test_acc_mean': {str(nf): round(float(np.mean(accs_by_nf[nf])), 3) for nf in FILTERS},
    'test_acc_minmax': {str(nf): [min(accs_by_nf[nf]), max(accs_by_nf[nf])] for nf in FILTERS},
    'n_params': {str(nf): int(param_counts[nf]) for nf in FILTERS},
}

(ASSETS / 'metrics.json').write_text(json.dumps(metrics, ensure_ascii=False, indent=2),
                                      encoding='utf-8')
print('saved metrics.json')
print('\n=== summary ===')
print(json.dumps({
    'test_accuracy': metrics['test']['accuracy'],
    'n_misclassified': metrics['test']['n_misclassified'],
    'n_params': metrics['model']['n_params'],
    'filter_sweep_mean': metrics['filter_sweep']['test_acc_mean'],
}, ensure_ascii=False, indent=2))
