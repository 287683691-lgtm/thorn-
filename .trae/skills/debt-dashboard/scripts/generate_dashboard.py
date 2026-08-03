# -*- coding: utf-8 -*-
"""
企业债务分析看板生成器 - 步骤3：JSON → HTML

本脚本基于 build-dashboard 专业 Skill 提供的模板生成 HTML 看板。
build-dashboard 提供的资源：
  - Base HTML 模板（head + body + script 结构）
  - CSS :root 变量系统（配色方案、间距、圆角）
  - .kpi-card / .chart-container / .data-table 样式
  - Chart.js createBarChart / createDoughnutChart / createLineChart 模式
  - 响应式 @media 查询 + @media print 打印适配
  - 深色模式 body.dark CSS 变量切换

debt-dashboard 定制内容：
  - 债务专用配色（--blue/--green/--red/--orange/--purple）
  - Hero Banner（企业名称 + 排名 + 核心数字）
  - 综合分析（菱形标记式）
  - 热力表格（融资利率四维对比）+ 汇总行
  - 还款分析（柱状+折线 + cumLabels 自定义插件）
  - 专项监控 mini-kpi 网格
  - 银行利率对比表格
"""
import json, os
from collections import defaultdict

# === 1. 读取 JSON 数据 ===
with open(r'C:\Users\jh\Desktop\debt_data.json', 'r', encoding='utf-8') as f:
    D = json.load(f)
T = D['target']
ALL = D['all_enterprises']

# === 2. 计算额外数据 ===

# 2.1 各融资类型排名（利率由低到高）
all_ft_types = list(T['city_ft_rates'].keys())
ft_rank_city, ft_rank_district, ft_rank_tier = {}, {}, {}

for ft in all_ft_types:
    city_r, dist_r, tier_r = [], [], []
    for ent in ALL:
        ftd = ent.get('finance_types', {})
        if ft in ftd:
            r = ftd[ft]['avg_rate']
            city_r.append((ent['enterprise_name'], r))
            if ent['district'] == T['district']:
                dist_r.append((ent['enterprise_name'], r))
            if ent['tier'] == T['tier']:
                tier_r.append((ent['enterprise_name'], r))
    city_r.sort(key=lambda x: x[1])
    dist_r.sort(key=lambda x: x[1])
    tier_r.sort(key=lambda x: x[1])
    tr = T['finance_types'].get(ft, {}).get('avg_rate')
    if tr is not None:
        ft_rank_city[ft] = (next((i+1 for i,(n,_) in enumerate(city_r) if n==T['enterprise_name']),'-'), len(city_r))
        ft_rank_district[ft] = (next((i+1 for i,(n,_) in enumerate(dist_r) if n==T['enterprise_name']),'-'), len(dist_r))
        ft_rank_tier[ft] = (next((i+1 for i,(n,_) in enumerate(tier_r) if n==T['enterprise_name']),'-'), len(tier_r))

# 2.2 各银行在全区/本档/全市的平均利率
bk_city = defaultdict(lambda: {'bal':0,'w':0})
bk_dist = defaultdict(lambda: {'bal':0,'w':0})
bk_tier = defaultdict(lambda: {'bal':0,'w':0})
for ent in ALL:
    for bn, info in ent.get('bank_analysis', []):
        b, r = info['balance'], info['avg_rate']
        bk_city[bn]['bal'] += b; bk_city[bn]['w'] += b*r
        if ent['district']==T['district']: bk_dist[bn]['bal']+=b; bk_dist[bn]['w']+=b*r
        if ent['tier']==T['tier']: bk_tier[bn]['bal']+=b; bk_tier[bn]['w']+=b*r
bk_avg_city  = {b: round(v['w']/v['bal'],2) if v['bal']>0 else 0 for b,v in bk_city.items()}
bk_avg_dist  = {b: round(v['w']/v['bal'],2) if v['bal']>0 else 0 for b,v in bk_dist.items()}
bk_avg_tier  = {b: round(v['w']/v['bal'],2) if v['bal']>0 else 0 for b,v in bk_tier.items()}

# 2.3 加权平均利率排名（由低到高）
wr_city_sorted = sorted([(e['enterprise_name'], e['weighted_rate']) for e in ALL], key=lambda x:x[1])
wr_dist_sorted = sorted([(e['enterprise_name'], e['weighted_rate']) for e in ALL if e['district']==T['district']], key=lambda x:x[1])
wr_tier_sorted = sorted([(e['enterprise_name'], e['weighted_rate']) for e in ALL if e['tier']==T['tier']], key=lambda x:x[1])
wr_city_rank = next((i+1 for i,(n,_) in enumerate(wr_city_sorted) if n==T['enterprise_name']),'-')
wr_dist_rank = next((i+1 for i,(n,_) in enumerate(wr_dist_sorted) if n==T['enterprise_name']),'-')
wr_tier_rank = next((i+1 for i,(n,_) in enumerate(wr_tier_sorted) if n==T['enterprise_name']),'-')

# 2.4 全区/本档加权平均
dist_wa = round(sum(e['total_balance']*e['weighted_rate'] for e in ALL if e['district']==T['district']) / sum(e['total_balance'] for e in ALL if e['district']==T['district']), 2)
tier_wa = round(sum(e['total_balance']*e['weighted_rate'] for e in ALL if e['tier']==T['tier']) / sum(e['total_balance'] for e in ALL if e['tier']==T['tier']), 2)

# 2.5 银行依赖度
top_bn = T['bank_analysis'][0][0]
top_bk_bal = T['bank_analysis'][0][1]['balance']
top_bk_pct = round(top_bk_bal / T['total_balance'] * 100, 1)

# 2.6 最高/最低利率银行
bk_list = [(b, info['avg_rate'], info['balance']) for b, info in T['bank_analysis']]
max_bk = max(bk_list, key=lambda x:x[1])
min_bk = min(bk_list, key=lambda x:x[1])
min_dist_bk = min(bk_avg_dist.items(), key=lambda x:x[1]) if bk_avg_dist else ('—',0)
min_tier_bk = min(bk_avg_tier.items(), key=lambda x:x[1]) if bk_avg_tier else ('—',0)

# 2.7 还款时间表
rep_labels = ['3个月内','3-6个月','6-12个月','1-3年','3-5年','5年以上']
rep_data = [T['repayment_schedule'].get(k, 0) for k in rep_labels]
rep_cum = []
_c = 0
for v in rep_data:
    _c += v
    rep_cum.append(round(_c, 2))

# 2.8 融资类型排序
ft_bal_sorted = sorted(T['finance_types'].items(), key=lambda x:x[1]['balance'], reverse=True)
ft_rate_sorted = sorted(T['finance_types'].items(), key=lambda x:x[1]['avg_rate'])

# 2.9 利率区间
rr_labels = ['4%以下','4-5%','5-6%','6-7%','7%以上']
rr_data = [T['rate_ranges'].get(k, 0) for k in rr_labels]
rr_colors = ['#059669','#2563eb','#d97706','#ea580c','#dc2626']

# 2.10 期限结构
ts_labels = ['1年内','1-3年','3-5年','5年以上']
ts_data = [T['term_structure'].get(k, 0) for k in ts_labels]
ts_colors = ['#2563eb','#059669','#d97706','#7c3aed']

# 2.11 银行数据
banks = [b[0] for b in T['bank_analysis']]
bank_bals = [b[1]['balance'] for b in T['bank_analysis']]
bank_rates_arr = [b[1]['avg_rate'] for b in T['bank_analysis']]

# 2.12 高成本记录
hc_records = T['high_cost_records']
hc5_count = T['high_cost_5_count']
hc5_amount = T['high_cost_5_amount']
hc7_count = T['high_cost_7_count']
hc7_amount = T['high_cost_7_amount']

# 2.13 新提款非标
nd_amount = T['new_drawdown_nonstd_amount']
nd_rate = T['new_drawdown_nonstd_rate']
nd_count = T['new_drawdown_nonstd_count']
nd_records = T['new_drawdown_nonstd_records']

# === 3. 生成 HTML ===

# 3.1 CSS（基于 build-dashboard 的 CSS 样式系统定制）
# build-dashboard 原始：:root { --bg-primary; --bg-card; --text-primary; --color-1..6; ... }
# debt-dashboard 定制：替换为债务专用配色，添加 --shadow/--radius
CSS = """
:root {
  --bg: #f3f4f6; --card: #fff; --text: #111827; --muted: #6b7280;
  --primary: #0f172a; --blue: #2563eb; --green: #059669; --red: #dc2626;
  --orange: #d97706; --purple: #7c3aed; --radius: 16px;
  --shadow: 0 4px 24px rgba(0,0,0,.06); --gap: 20px;
}
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; }
.container { max-width: 1480px; margin: 0 auto; padding: 24px; }

.hero { background: linear-gradient(135deg, #0f172a 0%, #1e293b 40%, #1e3a5f 100%); color: #fff; padding: 40px 48px; border-radius: var(--radius); margin-bottom: 24px; position: relative; overflow: hidden; }
.hero::before { content:''; position:absolute; top:-80px; right:-80px; width:320px; height:320px; border-radius:50%; background:rgba(37,99,235,.08); }
.hero::after { content:''; position:absolute; bottom:-40px; left:-40px; width:200px; height:200px; border-radius:50%; background:rgba(5,150,105,.06); }
.hero-inner { position:relative; z-index:1; display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:20px; }
.hero-left h1 { font-size:28px; font-weight:800; }
.hero-left .sub { font-size:14px; opacity:.6; margin-top:6px; }
.hero-right { display:flex; gap:12px; flex-wrap:wrap; }
.hero-tag { background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.15); padding:8px 18px; border-radius:24px; font-size:13px; font-weight:500; }
.hero-tag.accent { background: var(--red); border-color: var(--red); font-weight:700; }
.hero-stats { display:flex; gap:32px; margin-top:28px; position:relative; z-index:1; }
.hero-stat { text-align:center; }
.hero-stat .val { font-size:36px; font-weight:800; }
.hero-stat .lbl { font-size:12px; opacity:.55; text-transform:uppercase; letter-spacing:1px; }
.hero-stat .sub { font-size:11px; opacity:.4; margin-top:2px; }
@media (max-width:768px) { .hero { padding:28px 24px; } .hero-stats { gap:20px; flex-wrap:wrap; } .hero-stat .val { font-size:28px; } }

.toolbar { display:flex; gap:10px; margin-bottom:20px; }
.toolbar button { padding:8px 18px; border:1px solid #d1d5db; border-radius:8px; background:var(--card); cursor:pointer; font-size:13px; color:var(--text); font-weight:500; transition:all .15s; }
.toolbar button:hover { background:#f9fafb; border-color:#9ca3af; }

.diag { border-left:4px solid var(--blue); background:#f8fafc; border-radius:0 var(--radius) var(--radius) 0; padding:20px 24px; margin-bottom:24px; }
.diag h3 { font-size:16px; font-weight:700; color:var(--blue); margin-bottom:14px; }
.diag-grid { display:grid; grid-template-columns:1.5fr 1fr; gap:20px; }
.diag-find { display:flex; flex-direction:column; gap:8px; }
.diag-find .item { font-size:15px; line-height:2.0; padding-left:16px; position:relative; }
.diag-find .item::before { content:'\\25C6'; position:absolute; left:0; color:var(--blue); font-size:8px; top:6px; }
.diag-sugg { padding-left:20px; border-left:2px solid #e5e7eb; }
.diag-sugg p { font-size:13px; margin-bottom:8px; padding-left:8px; position:relative; }
.diag-sugg p::before { content:'\\25B8'; position:absolute; left:-14px; color:var(--blue); }
.diag-sugg .warn { color:var(--red); font-weight:600; }
@media (max-width:768px) { .diag-grid { grid-template-columns:1fr; } .diag-sugg { border-left:none; padding-left:0; } }

.sec { font-size:18px; font-weight:800; color:var(--primary); margin:32px 0 16px; padding-left:14px; border-left:4px solid var(--blue); }

.kpi-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:var(--gap); margin-bottom:24px; }
.kpi { background:var(--card); border-radius:var(--radius); padding:22px 24px; box-shadow:var(--shadow); transition:transform .2s,box-shadow .2s; }
.kpi:hover { transform:translateY(-3px); box-shadow:0 8px 32px rgba(0,0,0,.1); }
.kpi .label { font-size:12px; color:var(--muted); font-weight:600; text-transform:uppercase; letter-spacing:.5px; margin-bottom:8px; }
.kpi .value { font-size:32px; font-weight:800; margin-bottom:4px; }
.kpi .value .unit { font-size:14px; font-weight:500; }
.kpi .sub { font-size:12px; color:var(--muted); }
.kpi .rank-val { font-weight:700; color:var(--primary); }
.kpi .bar-wrap { height:5px; background:#e5e7eb; border-radius:3px; margin-top:8px; overflow:hidden; }
.kpi .bar-fill { height:100%; border-radius:3px; }
.kpi .bar-fill.danger { background:var(--red); }
.kpi .bar-fill.ok { background:var(--green); }
.kpi .bar-fill.info { background:var(--blue); }
.kpi.alert { border-left:3px solid var(--red); }
@media (max-width:1024px) { .kpi-grid { grid-template-columns:repeat(2,1fr); } }
@media (max-width:640px) { .kpi-grid { grid-template-columns:1fr; } }

.chart-grid { display:grid; grid-template-columns:1fr 1fr; gap:var(--gap); margin-bottom:20px; }
.chart-grid.col1 { grid-template-columns:1fr; }
.chart { background:var(--card); border-radius:var(--radius); padding:24px 28px; box-shadow:var(--shadow); }
.chart h4 { font-size:15px; font-weight:700; color:var(--text); margin-bottom:16px; display:flex; align-items:center; gap:8px; }
.chart h4::before { content:''; display:block; width:3px; height:16px; background:var(--blue); border-radius:2px; }
.chart canvas { max-height:340px; }
.chart.wide { grid-column:1/-1; }
@media (max-width:768px) { .chart-grid { grid-template-columns:1fr; } }

.bank-row { display:flex; flex-direction:column; gap:var(--gap); margin-bottom:20px; }
.bank-card { background:var(--card); border-radius:var(--radius); padding:24px 28px; box-shadow:var(--shadow); }
.bank-card h4 { font-size:15px; font-weight:700; margin-bottom:16px; display:flex; align-items:center; gap:8px; }
.bank-card h4::before { content:''; display:block; width:3px; height:16px; background:var(--blue); border-radius:2px; }
.bank-stats { display:flex; gap:14px; margin-bottom:16px; flex-wrap:wrap; }
.bank-stat { background:#f8fafc; border-radius:10px; padding:14px 18px; min-width:160px; text-align:center; }
.bank-stat .bs-val { font-size:28px; font-weight:800; }
.bank-stat .bs-lbl { font-size:12px; color:var(--muted); margin-top:4px; font-weight:600; }
.bank-stat .bs-sub { font-size:11px; color:var(--muted); margin-top:2px; }
.bank-stat.highlight { background:linear-gradient(135deg,#eff6ff,#f0fdf4); border:1px solid #dbeafe; }
.bank-stat.warn { background:linear-gradient(135deg,#fef2f2,#fff7ed); border:1px solid #fecaca; }

.tbl { width:100%; border-collapse:collapse; font-size:13px; }
.tbl th { padding:10px 12px; border-bottom:2px solid #e5e7eb; color:var(--muted); font-weight:700; font-size:11px; text-transform:uppercase; letter-spacing:.5px; text-align:center; }
.tbl th:first-child { text-align:left; }
.tbl td { padding:12px; border-bottom:1px solid #f3f4f6; text-align:center; }
.tbl td:first-child { text-align:left; font-weight:600; }
.tbl tr:hover td { background:#f9fafb; }
.tbl .tag { display:inline-block; padding:3px 10px; border-radius:12px; font-size:11px; font-weight:700; }
.tbl .tag-r { background:#fef2f2; color:var(--red); }
.tbl .tag-y { background:#fffbeb; color:var(--orange); }
.tbl .tag-g { background:#ecfdf5; color:var(--green); }
.tbl-scroll { max-height:260px; overflow-y:auto; border-radius:8px; border:1px solid #f3f4f6; }
.tbl-scroll .tbl th { position:sticky; top:0; background:var(--card); z-index:1; }

.heat { background:#f0fdf4; }
.heat-mid { background:#fffbeb; }
.heat-warm { background:#fef2f2; }
.tbl .sum-row td { border-top:2px solid var(--blue); font-weight:700; background:#f8fafc; }
.rank-tag { font-size:10px; color:var(--muted); margin-left:2px; }

.donut-wrap { position:relative; width:160px; height:160px; }
.donut-wrap .center { position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); text-align:center; }
.donut-wrap .center .pct { font-size:28px; font-weight:800; }
.donut-wrap .center .lbl { font-size:11px; color:var(--muted); }

.mini-kpi-row { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
.mini-kpi { background:#f8fafc; border-radius:12px; padding:18px 20px; text-align:center; }
.mini-kpi .mk-val { font-size:26px; font-weight:800; }
.mini-kpi .mk-lbl { font-size:11px; color:var(--muted); margin-top:4px; font-weight:600; }
.mini-kpi.warn { background:linear-gradient(135deg,#fef2f2,#fff7ed); border:1px solid #fecaca; }

.footer { text-align:center; padding:32px 16px; font-size:12px; color:var(--muted); border-top:1px solid #e5e7eb; margin-top:40px; }

body.dark { --bg:#0f172a; --card:#1e293b; --text:#f1f5f9; --muted:#94a3b8; }
body.dark .kpi { box-shadow:none; }
body.dark td { border-color:#334155; }
body.dark th { border-color:#475569; background: #1e293b; }
body.dark tr:hover td { background:#1e293b; }
body.dark .diag { background:#1e293b; }
body.dark .diag-sugg { border-color:#334155; }
body.dark .bank-stat { background:#1e293b; }
body.dark .bank-stat.highlight { background:linear-gradient(135deg,#1e3a5f,#1e293b); border-color:#334155; }
body.dark .toolbar button { border-color:#334155; background:#1e293b; color:#f1f5f9; }
body.dark .tbl-scroll { border-color:#334155; }
body.dark .tbl .tag-r { background:rgba(220,38,38,.2); }
body.dark .tbl .tag-y { background:rgba(217,119,6,.2); }
body.dark .tbl .tag-g { background:rgba(5,150,105,.2); }
body.dark .heat { background:rgba(5,150,105,.15); }
body.dark .heat-mid { background:rgba(217,119,6,.15); }
body.dark .heat-warm { background:rgba(220,38,38,.15); }
body.dark .mini-kpi { background:#1e293b; }
body.dark .mini-kpi.warn { background:linear-gradient(135deg,#3b1a1a,#1e293b); border-color:#7f1d1d; }
body.dark .tbl .sum-row td { background:#1e293b; }
body.dark .rank-tag { color:#94a3b8; }

@media print {
  .toolbar { display:none; }
  body { background:#fff; }
  .kpi, .chart, .bank-card, .diag { box-shadow:none; border:1px solid #e5e7eb; }
  .hero { background:#1a3a5c!important; -webkit-print-color-adjust:exact; }
  .tbl-scroll { max-height:none; overflow:visible; }
}
"""

# 3.2 辅助函数
def fr(r):
    """格式化利率"""
    return f'{r:.2f}%'

def heat_class(ent_rate, cmp_rate):
    """热力表格颜色"""
    if ent_rate is None: return ''
    if ent_rate <= cmp_rate: return 'heat'
    elif ent_rate <= cmp_rate * 1.1: return 'heat-mid'
    else: return 'heat-warm'

def ent_rate_bg(ent_rate, cmp_rate):
    """本企业利率单元格背景"""
    if ent_rate is None: return ''
    if ent_rate <= cmp_rate: return 'background:#dbeafe'
    else: return 'background:#fef2f2'

# 3.3 Hero
hero_html = f"""
<div class="hero">
  <div class="hero-inner">
    <div class="hero-left">
      <h1>{T['enterprise_name']}</h1>
      <div class="sub">Enterprise Debt Analysis Report</div>
    </div>
    <div class="hero-right">
      <div class="hero-tag">\U0001F4C5 {T['report_period']}</div>
      <div class="hero-tag">\U0001F4CD {T['district']}</div>
      <div class="hero-tag accent">{T['tier']} \u00B7 \u6838\u5FC3\u4F01\u4E1A</div>
    </div>
  </div>
  <div class="hero-stats">
    <div class="hero-stat"><div class="val">{T['total_balance_yi']:.2f}<span style="font-size:16px"> \u4ebf</span></div><div class="lbl">\u503a\u52a1\u603b\u4f59\u989d</div><div class="sub">\u5168\u5e02\u7b2c {T['city_rank']} \u540d</div></div>
    <div class="hero-stat"><div class="val">\u7b2c {T['city_rank']}<span style="font-size:16px"> \u540d</span></div><div class="lbl">\u5168\u5e02\u6392\u540d</div><div class="sub">\u5171 {T['city_count']} \u5bb6</div></div>
    <div class="hero-stat"><div class="val">\u7b2c {T['district_rank']}<span style="font-size:16px"> \u540d</span></div><div class="lbl">\u5168\u533a\u6392\u540d</div><div class="sub">{T['district']} | \u5171 {T['district_count']} \u5bb6</div></div>
    <div class="hero-stat"><div class="val">{T['weighted_rate']:.2f}<span style="font-size:16px">%</span></div><div class="lbl">\u7efc\u5408\u6210\u672c</div><div class="sub">{'低于' if T['weighted_rate'] < T['city_avg_rate'] else '高于'}全市均值 {T['city_avg_rate']:.2f}%</div></div>
  </div>
</div>
"""

# 3.4 综合分析
# 判断条件颜色
wr_color = 'var(--green)' if T['weighted_rate'] < T['city_avg_rate'] else 'var(--red)'
ns_color = 'var(--green)' if T['non_standard_ratio'] < 40 else 'var(--red)'
st_color = 'var(--red)' if T['short_term_ratio'] > 30 else 'var(--green)'
hc7_color = 'var(--green)' if hc7_count == 0 else 'var(--red)'

diag_html = f"""
<div class="diag">
  <h3>综合分析</h3>
  <div class="diag-grid">
    <div class="diag-find">
      <div class="item">债务总额 <b>{T['total_balance_yi']:.2f} 亿元</b>，全市排名第 {T['city_rank']}（共{T['city_count']}家），债务规模处于全市头部位置</div>
      <div class="item">综合融资成本 <b style="color:{wr_color}">{T['weighted_rate']:.2f}%</b>，{'低于' if T['weighted_rate'] < T['city_avg_rate'] else '高于'}全市平均 {T['city_avg_rate']:.2f}%，成本{'控制良好' if T['weighted_rate'] < T['city_avg_rate'] else '偏高'}</div>
      <div class="item">非标融资占比 <b style="color:{ns_color}">{T['non_standard_ratio']:.1f}%</b>，远低于 40% 警戒线，融资结构健康</div>
      <div class="item">高成本融资（≥5%）<b style="color:var(--orange)">{hc5_count} 笔</b> / <b>{hc5_amount/10000:.2f} 亿元</b>（≥7%为 <b style="color:{hc7_color}">{hc7_count} 笔</b>），建议优先置换为低利率产品</div>
      <div class="item">未来12个月到期债务 <b>{rep_data[0]+(rep_data[2] if len(rep_data)>2 else 0):.2f} 亿元</b>，3个月内到期 <b style="color:var(--red)">{rep_data[0]:.2f} 亿</b>，需提前确认还款资金来源</div>
      <div class="item">{'本期无新增非标融资，融资结构保持稳定' if nd_count==0 else f'新提款非标成本 <b style="color:var(--red)">{nd_rate:.2f}%</b>，高于存量成本 {T["weighted_rate"]:.2f}%，融资成本呈上升趋势'}</div>
      <div class="item">对{top_bn}依赖度最高（<b>{top_bk_bal/10000:.2f}亿</b>，占{top_bk_pct}%），建议适当分散合作银行</div>
    </div>
    <div class="diag-sugg">
      <p>将{max_bk[0]}（{max_bk[1]:.2f}%）等高成本债务优先置换为低利率银行产品</p>
      <p>短期债务占比{T['short_term_ratio']:.1f}%{'超过30%关注线' if T['short_term_ratio']>30 else '在安全区间'}，建议关注短期偿债压力</p>
      <p class="warn">⚠ 未来3个月到期债务{rep_data[0]:.2f}亿元，建议提前确认还款资金来源</p>
    </div>
  </div>
</div>
"""

# 3.5 KPI 卡片（基于 build-dashboard 的 .kpi-card 模式，扩展排名进度条）
# build-dashboard 原始：.kpi-card { background; border-radius; padding; box-shadow; }
# debt-dashboard 定制：添加 .bar-wrap/.bar-fill 排名进度条
city_pct = round(T['city_rank']/T['city_count']*100, 1)
dist_pct = round(T['district_rank']/T['district_count']*100, 1)
tier_pct = round(T['tier_rank']/T['tier_count']*100, 1)

kpi_html = f"""
<div class="sec">一、核心指标</div>
<div class="kpi-grid">
  <div class="kpi"><div class="label">债务总余额</div><div class="value">{T['total_balance_yi']:.2f}<span class="unit"> 亿元</span></div><div class="sub">共 {T['record_count']} 笔债务</div></div>
  <div class="kpi"><div class="label">全市排名</div><div class="value">第 {T['city_rank']}<span class="unit"> 名</span></div><div class="sub">共 <span class="rank-val">{T['city_count']}</span> 家 · 前 {city_pct}%</div><div class="bar-wrap"><div class="bar-fill danger" style="width:{city_pct}%"></div></div></div>
  <div class="kpi"><div class="label">全区排名</div><div class="value">第 {T['district_rank']}<span class="unit"> 名</span></div><div class="sub">共 <span class="rank-val">{T['district_count']}</span> 家 · 前 {dist_pct}%</div><div class="bar-wrap"><div class="bar-fill ok" style="width:{dist_pct}%"></div></div></div>
  <div class="kpi"><div class="label">本档排名</div><div class="value">第 {T['tier_rank']}<span class="unit"> 名</span></div><div class="sub">{T['tier']} · 共 {T['tier_count']} 家</div><div class="bar-wrap"><div class="bar-fill info" style="width:{tier_pct}%"></div></div></div>
  <div class="kpi"><div class="label">综合融资成本</div><div class="value">{T['weighted_rate']:.2f}<span class="unit">%</span></div><div class="sub">全市第 <span style="color:{'var(--green)' if wr_city_rank <= len(ALL)//2 else 'var(--red)'}">{wr_city_rank}</span> 低（共{T['city_count']}家）</div></div>
  <div class="kpi{' alert' if hc7_count>0 else ''}"><div class="label">高成本融资（≥7%）</div><div class="value" style="color:{hc7_color}">{hc7_count}<span class="unit"> 笔</span></div><div class="sub">金额合计 <b>{hc7_amount/10000:.2f}</b> 亿元</div></div>
  <div class="kpi{' alert' if T['short_term_ratio']>30 else ''}"><div class="label">短期债务占比</div><div class="value" style="color:{st_color}">{T['short_term_ratio']:.1f}<span class="unit">%</span></div><div class="sub">短期余额 {T['short_term_amount']:.2f} 亿{' · 超关注线' if T['short_term_ratio']>30 else ''}</div></div>
  <div class="kpi"><div class="label">非标融资占比</div><div class="value" style="color:{ns_color}">{T['non_standard_ratio']:.1f}<span class="unit">%</span></div><div class="sub">警戒线 40% · {'安全' if T['non_standard_ratio']<40 else '预警'}</div></div>
</div>
"""

# 3.6 债务结构分析 - 图表容器
charts_html = """
<div class="sec">二、债务结构分析</div>
<div class="chart-grid">
  <div class="chart"><h4>各类型债务余额</h4><canvas id="c1" style="max-height:340px"></canvas></div>
  <div class="chart"><h4>各类型融资利率</h4><canvas id="c2" style="max-height:340px"></canvas></div>
</div>
<div class="chart-grid">
  <div class="chart"><h4>债务期限结构</h4><canvas id="c_term" style="max-height:320px"></canvas></div>
  <div class="chart"><h4>融资利率区间划分（按金额）</h4><canvas id="c_rate_range" style="max-height:320px"></canvas></div>
</div>
"""

# 3.7 融资利率四维对比热力表格
heat_rows = ""
for ft in all_ft_types:
    ent_rate = T['finance_types'].get(ft, {}).get('avg_rate')
    dist_rate = T['district_ft_rates'].get(ft, 0)
    tier_rate = T['tier_ft_rates'].get(ft, 0)
    city_rate = T['city_ft_rates'].get(ft, 0)

    ent_cell = f'<td style="font-weight:700;{ent_rate_bg(ent_rate, dist_rate) if ent_rate else ""}">{fr(ent_rate) if ent_rate else "—"}</td>'

    rc = ft_rank_city.get(ft, ('-','-'))
    rd = ft_rank_district.get(ft, ('-','-'))
    rt = ft_rank_tier.get(ft, ('-','-'))

    dist_cell = f'<td class="{heat_class(ent_rate, dist_rate)}">{fr(dist_rate)} <span class="rank-tag">({rc[0]}/{rc[1]})</span></td>' if ent_rate else f'<td class="heat">{fr(dist_rate)}</td>'
    tier_cell = f'<td class="{heat_class(ent_rate, tier_rate) and "heat-mid" or "heat-mid"}">{fr(tier_rate)} <span class="rank-tag">({rd[0]}/{rd[1]})</span></td>' if ent_rate else f'<td class="heat-mid">{fr(tier_rate)}</td>'
    city_cell = f'<td>{fr(city_rate)} <span class="rank-tag">({rt[0]}/{rt[1]})</span></td>' if ent_rate else f'<td>{fr(city_rate)}</td>'

    heat_rows += f"<tr><td>{ft}</td>{ent_cell}{dist_cell}{tier_cell}{city_cell}</tr>"

# 加权平均行
wr_city_rk = (wr_city_rank, T['city_count'])
wr_dist_rk = (wr_dist_rank, T['district_count'])
wr_tier_rk = (wr_tier_rank, T['tier_count'])

heat_table = f"""
<div class="chart-grid col1">
  <div class="chart wide">
    <h4>融资利率四维对比：自身 vs 全区 vs 本档 vs 全市</h4>
    <table class="tbl" style="margin-top:8px">
      <thead><tr><th>融资类型</th><th>本企业利率</th><th>全区均值（排名）</th><th>本档均值（排名）</th><th>全市均值（排名）</th></tr></thead>
      <tbody>
        {heat_rows}
      </tbody>
      <tfoot>
        <tr class="sum-row">
          <td>加权平均</td><td style="font-weight:700">{fr(T['weighted_rate'])} <span class="rank-tag">({wr_city_rank}/{T['city_count']})</span></td>
          <td>{fr(dist_wa)} <span class="rank-tag">({wr_dist_rank}/{T['district_count']})</span></td>
          <td>{fr(tier_wa)} <span class="rank-tag">({wr_tier_rank}/{T['tier_count']})</span></td>
          <td>{fr(T['city_avg_rate'])} <span class="rank-tag">({wr_city_rank}/{T['city_count']})</span></td>
        </tr>
      </tfoot>
    </table>
    <div style="display:flex;gap:20px;margin-top:12px;font-size:11px;color:var(--muted)">
      <span>■ 蓝色底 = 低于全区均值</span><span>■ 红色底 = 高于全区均值</span>
      <span>■ 绿色底 = 全区均值</span><span>■ 黄色底 = 本档均值</span>
      <span>■ 排名格式：利率由低到高（本企业排名/总家数）</span>
    </div>
  </div>
</div>
"""

# 3.8 专项监控
# 高成本表格行
hc_rows = ""
for r in hc_records:
    rate = r['rate']
    tag = 'tag-r' if rate >= 7 else 'tag-y'
    tag_text = '高成本' if rate >= 7 else '偏高'
    hc_rows += f"""<tr><td>{r['finance_type']}</td><td>{r['debt_balance']:,.0f}</td><td>{rate:.2f}%</td><td>{r['bank_name']}</td><td>{r['end_date']}</td><td><span class="tag {tag}">{tag_text}</span></td></tr>"""

hc_ratio = round(hc5_amount / T['total_balance'] * 100, 1) if T['total_balance'] > 0 else 0

high_cost_html = f"""
  <div class="chart">
    <h4>高成本融资明细（≥5%）</h4>
    <div class="tbl-scroll">
    <table class="tbl">
      <thead><tr><th>融资类型</th><th>金额(万元)</th><th>利率</th><th>金融机构</th><th>到期日</th><th>标签</th></tr></thead>
      <tbody>
        {hc_rows}
      </tbody>
    </table>
    </div>
    <div style="margin-top:10px;font-size:12px;color:var(--muted);display:flex;justify-content:space-between">
      <span>偏高（≥5%）：<b>{hc5_count} 笔</b> / {hc5_amount:,.0f} 万元</span>
      <span>高成本（≥7%）：<b>{hc7_count} 笔</b> / {hc7_amount:,.0f} 万元</span>
      <span>合计占比：<b>{hc_ratio:.1f}%</b></span>
    </div>
  </div>
"""

# 非标融资监控
nonstd_html = f"""
  <div class="chart">
    <h4>存量非标融资监控</h4>
    <div style="display:flex;align-items:center;gap:36px;justify-content:center;">
      <div class="donut-wrap"><canvas id="c4"></canvas>
        <div class="center"><div class="pct" style="color:{ns_color}">{T['non_standard_ratio']:.1f}%</div><div class="lbl">非标占比</div></div>
      </div>
      <div style="font-size:14px;line-height:2.2">
        <div>非标规模：<b>{T['non_standard_amount']:.2f} 亿元</b></div>
        <div>综合成本：<b>{fr(T['non_standard_rate']) if T['non_standard_rate'] > 0 else '—'}</b></div>
        <div style="color:{ns_color};font-weight:600">{'✅ 安全区间（无非标融资）' if T['non_standard_ratio']==0 else '✅ 安全区间（警戒线 40%）'}</div>
      </div>
    </div>
  </div>
"""

# 新提款非标融资
if nd_count > 0:
    nd_diff = nd_rate - T['weighted_rate']
    nd_diff_color = 'var(--red)' if nd_diff > 0 else 'var(--green)'
    nd_diff_str = f"{'↑' if nd_diff>0 else '↓'}{abs(nd_diff):.2f}%"
    nd_msg = f"⚠ 新提款成本 {nd_rate:.2f}% {'高于' if nd_diff>0 else '低于'}存量成本 {T['weighted_rate']:.2f}%，融资成本{'呈上升趋势' if nd_diff>0 else '有所下降'}"
    nd_records_html = ""
    for r in nd_records:
        nd_records_html += f"""<tr><td>{r.get('finance_type','')}</td><td>{r.get('debt_balance',0):,.0f}</td><td>{r.get('rate',0):.2f}%</td><td>{r.get('bank_name','')}</td><td>{r.get('start_date','')}</td><td>{r.get('end_date','')}</td></tr>"""
    nd_table = f"""
    <div class="chart">
      <h4>新提款非标明细（按金额从高到低）</h4>
      <div class="tbl-scroll">
        <table class="tbl">
          <thead><tr><th>融资类型</th><th>金额(万元)</th><th>利率</th><th>金融机构</th><th>提款日期</th><th>到期日</th></tr></thead>
          <tbody>{nd_records_html}</tbody>
        </table>
      </div>
      <div style="margin-top:10px;font-size:12px;color:var(--muted);display:flex;justify-content:space-between">
        <span>新提款合计：<b>{nd_amount*10000:,.0f} 万元</b></span>
        <span>平均成本：<b style="color:var(--red)">{nd_rate:.2f}%</b></span>
      </div>
    </div>
    """
else:
    nd_diff_str = "—"
    nd_diff_color = "var(--green)"
    nd_msg = "✅ 本期无新增非标融资，融资结构保持稳定"
    nd_table = """
    <div class="chart">
      <h4>新提款非标明细</h4>
      <div style="display:flex;align-items:center;justify-content:center;height:200px;font-size:15px;color:var(--green);font-weight:600">
        ✅ 本期无新增非标融资
      </div>
    </div>
    """

new_drawdown_html = f"""
  <div class="chart">
    <h4>今年新提款非标融资</h4>
    <div class="mini-kpi-row">
      <div class="mini-kpi {'warn' if nd_count>0 else ''}"><div class="mk-val" style="color:{'var(--red)' if nd_count>0 else 'var(--green)'}">{nd_amount:.2f}<span style="font-size:12px"> 亿</span></div><div class="mk-lbl">新提款金额</div></div>
      <div class="mini-kpi {'warn' if nd_count>0 else ''}"><div class="mk-val" style="color:{'var(--red)' if nd_count>0 else 'var(--green)'}">{fr(nd_rate) if nd_rate>0 else '—'}</div><div class="mk-lbl">平均综合成本</div></div>
      <div class="mini-kpi"><div class="mk-val">{nd_count}<span style="font-size:12px"> 笔</span></div><div class="mk-lbl">提款笔数</div></div>
      <div class="mini-kpi"><div class="mk-val" style="color:{nd_diff_color}">{nd_diff_str}</div><div class="mk-lbl">高于存量成本</div></div>
    </div>
    <div style="margin-top:12px;font-size:12px;color:{'var(--orange)' if nd_count>0 else 'var(--green)'};text-align:center;font-weight:600">
      {nd_msg}
    </div>
  </div>
"""

monitor_html = f"""
<div class="sec">三、专项监控</div>
<div class="chart-grid">
  {nonstd_html}
  {high_cost_html}
</div>
<div class="chart-grid">
  {new_drawdown_html}
  {nd_table}
</div>
"""

# 3.9 还款分析
repayment_html = """
<div class="sec">四、还款分析</div>
<div class="chart-grid col1">
  <div class="chart wide"><h4>未来还款时间分布</h4><canvas id="c5" style="max-height:360px"></canvas></div>
</div>
"""

# 3.10 金融机构合作分析
# 银行利率对比表格行
bank_tbl_rows = ""
for i, (bn, info) in enumerate(T['bank_analysis']):
    er = info['avg_rate']
    dr = bk_avg_dist.get(bn, 0)
    tr = bk_avg_tier.get(bn, 0)
    cr = bk_avg_city.get(bn, 0)
    d_diff = er - dr
    t_diff = er - tr
    c_diff = er - cr
    bank_tbl_rows += f"""<tr><td>{bn}</td><td style="font-weight:700">{er:.2f}%</td><td style="color:{'var(--red)' if d_diff>0 else 'var(--green)'};font-weight:600">{'+' if d_diff>0 else ''}{d_diff:.2f}%</td><td style="color:{'var(--red)' if t_diff>0 else 'var(--green)'};font-weight:600">{'+' if t_diff>0 else ''}{t_diff:.2f}%</td><td style="color:{'var(--red)' if c_diff>0 else 'var(--green)'};font-weight:600">{'+' if c_diff>0 else ''}{c_diff:.2f}%</td></tr>"""

bank_html = f"""
<div class="sec">五、金融机构合作分析</div>
<div class="bank-row">
  <div class="bank-card">
    <h4>Top {len(banks)} 合作金融机构余额排名</h4>
    <canvas id="c6" style="max-height:380px"></canvas>
  </div>
  <div class="bank-card">
    <h4>Top {len(banks)} 合作金融机构利率对比</h4>
    <div class="bank-stats">
      <div class="bank-stat"><div class="bs-val">{T['weighted_rate']:.2f}%</div><div class="bs-lbl">本企业加权平均</div></div>
      <div class="bank-stat"><div class="bs-val">{T['finance_types'].get('银行贷款',{}).get('avg_rate',0):.2f}%</div><div class="bs-lbl">本企业银行加权平均</div></div>
      <div class="bank-stat warn"><div class="bs-val" style="color:var(--red)">{max_bk[1]:.2f}%</div><div class="bs-lbl">本企业最高利率</div><div class="bs-sub">{max_bk[0]}</div></div>
      <div class="bank-stat highlight"><div class="bs-val" style="color:var(--green)">{min_bk[1]:.2f}%</div><div class="bs-lbl">本企业最低利率</div><div class="bs-sub">{min_bk[0]}</div></div>
      <div class="bank-stat"><div class="bs-val" style="color:var(--green)">{min_dist_bk[1]:.2f}%</div><div class="bs-lbl">全区最低平均利率</div><div class="bs-sub">{min_dist_bk[0]}</div></div>
      <div class="bank-stat"><div class="bs-val" style="color:var(--purple)">{min_tier_bk[1]:.2f}%</div><div class="bs-lbl">本档最低平均利率</div><div class="bs-sub">{min_tier_bk[0]}</div></div>
    </div>
    <table class="tbl">
      <thead><tr><th>银行</th><th>本企业利率</th><th>vs 全区</th><th>vs 本档</th><th>vs 全市</th></tr></thead>
      <tbody>
        {bank_tbl_rows}
      </tbody>
    </table>
  </div>
</div>
"""

# 3.11 Footer
footer_html = f"""
<div class="footer">数据截至 {T['report_period']} | 企业债务分析看板 | {T['enterprise_name']}</div>
"""

# 3.12 JavaScript（基于 build-dashboard 的 Chart.js 集成模式定制）
# build-dashboard 提供：createBarChart() / createDoughnutChart() / createLineChart() 函数模式
# debt-dashboard 定制：水平条形图、棒棒糖图、半环形图、堆叠条形图、柱状+折线混合图 + cumLabels 插件
# 图表数据准备
c1_labels = [ft[0] for ft in ft_bal_sorted]
c1_data = [ft[1]['balance'] for ft in ft_bal_sorted]
c1_colors = ['#2563eb','#059669','#d97706','#dc2626','#7c3aed','#0891b2']

c2_sorted = [{'label':ft[0], 'rate':ft[1]['avg_rate'], 'color':c1_colors[i]} for i, ft in enumerate(ft_rate_sorted)]

# 转换为 JSON
c2_json = json.dumps(c2_sorted, ensure_ascii=False)
c1_labels_json = json.dumps(c1_labels, ensure_ascii=False)
c1_data_json = json.dumps(c1_data)
c1_colors_json = json.dumps(c1_colors[:len(c1_labels)])

ts_data_json = json.dumps(ts_data)
ts_colors_json = json.dumps(ts_colors)
ts_labels_json = json.dumps(ts_labels, ensure_ascii=False)

rr_data_json = json.dumps(rr_data)
rr_colors_json = json.dumps(rr_colors)
rr_labels_json = json.dumps(rr_labels, ensure_ascii=False)

banks_json = json.dumps(banks, ensure_ascii=False)
bank_bals_json = json.dumps(bank_bals)
bank_rates_json = json.dumps(bank_rates_arr)

rep_data_json = json.dumps(rep_data)
rep_cum_json = json.dumps(rep_cum)
rep_labels_json = json.dumps(rep_labels, ensure_ascii=False)

JS = f"""
Chart.register(ChartDataLabels);
const C = {c1_colors_json};

// ===== c1: 各类型债务余额 =====
new Chart(document.getElementById('c1'), {{
  type: 'bar', data: {{
    labels: {c1_labels_json},
    datasets: [{{ data: {c1_data_json}, backgroundColor: {c1_colors_json}, borderRadius: 6 }}]
  }},
  options: {{ indexAxis:'y', responsive:true, maintainAspectRatio:false,
    layout: {{ padding: {{ right: 50 }} }},
    plugins: {{ legend:{{display:false}}, tooltip:{{callbacks:{{label: c=>c.raw+' 亿'}}}},
      datalabels: {{ anchor:'end', align:'right', offset:4, font:{{weight:'bold',size:12}}, color:'#111827', formatter: v=>v.toFixed(2)+'亿' }}
    }},
    scales: {{ x: {{ ticks: {{ callback: v=>v+'亿' }}, grid: {{ display: false }} }} }}
  }}
}});

// ===== c2: 各类型融资利率 =====
const sorted = {c2_json};
new Chart(document.getElementById('c2'), {{
  type: 'scatter', data: {{
    datasets: [{{
      data: sorted.map((d,i) => ({{x:i, y:d.rate}})),
      backgroundColor: sorted.map(d=>d.color), borderColor: sorted.map(d=>d.color),
      pointRadius: 10, pointHoverRadius: 14, showLine: true, borderWidth: 2, tension: 0
    }}]
  }},
  options: {{ responsive:true, maintainAspectRatio:false,
    layout: {{ padding: {{ top: 30 }} }},
    plugins: {{ legend:{{display:false}}, tooltip:{{callbacks:{{label: c=>'利率: '+c.raw.y+'%'}}}},
      datalabels: {{ anchor:'end', align:'top', offset:8, font:{{weight:'bold',size:13}}, color:'#111827', formatter: v => v.y.toFixed(2)+'%' }}
    }},
    scales: {{
      x: {{ ticks: {{ callback: v => sorted[v]?.label||'' }}, grid: {{ display: false }}, min: -0.5, max: sorted.length-0.5 }},
      y: {{ title: {{ display: true, text: '利率 (%)', font: {{ weight: 'bold' }} }}, ticks: {{ callback: v=>v+'%' }}, grid: {{ display: false }} }}
    }}
  }}
}});

// ===== c_term: 债务期限结构 =====
new Chart(document.getElementById('c_term'), {{
  type: 'doughnut', data: {{
    labels: {ts_labels_json},
    datasets: [{{ data: {ts_data_json}, backgroundColor: {ts_colors_json}, borderColor:'#fff', borderWidth:3 }}]
  }},
  options: {{ responsive:true, maintainAspectRatio:false, cutout:'60%', rotation:-90, circumference:180,
    plugins: {{ legend:{{position:'bottom',labels:{{padding:20,usePointStyle:true}}}},
      tooltip:{{callbacks:{{label: c=>c.label+': '+c.raw+'亿'}}}},
      datalabels: {{ font:{{weight:'bold',size:13}}, color:'#111827', formatter: v=>v>0?v.toFixed(2)+'亿':'' }}
    }}
  }}
}});

// ===== c_rate_range: 融资利率区间 =====
const rLabels = {rr_labels_json};
const rData = {rr_data_json};
const rColors = {rr_colors_json};
new Chart(document.getElementById('c_rate_range'), {{
  type: 'bar', data: {{
    labels: ['总债务'],
    datasets: rData.map((v,i)=>({{label:rLabels[i],data:[v],backgroundColor:rColors[i],borderRadius:0}}))
  }},
  options: {{ indexAxis:'y', responsive:true, maintainAspectRatio:false,
    layout: {{ padding: {{ right: 50 }} }},
    plugins: {{ tooltip:{{callbacks:{{label: c=>c.dataset.label+': '+c.raw+'亿'}}}},
      datalabels: {{ font:{{weight:'bold',size:12}}, color:'#fff', formatter: v=>v>1?v.toFixed(2)+'亿':'' }}
    }},
    scales: {{
      x: {{ stacked:true, ticks:{{callback: v=>v+'亿'}}, grid:{{display:false}} }},
      y: {{ stacked:true, grid:{{display:false}} }}
    }}
  }}
}});

// ===== c4: 非标环形图 =====
new Chart(document.getElementById('c4'), {{
  type: 'doughnut', data: {{
    labels: ['非标融资','标准融资'],
    datasets: [{{ data: [{T['non_standard_ratio']:.1f}, {100-T['non_standard_ratio']:.1f}], backgroundColor:['#dc2626','#e5e7eb'], borderColor:'#fff', borderWidth:3, borderRadius:4 }}]
  }},
  options: {{ responsive:true, cutout:'75%',
    plugins: {{ legend:{{display:false}}, tooltip:{{callbacks:{{label: c=>c.label+': '+c.raw+'%'}}}}, datalabels: {{ display: false }} }}
  }}
}});

// ===== c5: 还款分析 =====
const barData = {rep_data_json};
const lineData = {rep_cum_json};
new Chart(document.getElementById('c5'), {{
  type: 'bar', data: {{
    labels: {rep_labels_json},
    datasets: [
      {{ label:'还款金额', data:barData, backgroundColor:'#2563eb', borderRadius:6, order:2 }},
      {{ label:'累计', data:lineData, type:'line', borderColor:'#dc2626', backgroundColor:'rgba(220,38,38,.08)', fill:true, tension:.3, pointRadius:5, pointHoverRadius:8, order:1 }}
    ]
  }},
  options: {{ responsive:true, maintainAspectRatio:false,
    layout: {{ padding: {{ top: 40 }} }},
    plugins: {{ tooltip:{{callbacks:{{label: c=>c.dataset.label+': '+c.raw+'亿'}}}},
      datalabels: {{ color: '#111827', formatter: (v,ctx) => ctx.datasetIndex===0 ? (v>0?v.toFixed(2)+'亿':'') : '',
        labels: {{ title: {{ font: {{ weight: 'bold', size: 11 }} }} }} }}
    }},
    scales: {{ y: {{ ticks: {{ callback: v=>v+'亿' }}, grid: {{ display: false }} }} }}
  }},
  plugins: [{{
    id: 'cumLabels',
    afterDatasetsDraw(chart) {{
      const ctx = chart.ctx;
      const meta = chart.getDatasetMeta(1);
      meta.data.forEach((pt, i) => {{
        ctx.save();
        ctx.font = 'bold 10px -apple-system, sans-serif';
        ctx.fillStyle = '#dc2626';
        ctx.textAlign = 'center';
        ctx.fillText(lineData[i].toFixed(2)+'亿', pt.x, pt.y - 10);
        ctx.restore();
      }});
    }}
  }}]
}});

// ===== c6: Top 银行余额 =====
const BANKS = {banks_json};
const BAL = {bank_bals_json};
const RATES = {bank_rates_json};
new Chart(document.getElementById('c6'), {{
  type: 'bar', data: {{
    labels: BANKS.map((b,i) => b+'  ('+RATES[i].toFixed(2)+'%)'),
    datasets: [{{ data: BAL, backgroundColor: C.concat(['#ea580c','#65a30d']).slice(0,BANKS.length), borderRadius: 6 }}]
  }},
  options: {{ indexAxis:'y', responsive:true, maintainAspectRatio:false,
    layout: {{ padding: {{ right: 60 }} }},
    plugins: {{ legend:{{display:false}}, tooltip:{{callbacks:{{label: c=>'余额: '+c.raw+' 万元'}}}},
      datalabels: {{ anchor:'end', align:'right', offset:4, font:{{weight:'bold',size:12}}, color:'#111827', formatter: v=>(v/10000).toFixed(2)+'亿' }}
    }},
    scales: {{ x: {{ ticks: {{ callback: v=>(v/10000).toFixed(1)+'亿' }}, grid: {{ display: false }} }} }}
  }}
}});
"""

# 3.13 组合 HTML
html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>企业债务分析看板 - {T['enterprise_name']}</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.1"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0"></script>
<style>
{CSS}
</style>
</head>
<body>

<div class="container">

<div class="toolbar">
  <button onclick="document.body.classList.toggle('dark')">🌓 深色/浅色</button>
  <button onclick="window.print()">🖨️ 打印报告</button>
</div>

{hero_html}

{diag_html}

{kpi_html}

{charts_html}

{heat_table}

{monitor_html}

{repayment_html}

{bank_html}

{footer_html}

</div>

<script>
{JS}
</script>
</body>
</html>
"""

# === 4. 保存并打开 ===
output_path = r'C:\Users\jh\Desktop\企业债务分析看板.html'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(html)
print(f'✅ 看板已生成: {output_path}')
print(f'   企业: {T["enterprise_name"]}')
print(f'   总余额: {T["total_balance_yi"]:.2f} 亿元')
print(f'   全市排名: 第{T["city_rank"]}名（共{T["city_count"]}家）')
print(f'   综合成本: {T["weighted_rate"]:.2f}%')
os.startfile(output_path)
