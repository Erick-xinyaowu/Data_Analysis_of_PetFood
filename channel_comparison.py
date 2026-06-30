"""
channel_comparison.py
渠道满意度对比分析图
对比：官方预售 vs 头部直播（李佳琦等达人直播间）
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

# ─── 字体配置 ─────────────────────────────────────────────────
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# ─── 数据加载 ─────────────────────────────────────────────────
df = pd.read_csv('reptile/tmall.csv')
reviews_col = df['data2'].fillna('')

# ─── 渠道分类关键词 ───────────────────────────────────────────
# 提及"预售/定金/尾款/活动机制/背刺"等 → 归为「官方预售」用户视角
PRESALE_KW  = ['预售', '定金', '尾款', '机制', '活动', '预付']
# 提及"直播间/李佳琦/达人/主播" → 归为「头部直播」用户视角
LIVE_KW     = ['直播间', '李佳琦', '直播', '主播', '达人']

def classify(text):
    if any(k in text for k in LIVE_KW):
        return 'live'
    if any(k in text for k in PRESALE_KW):
        return 'presale'
    return None

df['channel'] = reviews_col.apply(classify)
df_live    = df[df['channel'] == 'live'].copy()
df_presale = df[df['channel'] == 'presale'].copy()

# ─── 满意度维度词典 ───────────────────────────────────────────
# 每个维度分为 positive 和 negative 两组词
DIMS = {
    '价格感知':  {'pos': ['划算', '便宜', '实惠', '超值', '值'], 'neg': ['贵', '差价', '背刺', '涨价', '亏']},
    '赠品满意': {'pos': ['赠品', '送了', '礼品', '冻干', '小礼物', '周边'], 'neg': ['送的少', '没有赠品', '赠品少', '缩水']},
    '产品质量': {'pos': ['质量好', '品质', '正品', '新鲜', '干净'], 'neg': ['假货', '不新鲜', '质量差', '有问题']},
    '物流体验': {'pos': ['顺丰', '送货上门', '快递快', '准时', '超快'], 'neg': ['驿站', '快递柜', '自己搬', '未上门', '慢']},
    '客服服务': {'pos': ['客服好', '回复快', '态度好', '服务周到', '耐心'], 'neg': ['不回复', '态度差', '敷衍', '客服差']},
    '适口性':   {'pos': ['爱吃', '抢着吃', '喜欢', '适口', '好吃'], 'neg': ['不吃', '不喜欢', '挑食', '拒食']},
}

def score_group(group_reviews, dims):
    """对一个渠道的评论按维度计算净满意度（正 - 负）分，归一化到 0-100。"""
    scores = {}
    n = len(group_reviews)
    if n == 0:
        return {k: 50 for k in dims}   # 无数据时居中
    for dim, kws in dims.items():
        pos_cnt = group_reviews.apply(lambda t: any(k in t for k in kws['pos'])).sum()
        neg_cnt = group_reviews.apply(lambda t: any(k in t for k in kws['neg'])).sum()
        # 净满意度率：(正 - 负) / n，映射到 0-100 区间
        net = (pos_cnt - neg_cnt) / n
        scores[dim] = round(max(0, min(100, 50 + net * 100)), 1)
    return scores

scores_live    = score_group(df_live['data2'].fillna(''),    DIMS)
scores_presale = score_group(df_presale['data2'].fillna(''), DIMS)

labels  = list(DIMS.keys())
vals_live    = [scores_live[d]    for d in labels]
vals_presale = [scores_presale[d] for d in labels]

n_cnt_live    = len(df_live)
n_cnt_presale = len(df_presale)

# ═══════════════════════════════════════════════════════════════
# 图 1：雷达图（六维满意度对比）
# ═══════════════════════════════════════════════════════════════
N = len(labels)
angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
# 闭合多边形
vals_live_r    = vals_live    + vals_live[:1]
vals_presale_r = vals_presale + vals_presale[:1]
angles_r       = angles       + angles[:1]

fig_radar, ax_r = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
ax_r.set_theta_offset(np.pi / 2)
ax_r.set_theta_direction(-1)

# 绘制
ax_r.fill(angles_r, vals_live_r,    color='#1361ED', alpha=0.20)
ax_r.fill(angles_r, vals_presale_r, color='#2E54A1', alpha=0.20)
ax_r.plot(angles_r, vals_live_r,    color='#1361ED', linewidth=2.5, marker='o', markersize=6, label=f'头部直播（n={n_cnt_live}）')
ax_r.plot(angles_r, vals_presale_r, color='#2E54A1', linewidth=2.5, marker='s', markersize=6, label=f'官方预售（n={n_cnt_presale}）')

# 轴刻度与标签
ax_r.set_xticks(angles)
ax_r.set_xticklabels(labels, fontsize=13)
ax_r.set_ylim(0, 100)
ax_r.set_yticks([25, 50, 75, 100])
ax_r.set_yticklabels(['25', '50', '75', '100'], fontsize=9, color='#6497CC')
ax_r.yaxis.grid(True, linestyle='--', alpha=0.5, color='#DAE3F5')
ax_r.xaxis.grid(True, linestyle='--', alpha=0.3, color='#DAE3F5')

# 在雷达点上标数字
# 各维度数值标签的径向偏移量（正=向外，负=向内），可按需调整以避免遮挡
live_offsets    = {dim: -12 for dim in labels}   # 头部直播默认偏移
presale_offsets = {dim: 6 for dim in labels}  # 官方预售默认偏移


for angle, vl, vp, dim in zip(angles, vals_live, vals_presale, labels):
    ax_r.text(angle, vl + live_offsets[dim],    f'{vl}',  ha='center', fontsize=9,  color='#1361ED', fontweight='bold')
    ax_r.text(angle, vp + presale_offsets[dim], f'{vp}',  ha='center', fontsize=9,  color='#2E54A1', fontweight='bold')

ax_r.legend(loc='upper right', bbox_to_anchor=(1.3, 1.12), fontsize=11)
ax_r.set_title('推广渠道满意度对比雷达图\n官方预售 vs 头部直播', fontsize=15, pad=25, fontweight='bold')

plt.tight_layout()
plt.savefig('channel_radar.png', dpi=150, bbox_inches='tight')
plt.show()
print('Radar chart saved to channel_radar.png')

# ═══════════════════════════════════════════════════════════════
# 图 2：分组双柱图（横向对比每个维度）
# ═══════════════════════════════════════════════════════════════
x = np.arange(N)
width = 0.35

fig_bar, ax_b = plt.subplots(figsize=(11, 6))
bars1 = ax_b.bar(x - width/2, vals_live,    width, label=f'头部直播（n={n_cnt_live}）',    color='#1361ED', alpha=0.85, edgecolor='white')
bars2 = ax_b.bar(x + width/2, vals_presale, width, label=f'官方预售（n={n_cnt_presale}）', color='#2E54A1', alpha=0.85, edgecolor='white')

# 数值标注
for bar in bars1:
    ax_b.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.2,
              f'{bar.get_height():.0f}', ha='center', va='bottom', fontsize=10, color='#1361ED', fontweight='bold')
for bar in bars2:
    ax_b.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.2,
              f'{bar.get_height():.0f}', ha='center', va='bottom', fontsize=10, color='#2E54A1', fontweight='bold')

# 基准线（满意度中立 = 50）
ax_b.axhline(50, color='#6497CC', linestyle='--', alpha=0.6, linewidth=1)
ax_b.text(N - 0.5, 51.5, '中立基准 50', fontsize=9, color='#6497CC')

ax_b.set_xticks(x)
ax_b.set_xticklabels(labels, fontsize=12)
ax_b.set_ylim(0, 115)
ax_b.set_ylabel('净满意度得分 (0-100)', fontsize=12)
ax_b.set_title('推广渠道满意度对比（分组双柱图）\n官方预售 vs 头部直播', fontsize=15, fontweight='bold')
ax_b.legend(fontsize=11)
ax_b.spines[['top', 'right']].set_visible(False)
ax_b.yaxis.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.savefig('channel_bar.png', dpi=150, bbox_inches='tight')
plt.show()
print('Bar chart saved to channel_bar.png')

# ═══════════════════════════════════════════════════════════════
# 图 3：差值瀑布图（直播 - 预售，突出口碑落差）
# ═══════════════════════════════════════════════════════════════
diffs = [vl - vp for vl, vp in zip(vals_live, vals_presale)]
colors_diff = ['#1361ED' if d > 0 else '#2E54A1' for d in diffs]

fig_wf, ax_w = plt.subplots(figsize=(10, 5))
bars_w = ax_w.barh(labels, diffs, color=colors_diff, edgecolor='white', height=0.55)
ax_w.axvline(0, color='#6497CC', linewidth=1.2)
for bar, d in zip(bars_w, diffs):
    sign = '+' if d >= 0 else ''
    ax_w.text(d + (1 if d >= 0 else -1), bar.get_y() + bar.get_height()/2,
              f'{sign}{d:.1f}', va='center', ha='left' if d >= 0 else 'right',
              fontsize=11, fontweight='bold',
              color='#1361ED' if d >= 0 else '#2E54A1')

red_patch  = mpatches.Patch(color='#1361ED', label='头部直播更优')
blue_patch = mpatches.Patch(color='#2E54A1', label='官方预售更优')
ax_w.legend(handles=[red_patch, blue_patch], fontsize=11)
ax_w.set_xlabel('满意度差值（直播 − 预售）', fontsize=12)
ax_w.set_title('渠道口碑落差分析（瀑布差值图）\n正值代表直播间体验更优，负值代表官方预售更优', fontsize=14, fontweight='bold')
ax_w.spines[['top', 'right']].set_visible(False)
ax_w.xaxis.grid(True, linestyle='--', alpha=0.3, color='#6497CC')

plt.tight_layout()
plt.savefig('channel_waterfall.png', dpi=150, bbox_inches='tight')
plt.show()
print('Waterfall chart saved to channel_waterfall.png')
print('\n=== 样本量摘要 ===')
print(f'头部直播相关评论: {n_cnt_live} 条')
print(f'官方预售相关评论: {n_cnt_presale} 条')
print('\n=== 各维度净满意度得分 ===')
print(f"{'维度':<12} {'头部直播':>8} {'官方预售':>8} {'差值':>6}")
for dim in labels:
    vl, vp = scores_live[dim], scores_presale[dim]
    print(f"{dim:<12} {vl:>8.1f} {vp:>8.1f} {vl-vp:>+6.1f}")
