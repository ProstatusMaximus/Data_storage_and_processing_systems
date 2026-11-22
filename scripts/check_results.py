#!/usr/bin/env python3
"""Independent verification of all 11 SQL outputs using CSV and Decimal."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = Decimal


def read(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def rounded(value, digits=2):
    return str(value.quantize(D(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def main():
    customers, products, orders, items = [read(ROOT / f'{t}.csv') for t in
        ['customers', 'products', 'orders', 'order_items']]
    p = {r['product_id']: r for r in products}
    o = {r['order_id']: r for r in orders}
    by_customer = defaultdict(list)
    by_order = defaultdict(list)
    by_product = defaultdict(list)
    for r in orders:
        by_customer[r['customer_id']].append(r)
    for r in items:
        by_order[r['order_id']].append(r)
        by_product[r['product_id']].append(r)
    order_values = {oid: sum((D(r['item_list_price_at_sale']) * int(r['quantity'])
                             for r in rows), D(0)) for oid, rows in by_order.items()}
    expected = {}
    means = {pid: sum((D(r['item_list_price_at_sale']) for r in rows), D(0)) / len(rows)
             for pid, rows in by_product.items()}
    expected['01'] = [(pid, rounded(means[pid])) for pid in
                      sorted(means, key=lambda k: (-means[k], int(k)))[:5]]
    brands = defaultdict(lambda: D(0))
    for r in items:
        brands[p[r['product_id']]['brand']] += D(r['item_list_price_at_sale']) * int(r['quantity'])
    expected['02'] = [(b, rounded(v)) for b, v in sorted(brands.items(), key=lambda x: (-x[1], x[0]))]
    months = Counter((int(r['order_date'][:4]), int(r['order_date'][5:7])) for r in orders)
    expected['03'] = [(str(y), str(m), str(n)) for (y, m), n in sorted(months.items())]
    maxcost = defaultdict(lambda: D(-1))
    for r in products:
        maxcost[r['product_line']] = max(maxcost[r['product_line']], D(r['standard_cost']))
    expected['04'] = [(r['product_id'], r['product_line'], rounded(D(r['standard_cost'])))
                      for r in sorted(products, key=lambda r: (r['product_line'], int(r['product_id'])))
                      if D(r['standard_cost']) == maxcost[r['product_line']]]
    status_count = Counter(r['order_status'] for r in orders)
    status_value = defaultdict(lambda: D(0))
    for r in orders:
        status_value[r['order_status']] += order_values.get(r['order_id'], D(0))
    expected['05'] = [(s, str(status_count[s]), rounded(status_value[s])) for s in sorted(status_count)]
    expected['06'] = [(r['customer_id'], r['last_name'], r['first_name']) for r in customers
                      if r['customer_id'] not in by_customer]
    states = defaultdict(list)
    for r in customers:
        states[r['state']].append(r)
    extrema = {s: (min(D(r['property_valuation']) for r in rows),
                   max(D(r['property_valuation']) for r in rows)) for s, rows in states.items()}
    expected['07'] = [(r['state'], rounded(D(r['property_valuation'])), r['last_name'], r['first_name'])
                      for r in sorted(customers, key=lambda r: (r['state'], D(r['property_valuation']), int(r['customer_id'])))
                      if D(r['property_valuation']) in extrema[r['state']]]
    lines = defaultdict(set)
    purchase_orders = defaultdict(set)
    for r in items:
        cid = o[r['order_id']]['customer_id']
        lines[cid].add(p[r['product_id']]['product_line'])
        purchase_orders[cid].add(r['order_id'])
    expected['08'] = [(cid, next(iter(lines[cid])), str(len(purchase_orders[cid])))
                      for cid in sorted(lines, key=int) if len(lines[cid]) == 1]
    categories = defaultdict(set)
    for r in items:
        categories[p[r['product_id']]['product_class']].add(r['order_id'])
    cancelled = {r['order_id'] for r in orders if r['order_status'] == 'Cancelled'}
    expected['09'] = [(cat, str(len(ids)), str(len(ids & cancelled)),
                       rounded(D(100) * len(ids & cancelled) / len(ids)))
                      for cat, ids in sorted(categories.items())]
    segments = Counter('High' if len(by_customer[r['customer_id']]) > 10 else
                       'Medium' if len(by_customer[r['customer_id']]) >= 5 else 'Low'
                       for r in customers)
    expected['10'] = [(s, str(segments[s])) for s in ['High', 'Medium', 'Low']]
    gaps = []
    for c in customers:
        dates = sorted(datetime.fromisoformat(r['order_date']) for r in by_customer[c['customer_id']])
        if len(dates) > 1:
            seconds = max(int((b-a).total_seconds()) for a, b in zip(dates, dates[1:]))
            gaps.append((c['customer_id'], c['first_name'], c['last_name'], c['job_title'],
                         rounded(D(seconds)/D(86400), 6)))
    expected['11'] = gaps
    report = []
    for n, rows in expected.items():
        actual_dict = read(ROOT / f'results/q{n}.csv')
        actual = [tuple(r.values()) for r in actual_dict]
        assert actual == rows, f'Q{n} differs from independent CSV calculation'
        report.append({'query': n, 'rows_checked': len(rows), 'passed': True})
    total = sum(order_values.values(), D(0))
    assert sum(brands.values(), D(0)) == total == sum(status_value.values(), D(0))
    assert sum(status_count.values()) == 25000
    assert sum(segments.values()) == 5000
    summary = {'verification': report, 'total_order_value': str(total),
               'orders': len(orders), 'customers': len(customers),
               'customers_without_orders': len(expected['06']),
               'customers_with_one_order': sum(len(v) == 1 for v in by_customer.values()),
               'segments': dict(segments)}
    (ROOT / 'results/verification.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
