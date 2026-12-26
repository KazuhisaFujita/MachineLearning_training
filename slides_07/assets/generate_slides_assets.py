#!/usr/bin/env python3
"""lesson07 クラスタリング 講義スライド用の図と指標JSONを生成する。

ノートブック本文のコードセルを上から順にexecし、図が出るセルの直後にPNGを保存する。
軸範囲・色・乱数シードまでノートブックと同一の図になる。Notebookファイルの
保存済み出力には依存しない。実行: リポジトリルートで

    .venv/bin/python slides_07/assets/generate_slides_assets.py

演習A・Bのセル（提出課題セル）は受講者が実行するものなので、自動実行しない。
したがって演習A・Bの図と metrics は生成しない（lesson06と同じ扱い）。
Notebook本文に無い説明図として、Voronoi分割の合成データによる模式図
（voronoi_demo.png）のみ、同じ実行から追加で作る。
"""
import json
import os
import pathlib
import warnings

import matplotlib
matplotlib.use('Agg')

ROOT = pathlib.Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / 'notebook' / 'lesson07_clustering_template.ipynb'
ASSETS = pathlib.Path(__file__).resolve().parent

# 図を保存するセル（ノートブック内のcell index）→ [(ファイル名, dpi), ...]（セル内の図の順）
FIGURES = {
    2:  [('iris_before.png', 150)],
    5:  [('iris_k3.png', 150)],
    12: [('trace_snapshots.png', 150), ('error_by_iteration.png', 160)],
    15: [('iris_vs_species.png', 150)],
    18: [('k_sweep_scatter.png', 150), ('k_sweep_error.png', 160)],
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
saved = []
skipped_exercises = []

nb = json.loads(NOTEBOOK.read_text(encoding='utf-8'))
ns = {}

for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] != 'code':
        continue
    source = ''.join(cell['source'])
    if '# ===== 提出課題' in source:
        # 演習A・B（受講者が実行するセル）は資産生成しない。
        skipped_exercises.append(i)
        continue
    import matplotlib.pyplot as plt
    before = set(plt.get_fignums())
    exec(compile(source, f'cell{i}', 'exec'), ns)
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

if skipped_exercises != [22, 24]:
    raise RuntimeError(f'提出課題セルをスキップしたのは {skipped_exercises}、期待は [22, 24]')

# ------------------------------------------------------------------ 補足図
# Voronoi分割の模式図（合成データ）。NotebookのIrisデータではない説明用図。
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
centroids = np.array([[1.2, 1.0], [5.0, 1.2], [3.1, 4.6]])
demo_points = np.vstack([
    rng.normal(loc=c, scale=0.55, size=(36, 2)) for c in centroids
])
demo_labels = np.argmin(
    ((demo_points[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2), axis=1)

xx, yy = np.meshgrid(np.linspace(0, 6.2, 240), np.linspace(0, 5.8, 220))
grid_labels = np.argmin(
    ((np.stack([xx, yy], axis=-1)[:, :, None, :] - centroids[None, None, :, :]) ** 2).sum(axis=3),
    axis=2)

fig, ax = plt.subplots(figsize=(8, 6))
ax.pcolormesh(xx, yy, grid_labels, cmap='tab10', alpha=0.18, shading='auto')
cmap = plt.get_cmap('tab10')
for label in range(len(centroids)):
    ax.scatter(demo_points[demo_labels == label, 0], demo_points[demo_labels == label, 1],
               color=cmap(label), alpha=0.75, s=45, label=f'クラスタ{label}')
ax.scatter(centroids[:, 0], centroids[:, 1], marker='X', s=260, color='black',
           edgecolors='white', linewidths=1, label='セントロイド', zorder=4)
ax.set_xlim(0, 6.2)
ax.set_ylim(0, 5.8)
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_title('最も近いセントロイドで分ける（Voronoi分割）— 合成データの模式図')
ax.legend()
plt.tight_layout()
savefig_checked(fig, ASSETS / 'voronoi_demo.png', 170)
saved.append('voronoi_demo.png')
print('saved voronoi_demo.png')
plt.close('all')

# ------------------------------------------------------------------ 補足図（2）
# 種類比較の再描画: Notebook cell 15 はクラスタと種類で同じ tab10 色を使うため、
# 左右で色の意味が異なる。スライド用には右パネルを色なし・記号のみで描き直す
# （左パネルは Notebook の plot_clusters と同一、データ・所属も同一）。
import matplotlib.pyplot as plt

iris = ns['iris']
X = ns['X']
plot_clusters = ns['plot_clusters']
cluster_labels = ns['cluster_labels']
x_col, y_col = ns['feature_columns']
set_axes = ns['set_axes']

fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharex=True, sharey=True)
plot_clusters(axes[0], cluster_labels, ns['kmeans'].cluster_centers_)
axes[0].set_title('測定値だけから得たクラスタ')
axes[0].legend()
for label, marker in enumerate(['o', '^', 's']):
    subset = X.loc[iris.target == label]
    axes[1].scatter(subset[x_col], subset[y_col], marker=marker,
                    color='#4a4a4a', alpha=0.7, label=iris.target_names[label])
set_axes(axes[1])
axes[1].set_title('実際の花の種類（記号のみ・色は使わない）')
axes[1].legend()
plt.tight_layout()
savefig_checked(fig, ASSETS / 'iris_vs_species_fixed.png', 150)
saved.append('iris_vs_species_fixed.png')
print('saved iris_vs_species_fixed.png')
plt.close('all')

# ------------------------------------------------------------------ 指標の収集
import platform
import pandas as pd
import sklearn
import matplotlib as mpl

kmeans = ns['kmeans']
error_history = ns['error_history']
trace = ns['trace']
k_results_df = ns['k_results_df']
cluster_species_table = ns['cluster_species_table']
X = ns['X']

# 保存済み出力との照合（Notebook本文の実行結果が変わっていないことの確認）
assert round(kmeans.inertia_, 3) == 31.371, kmeans.inertia_
assert round(trace[-1]['sse'], 3) == 31.371, trace[-1]['sse']
assert len(error_history) == 8, len(error_history)
assert round(error_history.iloc[0]['距離の2乗の合計'], 3) == 88.320
assert round(error_history.iloc[-1]['距離の2乗の合計'], 3) == 31.371
expected_k_inertia = {1: 550.895, 2: 86.390, 3: 31.371, 4: 19.466, 5: 13.917, 6: 11.040}
for k_value, expected in expected_k_inertia.items():
    assert round(k_results_df.loc[k_value, '距離の2乗の合計'], 3) == expected, (k_value, expected)
# クロス集計: 行=クラスタ、列=実際の種類（setosa / versicolor / virginica）
assert int(cluster_species_table.loc[1, 'setosa']) == 50
assert int(cluster_species_table.loc[0, 'versicolor']) == 48
assert int(cluster_species_table.loc[2, 'virginica']) == 46

centers = {
    str(label): {
        'petal_length_cm': round(float(kmeans.cluster_centers_[label][0]), 3),
        'petal_width_cm': round(float(kmeans.cluster_centers_[label][1]), 3),
    }
    for label in range(3)
}
sizes = {str(label): int((ns['cluster_labels'] == label).sum()) for label in range(3)}

metrics = {
    'environment': {
        'python': platform.python_version(),
        'numpy': np.__version__,
        'matplotlib': mpl.__version__,
        'sklearn': sklearn.__version__,
        'pandas': pd.__version__,
        'notebook': 'notebook/lesson07_clustering_template.ipynb',
        'note': '乱数シード42（明示初期中心・random_state=42）でこの環境（macOS・.venv）から Notebook 本文セルを再実行した結果。演習A・Bの提出課題セル（cell 22・24）は実行せず、図・数値は生成していない。スライドの数値はこの再実行と、Notebookに保存されている出力（K=3 inertia 31.371・K=1〜6のinertia・クロス集計）が一致することを assert で確認している。',
    },
    'dataset': {
        'name': 'Iris（scikit-learn load_iris、150輪）',
        'features_used': ['petal length (cm)', 'petal width (cm)'],
        'n': 150,
        'labels_used_for_clustering': False,
        'petal_length_cm_range': [float(X['petal length (cm)'].min()),
                                  float(X['petal length (cm)'].max())],
        'petal_width_cm_range': [float(X['petal width (cm)'].min()),
                                 float(X['petal width (cm)'].max())],
    },
    'k3_explicit_init': {
        'n_clusters': 3,
        'init': 'default_rng(42) で選んだ3つの実データ点（n_init=1, algorithm=lloyd, tol=0.0, max_iter=100, random_state=42）',
        'initial_indices': [int(v) for v in ns['initial_indices']],
        'initial_centers': [[round(float(v), 3) for v in row] for row in ns['initial_centers']],
        'inertia': round(float(kmeans.inertia_), 3),
        'centers': centers,
        'sizes': sizes,
    },
    'manual_trace': {
        'note': '同じ明示初期中心から1回だけ実行した手書き実装（空クラスタ時は中心を保持。今回空クラスタは発生せず）。反復0は初期中心への割り当て。',
        'iterations': [
            {'iteration': int(row['反復回数']),
             'sse': round(float(row['距離の2乗の合計']), 3)}
            for _, row in error_history.iterrows()
        ],
        'final_iteration': int(trace[-1]['iteration']),
        'final_sse': round(float(trace[-1]['sse']), 3),
        'label_changes_per_iteration': [
            int((trace[k]['labels'] != trace[k - 1]['labels']).sum())
            for k in range(1, len(trace))
        ],
        'center_shift_per_iteration_max': [
            round(float(np.linalg.norm(trace[k]['centers'] - trace[k - 1]['centers'],
                                       axis=1).max()), 6)
            for k in range(1, len(trace))
        ],
        'matches_kmeans_inertia': round(float(trace[-1]['sse']), 3) == round(float(kmeans.inertia_), 3),
    },
    'species_comparison': {
        'note': 'クラスタリングの入力には使っていない実際の種類（target）との後からの比較。行=クラスタ、列=実際の種類。ラベル番号の一致から正解率を計算しない。',
        'crosstab': {
            str(int(idx)): {str(col): int(val) for col, val in row.items()}
            for idx, row in cluster_species_table.iterrows()
        },
    },
    'species_figure': {
        'note': 'スライド用 iris_vs_species_fixed.png は Notebook cell 15 と同じデータ・所属で再描画したもの。右パネル（実際の種類）は色を使わず記号のみにした（cell 15 はクラスタと種類で同じ tab10 色を使い、左右で色の意味が異なるため）。左パネルは Notebook の plot_clusters と同一。',
    },
    'k_sweep': {
        'note': 'n_init=10, random_state=42（明示初期中心の例とは初期化方法が異なる）。inertiaは最適解の保証なし（局所解になり得る）。',
        'inertia': {str(k): round(float(v), 3) for k, v in
                    k_results_df['距離の2乗の合計'].items()},
    },
    'figures': saved,
    'voronoi_demo': {
        'note': '合成データ（3つの正規分布の塊・seed 7）の模式図。Irisデータではない。最も近いセントロイドで分けた領域を示す。',
    },
}

with open(ASSETS / 'metrics.json', 'w', encoding='utf-8') as fh:
    json.dump(metrics, fh, ensure_ascii=False, indent=2)
print('saved metrics.json')
print(json.dumps(metrics, ensure_ascii=False, indent=2)[:1500])
