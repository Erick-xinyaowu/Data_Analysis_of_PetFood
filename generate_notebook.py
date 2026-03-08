import nbformat as nbf
import json

nb = nbf.v4.new_notebook()

# Code for importing libraries and loading/preprocessing data
cell1 = """import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
import jieba
from wordcloud import WordCloud
import statsmodels.api as sm
from statsmodels.tsa.statespace.sarimax import SARIMAX
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# Set matplotlib fonts to support Chinese
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

df = pd.read_csv('reptile/tmall.csv')

# Preprocessing data
# Extract purchasing date YYYY-MM
df['date_str'] = df['data'].str.extract(r'(\d{4}年\d{1,2}月)')
df['date_str'] = df['date_str'].str.replace('年', '-').str.replace('月', '')
df['date'] = pd.to_datetime(df['date_str'], format='%Y-%m', errors='coerce')
df['Month'] = df['date'].dt.to_period('M')

# Extract SKU characteristics
def parse_sku(text):
    if pd.isna(text): return None, None, None
    stage, formula, size = None, None, None
    
    if '成猫' in text: stage = '成猫粮'
    elif '幼猫' in text: stage = '幼猫粮'
        
    if '混合' in text: formula = '混合口味'
    elif '鸡肉' in text: formula = '鸡肉配方'
    elif '牛肉' in text: formula = '牛肉配方'
        
    size_match = re.search(r'/\s*([0-9.]+kg)', text, re.IGNORECASE)
    if size_match:
        size = size_match.group(1)
    
    return pd.Series([stage, formula, size])

df[['Stage', 'Formula', 'Size']] = df['data'].apply(parse_sku)
display(df.head(3))
"""

# 1. 月度销量（评价）增长趋势图
cell2 = """# 1. 月度销量（评价）增长趋势图
monthly_sales = df.groupby('Month').size().reset_index(name='Sales')
monthly_sales = monthly_sales.sort_values('Month').dropna()
monthly_sales['MonthStr'] = monthly_sales['Month'].astype(str)

plt.figure(figsize=(12, 6))
plt.fill_between(monthly_sales['MonthStr'], monthly_sales['Sales'], color="skyblue", alpha=0.4)
plt.plot(monthly_sales['MonthStr'], monthly_sales['Sales'], color="Slateblue", alpha=0.9, marker='o', linewidth=2)

# Highlight high points like 618 or 11.11
for x, y in zip(monthly_sales['MonthStr'], monthly_sales['Sales']):
    if x.endswith('-05') or x.endswith('-06') or x.endswith('-10') or x.endswith('-11'):
        plt.annotate(f'大促飙升:{y}', xy=(x, y), xytext=(0, 10), textcoords='offset points', 
                     ha='center', va='bottom',bbox=dict(boxstyle='round,pad=0.2', fc='yellow', alpha=0.3))
        plt.axvline(x=x, color='red', linestyle='--', alpha=0.3)

plt.title('月度销量（评价）增长趋势图', fontsize=16)
plt.xlabel('时间', fontsize=12)
plt.ylabel('订单/评价数量', fontsize=12)
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
"""

# 2. 多维 SKU 销量结构占比图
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


# 3. 消费者评价情感极性与高频词云图
cell4 = """# 3. 消费者评价情感极性与高频词云图
stop_words = set(['的', '了', '是', '我', '也', '在', '就', '都', '不', '好', '和', '有', '买', '吃', '猫咪', '我家', '猫粮', '麦富迪', '猫猫', '非常', '比较', '觉得', '感觉', '没有'])
positive_words = set(['爱吃', '包装好', '新鲜', '性价比', '送了好多', '适口性', '长肉', '喜欢', '划算', '不错', '好评', '抢着吃', '实惠'])
negative_words = set(['拉肚子', '呕吐', '软便', '不长肉', '黑下巴', '背刺', '贵', '差价', '驿站', '快递柜', '未送货上门', '一般', '吐了', '吐'])

text = ' '.join(df['data2'].dropna().tolist())
words = jieba.lcut(text)
filtered_words = [w for w in words if len(w) > 1 and w not in stop_words]

word_freq = pd.Series(filtered_words).value_counts().to_dict()

def color_func(word, font_size, position, orientation, random_state=None, **kwargs):
    if word in positive_words:
        return f"hsl(120, 100%, {np.random.randint(20, 50)}%)" # Green
    elif word in negative_words:
        return f"hsl(0, 100%, {np.random.randint(40, 70)}%)" # Red
    else:
        return "hsl(200, 50%, 50%)" # Default blueish

font_path = 'simhei.ttf' if __import__('os').path.exists('simhei.ttf') else 'C:/Windows/Fonts/simhei.ttf'
try:
    wc = WordCloud(width=800, height=400, background_color='white', font_path=font_path, color_func=color_func, max_words=100)
    wc.generate_from_frequencies(word_freq)

    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.title('消费者评价情感极性与高频词云图', fontsize=16)
    plt.show()
except Exception as e:
    print(f"Could not generate WordCloud, possibly font issue: {e}")
"""

# 4. 核心负面舆情与痛点分布柱状图
cell5 = """# 4. 核心负面舆情与痛点分布柱状图
pain_points = {
    '价格与渠道冲突': ['李佳琦', '直播间', '差价', '背刺', '贵', '机制'],
    '宠物健康生理反馈': ['软便', '拉肚子', '呕吐', '不长肉', '黑下巴', '吐了'],
    '物流履约体验': ['驿站', '快递柜', '自己搬', '未送货上门']
}

reviews = df['data2'].dropna().tolist()

pain_counts = {'价格与渠道冲突': 0, '宠物健康生理反馈': 0, '物流履约体验': 0}
for review in reviews:
    for category, keywords in pain_points.items():
        if any(keyword in review for keyword in keywords):
            pain_counts[category] += 1

plt.figure(figsize=(10, 4))
sns.barplot(y=list(pain_counts.keys()), x=list(pain_counts.values()), palette='Reds_r')
plt.title('核心负面舆情与痛点分布', fontsize=16)
plt.xlabel('提及评论数量')
plt.ylabel('痛点分类')
for i, v in enumerate(pain_counts.values()):
    plt.text(v + 0.1, i, str(v), va='center')
plt.tight_layout()
plt.show()
"""

# 5. ARIMA 模型销量预测趋势示意图
cell6 = """# 5. ARIMA 模型销量预测趋势示意图
monthly_sales_ts = monthly_sales.set_index('Month')['Sales']
monthly_sales_ts.index = monthly_sales_ts.index.to_timestamp()
monthly_sales_ts = monthly_sales_ts.asfreq('MS')

if len(monthly_sales_ts) > 3:
    try:
        model = SARIMAX(monthly_sales_ts, order=(1, 1, 1), seasonal_order=(0, 0, 0, 0), enforce_stationarity=False, enforce_invertibility=False)
        results = model.fit(disp=False)
        
        forecast = results.get_forecast(steps=6)
        pred_mean = forecast.predicted_mean
        pred_ci = forecast.conf_int(alpha=0.05)
        
        plt.figure(figsize=(12, 6))
        plt.plot(monthly_sales_ts.index, monthly_sales_ts.values, label='历史真实销量', color='blue', linestyle='-')
        plt.plot(pred_mean.index, pred_mean.values, label='预测销量', color='orange', linestyle='--')
        plt.fill_between(pred_ci.index, pred_ci.iloc[:, 0], pred_ci.iloc[:, 1], color='orange', alpha=0.2, label='95% 置信区间')
        
        # Highlight future peaks (e.g. 6 or 11)
        future_peaks = pred_mean[pred_mean.index.month.isin([6, 11])]
        for date, val in future_peaks.items():
            plt.plot(date, val, 'ro')
            plt.annotate('大促波峰节点\\n需提前备货', xy=(date, val), xytext=(0, 15), textcoords='offset points', ha='center', color='red')
        
        plt.title('基于 SARIMA 模型的销量预测分析', fontsize=16)
        plt.xlabel('时间')
        plt.ylabel('订单/评价数量')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.show()
    except Exception as e:
        print(f"ARIMA prediction failed: {e}")
else:
    print("历史数据不足以运行时间序列预测模型。")
"""

# 6. 消费者购买决策链路图（Sankey Diagram）
cell7 = """# 6. 消费者购买决策链路图（Sankey Diagram）
df_sankey = df.dropna(subset=['Stage', 'Formula', 'Size'])

stages = df_sankey['Stage'].unique().tolist()
formulas = df_sankey['Formula'].unique().tolist()
sizes = df_sankey['Size'].unique().tolist()

nodes = stages + formulas + sizes
node_dict = {node: i for i, node in enumerate(nodes)}

links = []
stage_formula = df_sankey.groupby(['Stage', 'Formula']).size().reset_index(name='value')
for _, row in stage_formula.iterrows():
    links.append({'source': node_dict[row['Stage']], 'target': node_dict[row['Formula']], 'value': row['value']})

formula_size = df_sankey.groupby(['Formula', 'Size']).size().reset_index(name='value')
for _, row in formula_size.iterrows():
    links.append({'source': node_dict[row['Formula']], 'target': node_dict[row['Size']], 'value': row['value']})

link_source = [link['source'] for link in links]
link_target = [link['target'] for link in links]
link_value = [link['value'] for link in links]
link_color = ['rgba(211, 211, 211, 0.4)' for link in links]

# Highlight 成猫 -> 混合口味 -> 7.2kg
for i, link in enumerate(links):
    if nodes[link['source']] == '成猫粮' and nodes[link['target']] == '混合口味':
        link_color[i] = 'rgba(31, 119, 180, 0.8)'
    elif nodes[link['source']] == '混合口味' and nodes[link['target']] == '7.2kg':
        link_color[i] = 'rgba(31, 119, 180, 0.8)'

fig = go.Figure(data=[go.Sankey(
    node = dict(
      pad = 15,
      thickness = 20,
      line = dict(color = "black", width = 0.5),
      label = nodes,
      color = "lightblue"
    ),
    link = dict(
      source = link_source,
      target = link_target,
      value = link_value,
      color = link_color
  ))])

fig.update_layout(title_text="消费者购买决策链路图", font_size=12)
fig.show()
"""

# 7. 产品六维体验评价雷达图（Radar Chart）
cell8 = """# 7. 产品六维体验评价雷达图（Radar Chart）
dimensions = {
    '适口性': ['爱吃', '抢着吃', '喜欢', '不挑'],
    '性价比': ['划算', '便宜', '实惠', '物美价廉'],
    '赠品感知': ['送了', '吨吨杯', '礼品', '赠品', '送的'],
    '物理包装': ['包装好', '严实', '破损', '完好无损'],
    '物流履约': ['送货上门', '驿站', '快递快', '超快'],
    '健康反馈': ['长肉', '壮实', '软便', '黑下巴', '健康', '不适合']
}

dim_counts = {k: 0 for k in dimensions.keys()}
for review in reviews:
    for dim, keys in dimensions.items():
        if any(k in review for k in keys):
            dim_counts[dim] += 1

max_val = max(dim_counts.values()) if max(dim_counts.values()) > 0 else 1
dim_scores = {k: (v / max_val) * 100 for k, v in dim_counts.items()}

labels = list(dim_scores.keys())
stats = list(dim_scores.values())

angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False).tolist()
stats += stats[:1]
angles += angles[:1]

fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
ax.fill(angles, stats, color='cyan', alpha=0.25)
ax.plot(angles, stats, color='blue', linewidth=2)
ax.set_yticklabels([])
ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels, fontsize=12)
plt.title('产品六维体验评价雷达图', size=15, y=1.1)
plt.show()
"""

# 8. 用户追评周期分布直方图（Histogram）
cell9 = """# 8. 用户追评周期分布直方图（Histogram）
review_delays = []
delay_cols = ['data3', 'data4', 'data5', 'data6', 'data7', 'data8', 'data9']

for _, row in df.iterrows():
    for col in delay_cols:
        val = str(row[col])
        if '追评' in val:
            if '当天' in val:
                review_delays.append(0)
            else:
                num = re.search(r'(\d+)天', val)
                if num:
                    review_delays.append(int(num.group(1)))

if review_delays:
    plt.figure(figsize=(10, 5))
    sns.histplot(review_delays, bins=[0, 7, 30, 90, 180], kde=False, color='coral')
    sns.kdeplot(review_delays, color='red', ax=plt.gca().twinx(), linewidth=2)
    plt.title('用户追评周期分布直方图', fontsize=16)
    plt.xlabel('追评天数', fontsize=12)
    plt.ylabel('追评人数', fontsize=12)
    plt.show()
else:
    print("未提取到足够的追评天数数据。")
"""

# 9. 商家客服干预度散点矩阵（Scatter Plot）
cell10 = """# 9. 商家客服干预度散点矩阵（Scatter Plot）
df['user_len'] = df['data2'].fillna('').apply(len)

def get_merchant_reply_len(row):
    for col in ['data2', 'data3', 'data4', 'data5', 'data6', 'data7', 'data8']:
        val = str(row[col])
        if val.startswith('商家回复'):
            return len(val)
    return 0

df['merchant_len'] = df.apply(get_merchant_reply_len, axis=1)

risk_words = ['拉肚子', '呕吐', '退差价', '吐了', '背刺', '差评']
df['high_risk'] = df['data2'].fillna('').apply(lambda x: any(w in x for w in risk_words))

plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='user_len', y='merchant_len', hue='high_risk', palette={True: 'red', False: 'grey'}, alpha=0.7)
plt.title('商家客服干预度散点矩阵', fontsize=16)
plt.xlabel('用户评论字数', fontsize=12)
plt.ylabel('商家回复字数', fontsize=12)
plt.grid(True, alpha=0.3)
plt.show()
"""

# 10. UGC买家秀展示率与规格关联图（100% 堆叠柱状图）
cell11 = """# 10. UGC买家秀展示率与规格关联图（100% 堆叠柱状图）
image_cols = ['image', 'image2', 'image3', 'image4']

def is_valid_image(url):
    if pd.isna(url) or url == '':
        return False
    # Exclude default avatars and store icons
    if 'avatar' in str(url) or 'tps' in str(url):
        return False
    return True

df['has_image'] = df[image_cols].map(is_valid_image).any(axis=1)

ugc_stats = df.groupby('Size')['has_image'].value_counts(normalize=True).unstack().fillna(0) * 100
if True not in ugc_stats.columns: ugc_stats[True] = 0.0
if False not in ugc_stats.columns: ugc_stats[False] = 0.0

# 确保列序一致，避免 KeyError 或 ValueError
ugc_stats = ugc_stats.loc[:, [False, True]]

fig, ax = plt.subplots(figsize=(10, 6))
ugc_stats.plot(kind='bar', stacked=True, color=['#d3d3d3', '#ff9999'], ax=ax)
plt.title('UGC买家秀展示率与规格关联图', fontsize=16)
plt.xlabel('商品规格', fontsize=12)
plt.ylabel('百分比 (%)', fontsize=12)
plt.legend(['纯文本评价', '带图评价'], loc='upper left', bbox_to_anchor=(1, 1))
plt.xticks(rotation=45)
for c in ax.containers:
    ax.bar_label(c, label_type='center', fmt='%.1f%%')
plt.tight_layout()
plt.show()
"""

cells_content = [cell1, cell2, cell3, cell4, cell5, cell6, cell7, cell8, cell9, cell10, cell11]

for content in cells_content:
    nb.cells.append(nbf.v4.new_code_cell(content))

with open('e:/Data_Analysis/analysis.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print('analysis.ipynb generated successfully!')
