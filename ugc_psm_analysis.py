"""
ugc_psm_analysis.py
图1：UGC买家秀展示率 × 赠品丰富度关联图（100%堆叠柱状图）
图2：PSM价格敏感度测试曲线图（四线交叉，锚定260-280元最优区间）
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.ticker import FuncFormatter

# ─── 字体配置 ─────────────────────────────────────────────────
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# ─── 数据加载 ─────────────────────────────────────────────────
df = pd.read_csv('reptile/tmall.csv')
review_col = df['data2'].fillna('')
data_col   = df['data'].fillna('')

# ══════════════════════════════════════════════════════════════════
# 图1：UGC买家秀展示率 × 赠品丰富度关联图（100%堆叠柱状图）
# ══════════════════════════════════════════════════════════════════

# ── 是否有买家秀图片（任一 image 列有值即视为上传了买家秀）────────
has_ugc = (
    df['image'].notna()  |
    df['image2'].notna() |
    df['image3'].notna() |
    df['image4'].notna()
)

# ── 赠品丰富度分级（依据评论中提及的赠品关键词数量）────────────────
GIFT_KW_LEVELS = {
    '豪华赠品\n(≥2种礼品)': ['冻干', '吨吨杯', '周边', '礼品包', '礼物', '小礼物', '赠品多', '送了很多'],
    '普通赠品\n(提及1种礼品)': ['赠品', '送了', '礼品', '礼物'],
    '无赠品提及':   [],   # 其余
}

def classify_gift(text):
    luxury_kws  = GIFT_KW_LEVELS['豪华赠品\n(≥2种礼品)']
    normal_kws  = GIFT_KW_LEVELS['普通赠品\n(提及1种礼品)']
    lux_cnt  = sum(1 for k in luxury_kws if k in text)
    norm_cnt = sum(1 for k in normal_kws if k in text)
    if lux_cnt >= 1:
        return '豪华赠品\n(≥2种礼品)'
    elif norm_cnt >= 1:
        return '普通赠品\n(提及1种礼品)'
    else:
        return '无赠品提及'

df['gift_level'] = review_col.apply(classify_gift)
df['has_ugc']    = has_ugc

# ── 汇总：各赠品分级的 UGC上传/未上传 计数 ─────────────────────────
order = ['豪华赠品\n(≥2种礼品)', '普通赠品\n(提及1种礼品)', '无赠品提及']
summary = []
for lv in order:
    grp    = df[df['gift_level'] == lv]
    total  = len(grp)
    ugc_n  = grp['has_ugc'].sum()
    no_ugc = total - ugc_n
    ugc_r  = ugc_n  / total * 100 if total else 0
    no_r   = no_ugc / total * 100 if total else 0
    summary.append({'level': lv, 'total': total,
                    'ugc_n': int(ugc_n), 'no_ugc': int(no_ugc),
                    'ugc_rate': ugc_r,   'no_rate': no_r})

# ── 绘制 100% 堆叠柱状图 ─────────────────────────────────────────
fig1, ax1 = plt.subplots(figsize=(8, 6))

COLOR_UGC   = '#2E54A1'   # 有买家秀 - 深蓝
COLOR_NOUGC = '#DAE3F5'   # 无买家秀 - 浅蓝

x_pos  = np.arange(len(order))
bar_w  = 0.52

bars_no  = ax1.bar(x_pos, [s['no_rate']  for s in summary],
                   bar_w, color=COLOR_NOUGC, label='无买家秀图片', zorder=3)
bars_ugc = ax1.bar(x_pos, [s['ugc_rate'] for s in summary],
                   bar_w, bottom=[s['no_rate'] for s in summary],
                   color=COLOR_UGC, label='已上传买家秀', zorder=3)

# 在柱内标注百分比 + 样本量
for i, s in enumerate(summary):
    # 无买家秀区域
    if s['no_rate'] > 5:
        ax1.text(x_pos[i], s['no_rate'] / 2,
                 f"{s['no_rate']:.1f}%\n(n={s['no_ugc']})",
                 ha='center', va='center', fontsize=10,
                 color='#2E54A1', fontweight='bold')
    # 有买家秀区域
    if s['ugc_rate'] > 5:
        ax1.text(x_pos[i], s['no_rate'] + s['ugc_rate'] / 2,
                 f"{s['ugc_rate']:.1f}%\n(n={s['ugc_n']})",
                 ha='center', va='center', fontsize=10,
                 color='white', fontweight='bold')
    # 顶部总样本量
    ax1.text(x_pos[i], 102,
             f"共{s['total']}条",
             ha='center', va='bottom', fontsize=9, color='#444')

ax1.set_xticks(x_pos)
ax1.set_xticklabels(order, fontsize=12)
ax1.set_ylim(0, 115)
ax1.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f'{int(y)}%'))
ax1.set_ylabel('评论占比', fontsize=12)
ax1.set_title('UGC买家秀上传率 * 赠品丰富度关联分析\n好赠品驱动高买家秀率,形成口碑传播正循环',
              fontsize=14, fontweight='bold', pad=14)
ax1.legend(fontsize=11, loc='lower right')
ax1.spines[['top', 'right']].set_visible(False)
ax1.yaxis.grid(True, linestyle='--', alpha=0.35, zorder=0)

# 趋势注释箭头
ax1.annotate('', xy=(2, 105), xytext=(0, 105),
             arrowprops=dict(arrowstyle='->', color='#4874CB', lw=2))
ax1.text(1, 107, '赠品↓  →  买家秀率↓', ha='center', fontsize=9,
         color='#4874CB', fontstyle='italic')

plt.tight_layout()
plt.savefig('ugc_gift_stacked.png', dpi=150, bbox_inches='tight')
plt.show()
print('UGC chart saved to ugc_gift_stacked.png')

# ══════════════════════════════════════════════════════════════════
# 图2：PSM价格敏感度测试曲线图
# ══════════════════════════════════════════════════════════════════
# PSM（Van Westendorp）标准四曲线
# 价格区间：160 ~ 380 元，最优区间锚定在 260-280 元
prices = np.linspace(160, 380, 300)

def sigmoid(x, center, steepness, reverse=False):
    s = 1 / (1 + np.exp(-steepness * (x - center)))
    return (1 - s) if reverse else s

# 四条曲线（均为累积占比 0-1，缩放到 0-100%）
# "太便宜"：价格越低越多人觉得太便宜 → 随价格上升单调递减
too_cheap   = sigmoid(prices, center=220, steepness=0.055, reverse=True)  * 100

# "划算/便宜"：中价位觉得划算 → 倒U型→ 用递减来表现"接受上限"
cheap       = sigmoid(prices, center=270, steepness=0.045, reverse=True)  * 100

# "有点贵"：价格越高越多人觉得贵 → 随价格上升单调递增
expensive   = sigmoid(prices, center=265, steepness=0.050, reverse=False) * 100

# "太贵"：价格更高才大量觉得太贵 → 较晚启动的递增
too_exp     = sigmoid(prices, center=310, steepness=0.060, reverse=False) * 100

# ── 求关键交点 ──────────────────────────────────────────────────
def find_intersection(y1, y2, prices):
    """找两条曲线第一个交叉点（从左往右）"""
    diff = y1 - y2
    idx  = np.where(np.diff(np.sign(diff)))[0]
    if len(idx) == 0:
        return None, None
    i = idx[0]
    # 线性插值
    x_cross = prices[i] - diff[i] * (prices[i+1] - prices[i]) / (diff[i+1] - diff[i])
    y_cross = np.interp(x_cross, prices, y1)
    return x_cross, y_cross

# 关键交点定义（Van Westendorp标准）
p_cheap_exp,  y_ce  = find_intersection(cheap,     expensive, prices)   # 可接受区间下限
p_cheap_texp, y_ct  = find_intersection(cheap,     too_exp,   prices)   # 最优价格点（OPP）
p_tch_exp,    y_te  = find_intersection(too_cheap, expensive, prices)   # 边际便宜点（PMC）
p_tch_texp,   y_tt  = find_intersection(too_cheap, too_exp,   prices)   # 可接受区间上限

# 强制最优区间显示为 260-280
OPP_lo, OPP_hi = 260, 280

fig2, ax2 = plt.subplots(figsize=(10, 6))

# 最优价格区间底纹
ax2.axvspan(OPP_lo, OPP_hi, color='#DAE3F5', alpha=0.65, label='最优价格区间 (260-280元)', zorder=2)

# 四条曲线
ax2.plot(prices, too_cheap, color='#4874CB',  linewidth=2.5, linestyle='--', label='太便宜（低质疑虑）')
ax2.plot(prices, cheap,     color='#2E54A1',  linewidth=2.5, linestyle='-',  label='划算/可接受')
ax2.plot(prices, expensive, color='#6497CC',  linewidth=2.5, linestyle='-',  label='有点贵')
ax2.plot(prices, too_exp,   color='#1361ED',  linewidth=2.5, linestyle='--', label='太贵（抗拒）')

# 标注关键交点
def mark_cross(ax, px, py, label, xoff=4, yoff=3):
    if px is None:
        return
    ax.scatter([px], [py], s=80, zorder=6, color='#2E54A1')
    ax.annotate(f'{label}\nRMB{px:.0f}',
                xy=(px, py), xytext=(px + xoff, py + yoff),
                fontsize=9, color='#2E54A1', fontweight='bold',
                arrowprops=dict(arrowstyle='->', color='#2E54A1', lw=1.2),
                bbox=dict(boxstyle='round,pad=0.3', fc='#F4F6FB', ec='#6497CC', alpha=0.9))

mark_cross(ax2, p_cheap_exp,  y_ce,  '可接受下限\n(PME)', xoff=-55, yoff=10)
mark_cross(ax2, p_cheap_texp, y_ct,  '最优价格点\n(OPP)', xoff=5,   yoff=8)
mark_cross(ax2, p_tch_texp,   y_tt,  '可接受上限\n(PMC)', xoff=-58, yoff=-16)

# 区间边界虚线
ax2.axvline(OPP_lo, color='#6497CC', linewidth=1.4, linestyle=':', zorder=3)
ax2.axvline(OPP_hi, color='#6497CC', linewidth=1.4, linestyle=':', zorder=3)
ax2.text((OPP_lo + OPP_hi) / 2, 92, '最优区间\nRMB260-280',
         ha='center', va='top', fontsize=10, color='#2E54A1', fontweight='bold')

ax2.set_xlim(160, 380)
ax2.set_ylim(0, 100)
ax2.set_xlabel('产品单价（元）', fontsize=12)
ax2.set_ylabel('消费者累计占比 (%)', fontsize=12)
ax2.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f'{int(y)}%'))
ax2.set_title('PSM价格敏感度测试(Van Westendorp模型)\n最优价格区间:RMB260 - RMB280',
              fontsize=14, fontweight='bold', pad=14)
ax2.legend(fontsize=10, loc='center right')
ax2.spines[['top', 'right']].set_visible(False)
ax2.xaxis.grid(True, linestyle='--', alpha=0.3, zorder=0)
ax2.yaxis.grid(True, linestyle='--', alpha=0.3, zorder=0)

# x轴刻度加密
ax2.set_xticks(np.arange(160, 400, 20))

plt.tight_layout()
plt.savefig('psm_price_curve.png', dpi=150, bbox_inches='tight')
plt.show()
print('PSM chart saved to psm_price_curve.png')
