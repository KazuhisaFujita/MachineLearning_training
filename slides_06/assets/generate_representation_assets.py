#!/usr/bin/env python3
"""lesson06 の「表現の理論」スライド（22・25・26）用の実モデル可視化を生成する。

generate_slides_assets.py とは独立している。あちらは Notebook のセルを exec して
全図と metrics.json を作るが、今回の図は Notebook 本文にない追加計算であり、
全資産の再生成（環境差で既存数値が変わる）を行わずに済むよう、ここでは
Notebook Step 0〜4 と同じ条件（シード42・層化抽出 train_size=10000・
batch 64・Adam lr=0.01・8エポック・SimpleCNN）で CPU 上に再学習する。

作る図（すべて学習済みモデルから計算。MNIST・リポジトリ同梱の IDX ファイル）:
  - max_activating_examples.png : conv1 8本・conv2 16本の全フィルタについて、
    テスト10,000枚で最大応答になった画像と、その特徴マップ。死んだフィルタ
    （全テストで最大活性がちょうど0）は画像を出さず「死んだフィルタ」と記す。
    発火する各フィルタで異なる画像を選ぶため、典型的な選好刺激や層間比較の証拠ではありません。
  - representation_pca.png      : テストから固定シードで層化ランダム抽出した2,000枚を
    各クラス100枚ずつ fit／評価に分け、評価側1,000枚の PCA 2次元散布図を作る。
    定量値は PCA 10次元での5近傍分類（fit側でfit・評価側で評価）を記録する。
  - fc1_class_heatmap.png       : fc1 32ユニット × 10クラス（真のラベル）の
    平均活性ヒートマップ（正規化しない生の値）。常時0のユニットと、発火率が
    0.1%未満のほぼ常時0のユニットを区別して列名に記す。

実行: リポジトリのルートで
    python3 slides_06/assets/generate_representation_assets.py
出力: 本ファイルと同じ assets/ フォルダに PNG 3枚と representation_metrics.json。
"""
import gzip
import json
import pathlib
import sys
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSETS = pathlib.Path(__file__).resolve().parent
DATASETS = ROOT / 'notebook' / 'datasets' / 'mnist'

C_TEXT = '#243532'
C_ACCENT = '#9a4d16'
C_GREEN = '#143a36'


# ------------------------------------------------------------------ フォント
# generate_slides_assets.py と同じ方針: 実在するフォント名を font.family に直接並べ、
# 日本語グリフ欠落を警告ではなくエラーにする（豆腐を出さない）。
def apply_font_fallback():
    from matplotlib import font_manager
    installed = {f.name for f in font_manager.fontManager.ttflist}
    jp = [f for f in ['Hiragino Sans', 'Yu Gothic', 'Noto Sans CJK JP', 'Noto Sans JP', 'Meiryo']
          if f in installed]
    families = jp + ['DejaVu Sans'] + [f for f in ['Droid Sans Fallback']
                                        if f in installed and f not in jp]
    plt.rcParams['font.family'] = families
    return families


def savefig_checked(fig, path, dpi):
    with warnings.catch_warnings():
        warnings.simplefilter('error', UserWarning)
        fig.savefig(path, dpi=dpi)


# ------------------------------------------------------------------ データ
def read_idx_images(path):
    with gzip.open(path, 'rb') as f:
        data = f.read()
    count = int.from_bytes(data[4:8], 'big')
    return np.frombuffer(data[16:], dtype=np.uint8).reshape(count, 28, 28)


def read_idx_labels(path):
    with gzip.open(path, 'rb') as f:
        data = f.read()
    return np.frombuffer(data[8:], dtype=np.uint8)


train_images_all = read_idx_images(DATASETS / 'train-images-idx3-ubyte.gz').astype(np.float32) / 255.0
train_labels_all = read_idx_labels(DATASETS / 'train-labels-idx1-ubyte.gz')
X_test = read_idx_images(DATASETS / 't10k-images-idx3-ubyte.gz').astype(np.float32) / 255.0
y_test = read_idx_labels(DATASETS / 't10k-labels-idx1-ubyte.gz')

X_train, _, y_train, _ = train_test_split(
    train_images_all, train_labels_all,
    train_size=10000, random_state=42, stratify=train_labels_all)
X_train_tensor = torch.tensor(X_train, dtype=torch.float32).unsqueeze(1)
y_train_tensor = torch.tensor(y_train, dtype=torch.long)
X_test_tensor = torch.tensor(X_test, dtype=torch.float32).unsqueeze(1)
y_test_tensor = torch.tensor(y_test, dtype=torch.long)
train_loader = DataLoader(TensorDataset(X_train_tensor, y_train_tensor),
                          batch_size=64, shuffle=True)


# ------------------------------------------------------------------ モデルと学習
class SimpleCNN(nn.Module):
    """Notebook Step 3 の SimpleCNN と同一の構造。"""

    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 8, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(8, 16, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Linear(784, 32), nn.ReLU(), nn.Linear(32, 10),
        )

    def forward(self, x):
        return self.classifier(self.features(x))


torch.manual_seed(42)
device = 'cpu'  # スライド既存資産と同じ装置種別（README の環境注記参照）
model = SimpleCNN().to(device)
n_params = sum(p.numel() for p in model.parameters())
assert n_params == 26698, n_params
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

for epoch in range(8):
    model.train()
    total_loss, correct = 0.0, 0
    for xb, yb in train_loader:
        optimizer.zero_grad()
        outputs = model(xb)
        loss = criterion(outputs, yb)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        correct += (outputs.argmax(dim=1) == yb).sum().item()
    print(f'Epoch {epoch + 1}/8, loss={total_loss / len(train_loader):.4f}, '
          f'acc={correct / len(y_train):.3f}')

model.eval()
with torch.no_grad():
    all_preds = model(X_test_tensor).argmax(1).numpy()
test_accuracy = float(accuracy_score(y_test, all_preds))
print('test accuracy =', round(test_accuracy, 4), 'wrong =', int((all_preds != y_test).sum()))
assert test_accuracy >= 0.95, '学習が想定どおりに進んでいない'

apply_font_fallback()


# ------------------------------------------------------------------ 1) 最大応答例
# 全フィルタについて、テスト10,000枚のうち空間上の最大活性が最大の画像を1枚選ぶ。
# 選択基準は1つ（最大活性）で、フィルタを抜き差ししない。死んだフィルタは
# argmax が任意の画像を返してしまうため、画像ではなく「死んだフィルタ」と記す。
def collect_max_and_maps(stage):
    """stage=1: conv1+ReLU の各フィルタの最大活性 (10000, 8) と、必要時のマップ計算用。"""
    per_image = []
    with torch.no_grad():
        for i in range(0, len(X_test_tensor), 256):
            xb = X_test_tensor[i:i + 256]
            if stage == 1:
                h = model.features[:2](xb)
            else:
                h = model.features[3:5](model.features[2](model.features[:2](xb)))
            per_image.append(h.amax(dim=(2, 3)))
    return torch.cat(per_image)


def feature_map(idx, stage, j):
    with torch.no_grad():
        xb = X_test_tensor[idx:idx + 1]
        if stage == 1:
            return model.features[:2](xb)[0, j].numpy()
        h1 = model.features[:2](xb)
        return model.features[3:5](model.features[2](h1))[0, j].numpy()


max1 = collect_max_and_maps(1)   # (10000, 8)
max2 = collect_max_and_maps(2)   # (10000, 16)

max_activating = {}
for stage, maxv, prefix in [(1, max1, 'c1'), (2, max2, 'c2')]:
    for j in range(maxv.shape[1]):
        val, ix = maxv[:, j].max(0)
        is_dead = bool(float(val) == 0.0)
        max_activating[f'{prefix}-{j}'] = {
            'test_index': None if is_dead else int(ix),
            'true': None if is_dead else int(y_test[ix]),
            'pred': None if is_dead else int(all_preds[ix]),
            'max_activation': round(float(val), 4), 'dead': is_dead,
        }
print('dead conv1:', [k for k, v in max_activating.items() if k.startswith('c1-') and v['dead']])
print('dead conv2:', [k for k, v in max_activating.items() if k.startswith('c2-') and v['dead']])

fig = plt.figure(figsize=(16.0, 5.4))
gs = fig.add_gridspec(4, 16)
# conv1 は8本なので各タイルを2カラム分使って幅いっぱいに並べ、conv2（16本）は1カラムずつ。
top_in, top_map = [fig.add_subplot(gs[0, 2 * j:2 * j + 2]) for j in range(8)], \
                  [fig.add_subplot(gs[1, 2 * j:2 * j + 2]) for j in range(8)]
for j in range(8):
    info = max_activating[f'c1-{j}']
    if info['dead']:
        top_in[j].axis('off')
        top_in[j].text(0.5, 0.5, '死んだ\nフィルタ', ha='center', va='center',
                       fontsize=10, color=C_ACCENT)
        top_map[j].axis('off')
        top_map[j].text(0.5, 0.5, '全テストで 0', ha='center', va='center',
                        fontsize=10, color=C_ACCENT)
    else:
        top_in[j].imshow(X_test[info['test_index']], cmap='gray')
        top_in[j].set_title(f"c1-{j} true={info['true']}\nmax={info['max_activation']:.2f}",
                            fontsize=9, color=C_TEXT)
        top_in[j].axis('off')
        mp = feature_map(info['test_index'], 1, j)
        top_map[j].imshow(mp, cmap='viridis', vmin=0, vmax=max(mp.max(), 1e-6))
        top_map[j].set_title('特徴マップ', fontsize=9, color=C_TEXT)
        top_map[j].axis('off')
bot_in = [fig.add_subplot(gs[2, j]) for j in range(16)]
bot_map = [fig.add_subplot(gs[3, j]) for j in range(16)]
for j in range(16):
    info = max_activating[f'c2-{j}']
    if info['dead']:
        bot_in[j].axis('off')
        bot_in[j].text(0.5, 0.5, '死んだ\nフィルタ', ha='center', va='center',
                       fontsize=9, color=C_ACCENT)
        bot_map[j].axis('off')
        bot_map[j].text(0.5, 0.5, '全テストで 0', ha='center', va='center',
                        fontsize=9, color=C_ACCENT)
    else:
        bot_in[j].imshow(X_test[info['test_index']], cmap='gray')
        bot_in[j].set_title(f"c2-{j} true={info['true']}\nmax={info['max_activation']:.2f}",
                            fontsize=8, color=C_TEXT)
        bot_in[j].axis('off')
        mp = feature_map(info['test_index'], 2, j)
        bot_map[j].imshow(mp, cmap='viridis', vmin=0, vmax=max(mp.max(), 1e-6))
        bot_map[j].axis('off')
fig.suptitle('各フィルタの最大応答例（テスト画像から選択・可視化専用）',
             fontsize=14, color=C_GREEN)
fig.text(0.01, 0.01,
         '発火する各フィルタで異なる画像を使用／典型的な選好刺激ではありません／'
         '特徴マップの色は各マップ独立スケール',
         fontsize=9, color=C_TEXT)
fig.tight_layout(rect=(0, 0.055, 1, 0.93))
savefig_checked(fig, ASSETS / 'max_activating_examples.png', 150)
plt.close(fig)
print('saved max_activating_examples.png')


# ------------------------------------------------------------------ 2) 層ごとの PCA
# テストから固定シードの層化ランダム抽出で各クラス200枚選び、さらに各クラス
# 100枚ずつ fit／評価に分ける。散布図は評価側だけを描き、PCAもfit側だけでfitする。
# これにより、ファイル順の偏りと、散布図の in-sample な分離印象を避ける。
rng = np.random.default_rng(42)
subset_parts = []
for k in range(10):
    class_idx = np.where(y_test == k)[0]
    subset_parts.append(rng.choice(class_idx, size=200, replace=False))
subset_idx = np.array(sorted(np.concatenate(subset_parts)))
y_sub = y_test[subset_idx]
fit_positions = []
for k in range(10):
    class_positions = np.where(y_sub == k)[0]
    permuted = rng.permutation(class_positions)
    fit_positions.extend(permuted[:100].tolist())
fit_mask = np.zeros(len(subset_idx), dtype=bool)
fit_mask[fit_positions] = True
eval_mask = ~fit_mask
assert fit_mask.sum() == 1000 and eval_mask.sum() == 1000
assert np.all(np.bincount(y_sub[fit_mask], minlength=10) == 100)
assert np.all(np.bincount(y_sub[eval_mask], minlength=10) == 100)

with torch.no_grad():
    xs = X_test_tensor[subset_idx]
    h1 = model.features[:2](xs)
    h2 = model.features[3:5](model.features[2](h1))
    pooled2 = model.features[5](h2)
    stages = {
        'input': xs.reshape(len(subset_idx), -1).numpy(),
        'pool1': model.features[2](h1).reshape(len(subset_idx), -1).numpy(),
        'pool2': pooled2.reshape(len(subset_idx), -1).numpy(),
        'fc1': model.classifier[:3](pooled2).numpy(),
    }
stage_labels = {'input': '入力（784次元）', 'pool1': 'pool1（1,568次元）',
                'pool2': 'pool2（784次元）', 'fc1': 'fc1 隠れ層（32次元）'}

pca_knn = {}
pca_2d_evr = {}
scatter = {}
for name, X in stages.items():
    entry = {}
    for kcomp in (2, 10, 20):
        pca = PCA(n_components=kcomp, random_state=42).fit(X[fit_mask])
        Z_fit = pca.transform(X[fit_mask])
        Z_eval = pca.transform(X[eval_mask])
        knn = KNeighborsClassifier(5).fit(Z_fit, y_sub[fit_mask])
        entry[str(kcomp)] = {
            'explained_variance_ratio_sum': round(float(pca.explained_variance_ratio_.sum()), 3),
            'knn5_accuracy_on_eval_half': round(
                float(knn.score(Z_eval, y_sub[eval_mask])), 3),
        }
        if kcomp == 2:
            pca_2d_evr[name] = entry['2']['explained_variance_ratio_sum']
            scatter[name] = (Z_eval, y_sub[eval_mask])
    pca_knn[name] = entry
    print(name, entry)

fig, axes = plt.subplots(1, 4, figsize=(14.0, 4.2))
for ax, name in zip(axes, ['input', 'pool1', 'pool2', 'fc1']):
    Z, labels = scatter[name]
    for k in range(10):
        ax.scatter(Z[labels == k, 0], Z[labels == k, 1], s=7, alpha=0.55, label=str(k))
    ax.set_title(f'{stage_labels[name]}\n2D説明分散 = {pca_2d_evr[name] * 100:.1f}%',
                 fontsize=10, color=C_GREEN)
    ax.set_xticks([]); ax.set_yticks([])
axes[0].legend(fontsize=8, ncol=2, markerscale=2, title='真の数字')
fig.suptitle('各層の表現をPCA 2次元で可視化（評価用1,000枚）',
             fontsize=13, color=C_GREEN)
fig.text(0.01, 0.01,
         'PCAはfit側1,000枚で各層独立にfit（座標・軸は層間で直接比較不可）。\n'
         '定量値：PCA 10次元・5近傍分類（fit側でfit、評価側で評価）。',
         fontsize=9, color=C_TEXT)
fig.tight_layout(rect=(0, 0.10, 1, 0.86))
savefig_checked(fig, ASSETS / 'representation_pca.png', 160)
plt.close(fig)
print('saved representation_pca.png')


# ------------------------------------------------------------------ 3) fc1 のクラス別平均活性
with torch.no_grad():
    hids = [model.classifier[:3](model.features(X_test_tensor[i:i + 256])).numpy()
            for i in range(0, len(X_test_tensor), 256)]
H = np.concatenate(hids)  # (10000, 32)
class_mean = np.array([[H[y_test == k, j].mean() for k in range(10)] for j in range(32)])
firing_fraction_raw = (H > 0).mean(axis=0)
dead_fc1 = [j for j in range(32) if float(H[:, j].max()) == 0.0]
# 厳密な常時0とは別に、発火率が0.1%未満の「ほぼ常時0」も明示する。
# この閾値は図の解釈用であり、モデルの学習条件は変更しない。
near_dead_fc1 = [j for j in range(32)
                 if j not in dead_fc1 and firing_fraction_raw[j] < 0.001]
active_units = [j for j in range(32)
                if j not in dead_fc1 and j not in near_dead_fc1]
# 各ユニット内でのクラス平均の相対的な大きさを数える指標。
# クラスの一意性や選択性を直接示すものではないため、スライド本文の結論には使わない。
units_at_half = {}
for k in range(10):
    units_at_half[str(k)] = int(sum(
        class_mean[j, k] >= 0.5 * class_mean[j].max() for j in active_units))

fig, ax = plt.subplots(figsize=(12.0, 5.2))
# 縦軸=クラス（10）、横軸=ユニット（32）と転置して横長にする（スライドに大きく載せるため）。
im = ax.imshow(class_mean.T, cmap='viridis', vmin=0, vmax=float(class_mean.max()))
def unit_label(j):
    if j in dead_fc1:
        return f'#{j}（死）'
    if j in near_dead_fc1:
        return f'#{j}（微）'
    return f'#{j}'
ax.set_xticks(range(32))
ax.set_xticklabels([unit_label(j) for j in range(32)], fontsize=9, rotation=90)
ax.set_xlabel('fc1 のユニット', fontsize=12)
ax.set_yticks(range(10))
ax.set_yticklabels([str(k) for k in range(10)])
ax.set_ylabel('真の数字', fontsize=12)
ax.set_title('fc1 32ユニットのクラス別平均活性（テスト10,000枚）',
             fontsize=12.5, color=C_GREEN)
fig.colorbar(im, ax=ax, label='平均活性（生の値）')
fig.text(0.01, 0.01,
         '死＝テスト全件で0／微＝発火率0.1%未満（ほぼ常時0）／'
         '平均活性は外れ値の影響を受けやすい',
         fontsize=9, color=C_TEXT)
fig.tight_layout(rect=(0, 0.07, 1, 1))
savefig_checked(fig, ASSETS / 'fc1_class_heatmap.png', 170)
plt.close(fig)
print('saved fc1_class_heatmap.png')


# ------------------------------------------------------------------ メトリクス
metrics = {
    'environment': {
        'python': sys.version.split()[0],
        'torch': torch.__version__,
        'numpy': np.__version__,
        'sklearn': __import__('sklearn').__version__,
        'device': device,
        'note': 'generate_slides_assets.py の既存資産とは別に、Notebook Step 0〜4 と同条件で'
                'この環境で再学習したモデルから作った図。重みは既存資産のモデルと'
                'ビット単位では同一ではない。テスト正解率は下記 test_accuracy。',
    },
    'protocol': {
        'dataset': 'MNIST（リポジトリ同梱 datasets/mnist/・IDX形式）',
        'seed': 42, 'train_size': 10000, 'split': 'train_test_split(stratify, random_state=42)',
        'test': '公式 t10k 10,000枚そのもの',
        'model': 'SimpleCNN: Conv2d(1,8,3,padding=1)+ReLU+MaxPool2d(2), '
                 'Conv2d(8,16,3,padding=1)+ReLU+MaxPool2d(2), Linear(784,32)+ReLU, Linear(32,10)',
        'n_params': n_params, 'optimizer': 'Adam lr=0.01', 'loss': 'CrossEntropyLoss',
        'epochs': 8, 'batch_size': 64,
    },
    'test_accuracy': round(test_accuracy, 4),
    'n_misclassified': int((all_preds != y_test).sum()),
    'max_activating': {
        'note': '各フィルタについてテスト10,000枚の空間最大活性の最大値を1枚選んだもの。'
                '各フィルタで異なる画像を選び、典型的な選好刺激や層間比較の証拠ではありません。'
                '特徴マップの色は各マップ独立スケールです。dead は全テストで最大活性がちょうど0。',
        'conv1_dead': [k for k, v in max_activating.items() if k.startswith('c1-') and v['dead']],
        'conv2_dead': [k for k, v in max_activating.items() if k.startswith('c2-') and v['dead']],
        'per_filter': max_activating,
    },
    'representation_pca': {
        'note': 'テストからseed 42で層化ランダム抽出した各クラス200枚・計2,000枚を、'
                '各クラス100枚ずつ fit／評価に分けた。PCAとknn5はfit側だけでfitし、'
                '評価側で評価した。散布図は評価側1,000枚のみを2次元投影した。'
                'このprobeはテスト画像のfit半分でPCA/kNNをfitする表現内部の比較であり、'
                'CNNのtrain→test汎化推定ではありません。',
        'subset_per_class': 200,
        'subset_size': 2000,
        'subset_test_indices': [int(i) for i in subset_idx],
        'fit_class_counts': np.bincount(y_sub[fit_mask], minlength=10).tolist(),
        'eval_class_counts': np.bincount(y_sub[eval_mask], minlength=10).tolist(),
        'scatter': 'fit側1,000枚で各層独立にPCAをfitし、評価側1,000枚のみを投影',
        'probe_scope': 'テスト画像内のfit／評価分離による表現内部の比較であり、CNNのtrain→test汎化推定ではありません',
        'pca_2d_explained_variance_ratio_sum': pca_2d_evr,
        'stages': stage_labels,
        'pca_knn_by_components': pca_knn,
    },
    'fc1_class_heatmap': {
        'note': 'fc1 32ユニットの真のラベル別平均活性（生の値・正規化なし）。'
                'dead_fc1 はテスト10,000枚で常に0（max==0）。near_dead_fc1 は'
                'dead_fc1 を除き、発火率が0.1%未満のほぼ常時0のユニット。'
                'units_at_half_of_unit_best は dead と near_dead を除いたユニットで、'
                'そのクラスの平均がそのユニットの最良クラス平均の50%以上に達する数。'
                'この指標は各ユニット内でのクラス平均の相対的な大きさを数えるもので、'
                'クラスの一意性や選択性を直接示すものではありません。',
        'dead_fc1': dead_fc1,
        'near_dead_fc1': near_dead_fc1,
        'near_dead_threshold': 0.001,
        'n_exact_zero_fc1': len(dead_fc1),
        'n_active_fc1': len([j for j in range(32) if j not in dead_fc1]),
        'n_robust_active_fc1': len(active_units),
        'firing_fraction': {str(j): round(float(firing_fraction_raw[j]), 6) for j in range(32)},
        'class_mean_activation': [[round(float(v), 6) for v in row] for row in class_mean],
        'units_at_half_of_unit_best': units_at_half,
    },
}
(ASSETS / 'representation_metrics.json').write_text(
    json.dumps(metrics, ensure_ascii=False, indent=2), encoding='utf-8')
print('saved representation_metrics.json')
print(json.dumps({'test_accuracy': metrics['test_accuracy'],
                  'conv1_dead': metrics['max_activating']['conv1_dead'],
                  'conv2_dead': metrics['max_activating']['conv2_dead'],
                  'dead_fc1': dead_fc1, 'near_dead_fc1': near_dead_fc1,
                  'n_robust_active_fc1': len(active_units),
                  'pca_knn_10': {k: v['10'] for k, v in pca_knn.items()}},
                 ensure_ascii=False, indent=2))
