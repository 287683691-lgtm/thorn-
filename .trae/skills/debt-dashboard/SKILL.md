---
name: "debt-dashboard"
description: "企业债务分析看板生成器。读取Excel全量企业数据，自动计算排名，生成可打印的HTML债务分析报告。当用户上传企业债务数据或要求生成债务分析看板时触发。"
---

# 企业债务分析看板生成器

## 触发场景

- 用户上传企业债务数据 Excel 文件
- 用户说「生成债务分析看板」「帮我分析企业债务」「生成债务报告」
- 用户提到具体企业名称 + 债务/融资相关关键词

---

## 引用的专业 Skill

| Skill | 用途 | 调用时机 | 处理内容 |
|-------|------|----------|----------|
| **build-dashboard** | 提供 HTML 仪表盘基础模板 | **步骤3** 生成 HTML 看板时调用 | ① Base HTML 模板结构（语义化 HTML5 + 响应式 grid 布局）<br>② CSS 样式系统（配色方案、KPI 卡片样式、图表容器样式、表格样式、深色模式、打印适配）<br>③ Chart.js 图表模式（柱状图、折线图、环形图、堆叠条形图、散点图+连线）<br>④ KPI 卡片模式（数值 + 标签 + 变化趋势）<br>⑤ 数据表格模式（可排序、可滚动）<br>⑥ 交互功能（筛选器、深色/浅色切换、Chart.js tooltip） |

### 引用方式

```
我的 Skill：debt-dashboard
引用的专业 Skill：build-dashboard
它完成的工作：先用 Python 读取 Excel 并计算排名生成 JSON，
             再调用 build-dashboard 提供 HTML 模板、CSS 样式和 Chart.js 图表模式，
             最终生成可打印的债务分析看板。
```

### 调用流程

```
用户触发 debt-dashboard
  │
  ├─ 步骤1: Python 读取 Excel → JSON（debt-dashboard 自身完成）
  ├─ 步骤2: Python 计算排名 + 派生数据（debt-dashboard 自身完成）
  │
  └─ 步骤3: 生成 HTML 看板
       │
       ├── 📦 调用 build-dashboard Skill（通过 Skill 工具）
       │      ↓ 获取以下资源：
       │      • Base HTML 模板（head + body + script 结构）
       │      • CSS 样式系统（:root 变量、kpi-card、chart-container、data-table 等）
       │      • Chart.js 集成模式（createBarChart、createDoughnutChart 等函数）
       │      • KPI 卡片 HTML + JS 模式
       │      • 表格 HTML + 排序 JS 模式
       │      • 响应式 + 打印 CSS
       │      ↓
       ├── 📝 debt-dashboard 基于 build-dashboard 模板进行定制：
       │      • 注入债务专用配色（--blue / --green / --red / --orange / --purple）
       │      • 添加 Hero Banner（企业名称 + 排名 + 核心数字）
       │      • 添加综合分析模块（菱形标记式）
       │      • 添加热力表格（融资利率四维对比）
       │      • 添加还款分析图表（柱状+累计折线 + 自定义 cumLabels 插件）
       │      • 添加专项监控卡片（非标环形图 + 高成本明细表）
       │      • 添加银行利率对比表格
       │      • 注入 JSON 数据到 Chart.js 图表
       │      ↓
       └── ✅ 输出最终 HTML 看板文件
```

---

## 核心流程（三步走）

```
  Excel 汇总表          JSON 结构化数据        HTML 债务看板
  (所有企业全量)   →    (含自动排名计算)   →    (可打印、可交互)
     步骤1                步骤2                  步骤3
     Python               Python              ★ 调用 build-dashboard
     debt-dashboard       debt-dashboard       获取模板 + CSS + Chart.js
     自身完成             自身完成             debt-dashboard 定制债务专用模块
```

---

## 步骤1：Excel 读取 → JSON 转换

### 1.1 Excel 汇总表结构

用户提供一张 Excel 表，包含所有企业的债务明细，字段如下：

| 字段 | 类型 | 说明 |
|------|------|------|
| enterprise_name | 文本 | 企业名称 |
| district | 文本 | 所属区县 |
| tier | 文本 | 所属档次（一档/二档/三档） |
| report_period | 文本 | 报告期（如 2026-07） |
| debt_id | 文本 | 债务编号 |
| contract_no | 文本 | 合同号 |
| finance_type | 文本 | 融资类型（银行贷款/信托/债券/租赁/其他） |
| debt_balance | 数值 | 余额（万元） |
| rate | 数值 | 利率（%） |
| start_date | 日期 | 起始日 |
| end_date | 日期 | 到期日 |
| guarantee_info | 文本 | 担保方式 |
| bank_name | 文本 | 金融机构名称 |
| short_term_flag | 文本 | 是否短期（是/否） |
| non_standard_flag | 文本 | 是否非标（是/否） |
| is_new_drawdown | 文本 | 是否今年新提款（是/否） |

### 1.2 Python 读取脚本

```python
import pandas as pd
import json
from datetime import datetime

def read_excel_to_json(file_path):
    df = pd.read_excel(file_path)
    df = df.fillna('')
    
    enterprises = {}
    for name, group in df.groupby('enterprise_name'):
        records = group.to_dict('records')
        enterprises[name] = {
            'enterprise_name': name,
            'district': records[0]['district'],
            'tier': records[0]['tier'],
            'report_period': records[0]['report_period'],
            'debt_records': records
        }
    
    return list(enterprises.values())
```

---

## 步骤2：自动排名计算与派生数据

### 2.1 计算内容

| 计算项 | 说明 |
|--------|------|
| 全市排名 | 按债务总余额在全市所有企业中排名 |
| 全区排名 | 按债务总余额在本区县内排名 |
| 本档次排名 | 按债务总余额在本档次内排名 |
| 加权平均利率 | 按余额加权计算综合融资成本 |
| 还款时间表 | 按到期日分 3个月/6个月/1年/3年/5年 |
| 银行分析 | Top10 银行余额、利率对比 |
| 利率区间 | 4%以下/4-5%/5-6%/6-7%/7%以上 按金额划分 |
| 期限结构 | 1年内/1-3年/3-5年/5年以上 |
| 高成本统计 | 利率≥5%和≥7%的笔数、金额 |
| 新提款非标 | 今年新提款非标金额、平均成本、明细 |

### 2.2 排名计算脚本

```python
def calculate_rankings(all_enterprises):
    # 全市排名
    sorted_city = sorted(all_enterprises, key=lambda x: x['total_balance'], reverse=True)
    for i, ent in enumerate(sorted_city):
        ent['city_rank'] = i + 1
        ent['city_total'] = sum(e['total_balance'] for e in all_enterprises)
    
    # 按区县分组排名
    districts = {}
    for ent in all_enterprises:
        d = ent['district']
        districts.setdefault(d, []).append(ent)
    for d_name, d_ents in districts.items():
        sorted_d = sorted(d_ents, key=lambda x: x['total_balance'], reverse=True)
        for i, ent in enumerate(sorted_d):
            ent['district_rank'] = i + 1
            ent['district_total'] = sum(e['total_balance'] for e in d_ents)
    
    # 按档次分组排名
    tiers = {}
    for ent in all_enterprises:
        t = ent['tier']
        tiers.setdefault(t, []).append(ent)
    for t_name, t_ents in tiers.items():
        sorted_t = sorted(t_ents, key=lambda x: x['total_balance'], reverse=True)
        for i, ent in enumerate(sorted_t):
            ent['tier_rank'] = i + 1
            ent['tier_total'] = sum(e['total_balance'] for e in t_ents)
            ent['tier_count'] = len(t_ents)
    
    return all_enterprises
```

### 2.3 派生数据计算

```python
def calculate_derived_data(enterprise):
    records = enterprise['debt_records']
    total = sum(r['debt_balance'] for r in records)
    
    # 加权平均利率
    weighted_rate = sum(r['debt_balance'] * r['rate'] for r in records) / total if total > 0 else 0
    
    # 短期占比
    short = sum(r['debt_balance'] for r in records if r['short_term_flag'] == '是')
    
    # 非标占比
    non_std = sum(r['debt_balance'] for r in records if r['non_standard_flag'] == '是')
    
    # 高成本统计
    high_cost_5 = [r for r in records if r['rate'] >= 5]
    high_cost_7 = [r for r in records if r['rate'] >= 7]
    
    # 还款时间表
    from datetime import datetime
    from collections import defaultdict
    now = datetime.now()
    periods = {'3个月内': 90, '3-6个月': 180, '6-12个月': 365, '1-3年': 1095, '3-5年': 1825, '5年以上': float('inf')}
    schedule = defaultdict(float)
    for r in records:
        days_left = (datetime.strptime(r['end_date'], '%Y-%m-%d') - now).days
        for period, days in periods.items():
            if days_left <= days:
                schedule[period] += r['debt_balance']
                break
    
    # 银行分析
    banks = defaultdict(lambda: {'balance': 0, 'rates': []})
    for r in records:
        bn = r['bank_name']
        banks[bn]['balance'] += r['debt_balance']
        banks[bn]['rates'].append(r['rate'])
    bank_list = sorted(banks.items(), key=lambda x: x[1]['balance'], reverse=True)[:10]
    
    # 利率区间
    rate_ranges = {'4%以下': 0, '4-5%': 0, '5-6%': 0, '6-7%': 0, '7%以上': 0}
    for r in records:
        rt = r['rate']
        if rt < 4: rate_ranges['4%以下'] += r['debt_balance']
        elif rt < 5: rate_ranges['4-5%'] += r['debt_balance']
        elif rt < 6: rate_ranges['5-6%'] += r['debt_balance']
        elif rt < 7: rate_ranges['6-7%'] += r['debt_balance']
        else: rate_ranges['7%以上'] += r['debt_balance']
    
    # 期限结构
    term_structure = {'1年内': 0, '1-3年': 0, '3-5年': 0, '5年以上': 0}
    for r in records:
        days = (datetime.strptime(r['end_date'], '%Y-%m-%d') - now).days
        years = days / 365
        if years <= 1: term_structure['1年内'] += r['debt_balance']
        elif years <= 3: term_structure['1-3年'] += r['debt_balance']
        elif years <= 5: term_structure['3-5年'] += r['debt_balance']
        else: term_structure['5年以上'] += r['debt_balance']
    
    return {
        'total_balance': total,
        'weighted_rate': round(weighted_rate, 2),
        'short_term_ratio': round(short / total * 100, 1) if total > 0 else 0,
        'non_standard_ratio': round(non_std / total * 100, 1) if total > 0 else 0,
        'high_cost_5_count': len(high_cost_5),
        'high_cost_5_amount': sum(r['debt_balance'] for r in high_cost_5),
        'high_cost_7_count': len(high_cost_7),
        'high_cost_7_amount': sum(r['debt_balance'] for r in high_cost_7),
        'repayment_schedule': dict(schedule),
        'bank_analysis': bank_list,
        'rate_ranges': rate_ranges,
        'term_structure': term_structure
    }
```

### 2.4 输出 JSON 结构

```json
{
  "enterprise_name": "淮安宏信",
  "district": "淮安区",
  "tier": "一档",
  "report_period": "2026-07",
  "total_balance": 500000,
  "weighted_rate": 4.35,
  "short_term_ratio": 15.2,
  "non_standard_ratio": 8.2,
  "high_cost_5_count": 4,
  "high_cost_5_amount": 12700,
  "high_cost_7_count": 3,
  "high_cost_7_amount": 16300,
  "city_rank": 3,
  "city_total": 5000000,
  "district_rank": 1,
  "district_total": 800000,
  "tier_rank": 2,
  "tier_total": 2000000,
  "tier_count": 15,
  "debt_records": [...],
  "repayment_schedule": { "3个月内": 5.0, "3-6个月": 3.2, ... },
  "bank_analysis": [["工商银行", {"balance": 120000, "rates": [4.1]}], ...],
  "rate_ranges": { "4%以下": 18.0, "4-5%": 15.0, ... },
  "term_structure": { "1年内": 15.0, "1-3年": 18.0, ... },
  "new_drawdown_nonstd": { "amount": 18000, "avg_rate": 6.2, "count": 5, "records": [...] }
}
```

---

## 步骤3：HTML 看板生成（★ 调用 build-dashboard 专业 Skill）

### 3.0 调用 build-dashboard

**必须在本步骤开头通过 Skill 工具调用 `build-dashboard`**，获取以下资源后再开始生成 HTML：

```
调用命令：Skill 工具 → name="build-dashboard"
获取内容：
  • Base HTML 模板（<!DOCTYPE html> + head + body + script 结构）
  • CSS :root 变量系统（配色方案、间距、圆角）
  • .kpi-card 样式（卡片背景、阴影、hover 效果）
  • .chart-container 样式（图表容器、canvas 高度）
  • .data-table 样式（表头、单元格、hover、排序箭头）
  • Chart.js createBarChart() / createDoughnutChart() / createLineChart() 函数模式
  • KPI 卡片 renderKPI() + formatValue() 函数
  • 响应式 @media 查询（768px / 640px 断点）
  • @media print 打印适配 CSS
  • 深色模式 body.dark CSS 变量切换
```

### 3.1 基于 build-dashboard 模板定制

获取 build-dashboard 资源后，debt-dashboard 进行以下定制：

| build-dashboard 原始资源 | debt-dashboard 定制内容 |
|------|------|
| CSS :root 配色方案 | 替换为债务专用配色（--blue/--green/--red/--orange/--purple） |
| .kpi-card 样式 | 扩展为含排名进度条的 KPI 卡片（.bar-wrap/.bar-fill） |
| .chart-container 样式 | 保持原始样式，添加 .chart.wide 跨列布局 |
| .data-table 样式 | 扩展为热力表格（.heat/.heat-mid/.heat-warm）+ 汇总行（.sum-row） |
| createBarChart() | 定制为水平条形图（indexAxis:'y'）+ 数据标签 |
| createDoughnutChart() | 定制为半环形图（rotation:-90, circumference:180） |
| createLineChart() | 定制为柱状+折线混合图 + cumLabels 自定义插件 |
| Chart.js tooltip | 保留，添加中文格式化回调 |
| @media print | 保留，添加 Hero 背景色适配 |
| body.dark | 保留原始深色变量，添加热力表格深色适配 |

**debt-dashboard 独创模块（build-dashboard 不包含）**：
- Hero Banner（企业名称 + 排名 + 核心数字）
- 综合分析（菱形标记式）
- 融资利率四维对比热力表格
- 还款分析 cumLabels 自定义插件
- 专项监控 mini-kpi 网格
- 银行利率对比表格（vs 全区/本档/全市）

### 3.2 看板最终布局（已确认）

```
┌──────────────────────────────────────────────────────────────┐
│  Hero Banner：企业名称 + 报告期 + 区县 + 档次标签 + 4个核心数字│
├──────────────────────────────────────────────────────────────┤
│  综合分析（菱形标记式，7条核心发现 + 3条优化建议）              │
├──────────────────────────────────────────────────────────────┤
│  一、核心指标（8张KPI卡片，含排名进度条）                      │
│  总余额 | 全市排名 | 全区排名 | 本档排名 | 综合成本 |          │
│  高成本融资 | 短期占比 | 非标占比                              │
├──────────────────────────────────────────────────────────────┤
│  二、债务结构分析（4个图表）                                   │
│  各类型余额 | 各类型利率 | 期限结构 | 利率区间                  │
│  + 融资利率四维对比热力表格（含排名+加权平均行）                │
├──────────────────────────────────────────────────────────────┤
│  三、专项监控（4个卡片）                                       │
│  存量非标 | 高成本明细 | 新提款非标 | 新提款明细               │
├──────────────────────────────────────────────────────────────┤
│  四、还款分析（柱状图+累计折线，含累计值标注）                  │
├──────────────────────────────────────────────────────────────┤
│  五、金融机构合作分析                                          │
│  Top10余额排行 | 利率对比卡片+表格                             │
└──────────────────────────────────────────────────────────────┘
```

### 3.3 图表类型清单（已确认）

| 图表 | 类型 | 说明 |
|------|------|------|
| 各类型债务余额 | 水平条形图 | 标签旁标注金额（亿） |
| 各类型融资利率 | 竖向棒棒糖图 | 低→高排列，连线，横向字体 |
| 债务期限结构 | 半环形图 | 1年内/1-3年/3-5年/5年以上 |
| 融资利率区间 | 横向堆叠条形图 | 4%以下→7%以上，绿→红色阶 |
| 融资利率四维对比 | 热力表格 | 本企业/全区/本档/全市 + 排名 + 加权平均行 |
| 存量非标 | 环形图 + 中心文字 | 占比 8.2% |
| 还款分析 | 柱状图+累计折线 | 累计值红色小字标注 |
| Top10 银行余额 | 水平条形图 | 标签旁标注利率 |
| Top10 利率对比 | 对比表格 | vs 全区/本档/全市，红绿差值 |

### 3.4 配色方案

| 用途 | 色值 |
|------|------|
| 主色（深蓝） | #0f172a |
| 辅色（蓝色） | #2563eb |
| 绿色（安全） | #059669 |
| 红色（警示） | #dc2626 |
| 橙色（警告） | #d97706 |
| 紫色（本档） | #7c3aed |
| 背景色 | #f3f4f6 |
| 卡片背景 | #ffffff |

### 3.5 综合分析生成规则

按以下顺序生成 7 条核心发现（菱形标记式）：

1. 债务总额 → 全市排名 → 较上季度变化 → 规模定位
2. 综合融资成本 → 与全市均值对比 → 成本评价
3. 非标融资占比 → 与警戒线对比 → 结构评价
4. 高成本融资（≥7%）→ 笔数/金额 → 置换建议
5. 未来 12 个月到期 → 3 个月内到期 → 资金安排
6. 新提款非标成本 → 与存量对比 → 趋势判断
7. 银行依赖度 → 最大合作银行 → 分散建议

触发条件判断：

| 条件 | 结论标签 |
|------|----------|
| 非标占比 > 40% | 红色预警 |
| 利率 > 全市均值 | 橙色偏高 |
| 短期占比 > 30% | 橙色关注 |
| 单家银行占比 > 50% | 橙色依赖 |
| 3个月内到期 > 20% | 红色紧迫 |
| 新提款成本 > 存量成本 | 橙色上升 |

---

## 完整执行流程

1. 用户上传 Excel 文件或指定路径
2. **【步骤1】** 用 Python 读取 Excel，转换为 JSON（debt-dashboard 自身完成）
3. **【步骤2】** 自动计算全市/全区/本档次排名（debt-dashboard 自身完成）
4. 计算还款时间表、银行分析、利率区间、期限结构等派生数据
5. 根据数据 + 触发条件生成综合分析结论
6. **【步骤3】★ 调用 build-dashboard 专业 Skill**（通过 Skill 工具）
   - 获取 Base HTML 模板、CSS 样式系统、Chart.js 图表模式
   - 基于 build-dashboard 模板定制债务专用模块
   - 注入 JSON 数据，生成最终 HTML 看板
7. 保存为 `.html` 文件，告知用户路径

> ⚠️ **关键**：步骤3 必须通过 Skill 工具调用 `build-dashboard`，确保主 Skill 和专业 Skill 都被使用。截图时应能看到两个 Skill 的调用记录。

---

## 交互功能

| 功能 | 实现方式 |
|------|----------|
| 打印模式 | CSS @media print，隐藏按钮，A4 适配 |
| 深色/浅色切换 | CSS 变量切换 |
| 排名进度条 | CSS 进度条可视化排名位置 |
| 图表悬浮提示 | Chart.js tooltip |
| 数据标签 | chartjs-plugin-datalabels 显示数值 |

---

## 注意事项

- Excel 必须是 .xlsx 格式
- 表头字段名需与上述字段名一致
- 排名自动计算，无需手动提供
- 输出 HTML 可离线使用，无需服务器
- 生成 HTML 时，参考 `build-dashboard` skill 的 CSS 和 Chart.js 模式
- 打印时自动适配 A4 纸张