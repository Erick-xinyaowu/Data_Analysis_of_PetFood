"""Patch script: replaces the cell3 block in generate_notebook.py with the improved SKU charts."""
import re

# New cell3 content (3 separate figures, normalized sizes, clean doughnut)
NEW_CELL3 = r'''# 2. 多维 SKU 销量结构占比图
cell3 = r"""# 2. 多维 SKU 销量结构占比图
# --- 规格归一化：合并等价规格标签 ---
size_map = {'10.80kg': '10.8kg', '5.40kg': '5.4kg', '1.80kg': '1.8kg'}
df['Size_clean'] = df['Size'].replace(size_map)

# === 图 2A：适用阶段占比（饼图）===
stage_counts = df['Stage'].value_counts().dropna()
colors_2a = ['#66b3ff', '#ff9999']
fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    stage_counts, labels=stage_counts.index, autopct='%1.1f%%', colors=colors_2a,
    startangle=90, wedgeprops={'edgecolor': 'white', 'linewidth': 2}, textprops={'fontsize': 14}
)
for at in autotexts:
    at.set_fontsize(13)
    at.set_fontweight('bold')
ax.set_title('图 2A：适用阶段占比（成猫 vs 幼猫）', fontsize=16, pad=20)
plt.tight_layout()
plt.show()

# === 图 2B：配方偏好占比（柱状图）===
formula_counts = df['Formula'].value_counts().dropna()
palette_2b = ['#2ecc71', '#3498db', '#e74c3c']
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(formula_counts.index, formula_counts.values,
              color=palette_2b, edgecolor='white', linewidth=1.5, width=0.55)
for bar, val in zip(bars, formula_counts.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, str(val),
            ha='center', va='bottom', fontsize=13, fontweight='bold')
ax.set_title('图 2B：配方偏好占比', fontsize=16)
ax.set_ylabel('评价数量', fontsize=12)
ax.set_xlabel('配方', fontsize=12)
ax.tick_params(axis='x', labelsize=13)
ax.spines[['top', 'right']].set_visible(False)
ax.set_ylim(0, formula_counts.max() * 1.15)
plt.tight_layout()
plt.show()

# === 图 2C：规格偏好环形图（图例替代标签，避免重叠）===
size_counts = df['Size_clean'].value_counts().dropna()
# 小于 1.5% 的规格合并为"其他"
total = size_counts.sum()
threshold = total * 0.015
other_val = size_counts[size_counts < threshold].sum()
size_counts_clean = size_counts[size_counts >= threshold].copy()
if other_val > 0:
    size_counts_clean['其他'] = other_val
size_counts_clean = size_counts_clean.sort_values(ascending=False)

palette_2c = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c'][:len(size_counts_clean)]
explode = [0.08 if '7.2' in str(idx) else 0 for idx in size_counts_clean.index]

fig, ax = plt.subplots(figsize=(8, 8))
wedges, texts, autotexts = ax.pie(
    size_counts_clean,
    autopct=lambda p: f'{p:.1f}%' if p >= 5 else '',
    colors=palette_2c,
    startangle=90,
    pctdistance=0.78,
    explode=explode,
    wedgeprops={'edgecolor': 'white', 'linewidth': 2.5}
)
for at in autotexts:
    at.set_fontsize(12)
    at.set_fontweight('bold')
    at.set_color('white')

# 图例替代饼图标签（清晰展示每个规格数量）
legend_labels = [f'{idx}  ({cnt} 件, {cnt/total*100:.1f}%)' 
                 for idx, cnt in zip(size_counts_clean.index, size_counts_clean.values)]
ax.legend(wedges, legend_labels, title='规格', loc='lower left',
          bbox_to_anchor=(-0.2, -0.08), fontsize=11, title_fontsize=12)

# 中心矩形形成环形
centre_circle = plt.Circle((0, 0), 0.60, fc='white')
ax.add_patch(centre_circle)

ax.set_title('图 2C：规格偏好环形图\n（7.2kg 大包装占绝对主导）', fontsize=16, pad=20)
plt.tight_layout()
plt.show()
"""

'''

src = open('generate_notebook.py', encoding='utf-8').read()

# Locate the cell3 block boundaries
start_marker = '# 2. 多维 SKU 销量结构占比图'
end_marker = '# 3. 消费者评价情感极性与高频词云图'

start = src.find(start_marker)
end = src.find(end_marker)

if start == -1 or end == -1:
    raise RuntimeError('Could not find markers in file')

new_src = src[:start] + NEW_CELL3 + '\n' + src[end:]
open('generate_notebook.py', 'w', encoding='utf-8').write(new_src)
print('Patched successfully.')
