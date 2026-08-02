import json
from datetime import datetime
from collections import defaultdict
import openpyxl

wb = openpyxl.load_workbook(r'C:\Users\jh\Desktop\企业债务数据汇总_样本.xlsx')
ws = wb.active
headers = [c.value for c in ws[1]]
all_rows = []
for row in ws.iter_rows(min_row=2, values_only=True):
    d = dict(zip(headers, row))
    d['debt_balance'] = float(d['debt_balance'])
    d['rate'] = float(d['rate'])
    all_rows.append(d)

# Group by enterprise
ent_groups = defaultdict(list)
for r in all_rows:
    ent_groups[r['enterprise_name']].append(r)

enterprises = []
ent_records_map = {}

for name, recs in ent_groups.items():
    total = sum(r['debt_balance'] for r in recs)
    weighted = sum(r['debt_balance'] * r['rate'] for r in recs) / total if total > 0 else 0
    short = sum(r['debt_balance'] for r in recs if r['short_term_flag'] == '是')
    non_std = sum(r['debt_balance'] for r in recs if r['non_standard_flag'] == '是')
    hc7 = [r for r in recs if r['rate'] >= 7]
    hc5 = [r for r in recs if r['rate'] >= 5]
    ns_recs = [r for r in recs if r['non_standard_flag'] == '是']

    now = datetime(2026, 7, 1)
    periods = {'3个月内': 90, '3-6个月': 180, '6-12个月': 365, '1-3年': 1095, '3-5年': 1825, '5年以上': float('inf')}
    schedule = defaultdict(float)
    for r in recs:
        try:
            end = datetime.strptime(r['end_date'], '%Y-%m-%d')
            days = (end - now).days
            for p, d in periods.items():
                if days <= d:
                    schedule[p] += r['debt_balance']
                    break
        except: pass

    banks = defaultdict(lambda: {'balance': 0, 'rates': []})
    for r in recs:
        banks[r['bank_name']]['balance'] += r['debt_balance']
        banks[r['bank_name']]['rates'].append(r['rate'])
    bank_list = sorted(banks.items(), key=lambda x: x[1]['balance'], reverse=True)[:10]

    rr = {'4%以下': 0, '4-5%': 0, '5-6%': 0, '6-7%': 0, '7%以上': 0}
    for r in recs:
        rt = r['rate']
        if rt < 4: rr['4%以下'] += r['debt_balance']
        elif rt < 5: rr['4-5%'] += r['debt_balance']
        elif rt < 6: rr['5-6%'] += r['debt_balance']
        elif rt < 7: rr['6-7%'] += r['debt_balance']
        else: rr['7%以上'] += r['debt_balance']

    ts = {'1年内': 0, '1-3年': 0, '3-5年': 0, '5年以上': 0}
    for r in recs:
        try:
            end = datetime.strptime(r['end_date'], '%Y-%m-%d')
            years = (end - now).days / 365
            if years <= 1: ts['1年内'] += r['debt_balance']
            elif years <= 3: ts['1-3年'] += r['debt_balance']
            elif years <= 5: ts['3-5年'] += r['debt_balance']
            else: ts['5年以上'] += r['debt_balance']
        except: pass

    ftypes = defaultdict(lambda: {'balance': 0, 'rates': []})
    for r in recs:
        ftypes[r['finance_type']]['balance'] += r['debt_balance']
        ftypes[r['finance_type']]['rates'].append(r['rate'])

    new_nonstd = [r for r in recs if r['is_new_drawdown'] == '是' and r['non_standard_flag'] == '是']
    new_ns_amount = sum(r['debt_balance'] for r in new_nonstd)
    new_ns_rate = sum(r['debt_balance'] * r['rate'] for r in new_nonstd) / new_ns_amount if new_ns_amount > 0 else 0

    ns_rate = sum(r['debt_balance'] * r['rate'] for r in ns_recs) / non_std if non_std > 0 else 0

    ent = {
        'enterprise_name': name,
        'district': recs[0]['district'],
        'tier': recs[0]['tier'],
        'report_period': recs[0]['report_period'],
        'total_balance': total,
        'total_balance_yi': round(total / 10000, 2),
        'weighted_rate': round(weighted, 2),
        'short_term_ratio': round(short / total * 100, 1) if total > 0 else 0,
        'short_term_amount': round(short / 10000, 2),
        'non_standard_ratio': round(non_std / total * 100, 1) if total > 0 else 0,
        'non_standard_amount': round(non_std / 10000, 2),
        'non_standard_rate': round(ns_rate, 2),
        'high_cost_5_count': len(hc5),
        'high_cost_5_amount': sum(r['debt_balance'] for r in hc5),
        'high_cost_7_count': len(hc7),
        'high_cost_7_amount': sum(r['debt_balance'] for r in hc7),
        'repayment_schedule': {k: round(v/10000, 2) for k, v in schedule.items()},
        'bank_analysis': [[bn, {'balance': bd['balance'], 'avg_rate': round(sum(bd['rates'])/len(bd['rates']), 2)}] for bn, bd in bank_list],
        'rate_ranges': {k: round(v/10000, 2) for k, v in rr.items()},
        'term_structure': {k: round(v/10000, 2) for k, v in ts.items()},
        'finance_types': {ft: {'balance': round(bd['balance']/10000, 2), 'avg_rate': round(sum(bd['rates'])/len(bd['rates']), 2)} for ft, bd in ftypes.items()},
        'new_drawdown_nonstd_amount': round(new_ns_amount/10000, 2),
        'new_drawdown_nonstd_rate': round(new_ns_rate, 2),
        'new_drawdown_nonstd_count': len(new_nonstd),
        'new_drawdown_nonstd_records': [{'finance_type': r['finance_type'], 'debt_balance': r['debt_balance'], 'rate': r['rate'], 'bank_name': r['bank_name'], 'start_date': r['start_date'], 'end_date': r['end_date']} for r in new_nonstd],
        'record_count': len(recs),
        'high_cost_records': [{'finance_type': r['finance_type'], 'debt_balance': r['debt_balance'], 'rate': r['rate'], 'bank_name': r['bank_name'], 'end_date': r['end_date']} for r in sorted(hc5, key=lambda x: x['rate'], reverse=True)]
    }
    enterprises.append(ent)
    ent_records_map[name] = recs

# Rankings
ents_sorted = sorted(enterprises, key=lambda x: x['total_balance'], reverse=True)
city_total = sum(x['total_balance'] for x in enterprises)
city_avg = round(sum(x['weighted_rate'] for x in enterprises) / len(enterprises), 2)
for i, e in enumerate(ents_sorted):
    e['city_rank'] = i + 1
    e['city_total'] = city_total
    e['city_total_yi'] = round(city_total/10000, 2)
    e['city_avg_rate'] = city_avg
    e['city_count'] = len(enterprises)

dists = defaultdict(list)
for e in enterprises:
    dists[e['district']].append(e)
for dn, dels in dists.items():
    sd = sorted(dels, key=lambda x: x['total_balance'], reverse=True)
    for i, e in enumerate(sd):
        e['district_rank'] = i + 1
        e['district_total'] = sum(x['total_balance'] for x in dels)
        e['district_total_yi'] = round(e['district_total']/10000, 2)
        e['district_count'] = len(dels)

tiers = defaultdict(list)
for e in enterprises:
    tiers[e['tier']].append(e)
for tn, tels in tiers.items():
    st = sorted(tels, key=lambda x: x['total_balance'], reverse=True)
    for i, e in enumerate(st):
        e['tier_rank'] = i + 1
        e['tier_total'] = sum(x['total_balance'] for x in tels)
        e['tier_total_yi'] = round(e['tier_total']/10000, 2)
        e['tier_count'] = len(tels)

target = enterprises[0]

def calc_avg_rates(elist):
    ft = defaultdict(lambda: {'balance': 0, 'weighted': 0})
    for e in elist:
        recs = ent_records_map.get(e['enterprise_name'], [])
        for r in recs:
            t = r['finance_type']
            ft[t]['balance'] += r['debt_balance']
            ft[t]['weighted'] += r['debt_balance'] * r['rate']
    return {t: round(d['weighted']/d['balance'], 2) for t, d in ft.items() if d['balance'] > 0}

target['city_ft_rates'] = calc_avg_rates(enterprises)
target['district_ft_rates'] = calc_avg_rates(dists[target['district']])
target['tier_ft_rates'] = calc_avg_rates(tiers[target['tier']])

with open(r'C:\Users\jh\Desktop\debt_data.json', 'w', encoding='utf-8') as f:
    json.dump({'target': target, 'all_enterprises': enterprises}, f, ensure_ascii=False, default=str)

print(f'OK - {target["enterprise_name"]}')
print(f'Total: {target["total_balance_yi"]}亿, Rate: {target["weighted_rate"]}%')
print(f'City: {target["city_rank"]}/{target["city_count"]}, Dist: {target["district_rank"]}/{target["district_count"]}, Tier: {target["tier_rank"]}/{target["tier_count"]}')
print(f'Non-std: {target["non_standard_ratio"]}%, HC7: {target["high_cost_7_count"]}笔/{target["high_cost_7_amount"]}万')
print(f'Banks: {len(target["bank_analysis"])}, NewNS: {target["new_drawdown_nonstd_count"]}笔')
print(f'Types: {list(target["finance_types"].keys())}')
print(f'Schedule: {target["repayment_schedule"]}')
print(f'Ranges: {target["rate_ranges"]}')
print(f'Terms: {target["term_structure"]}')
print(f'City FT rates: {target["city_ft_rates"]}')
print(f'Dist FT rates: {target["district_ft_rates"]}')
print(f'Tier FT rates: {target["tier_ft_rates"]}')