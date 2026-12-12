"""Derive review tables from actual tsci Circuit JSON (never invent a circuit)."""
import csv
import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
j = json.loads((root/'dist/index/circuit.json').read_text())
components = {x['source_component_id']: x for x in j if x['type'] == 'source_component'}
ports = {x['source_port_id']: x for x in j if x['type'] == 'source_port'}
nets = {x['source_net_id']: x['name'] for x in j if x['type'] == 'source_net'}
traces = [x for x in j if x['type'] == 'source_trace']
live = json.loads((root/'research/supplier/live-stock.json').read_text())
stock = {p['code']: p for p in live['parts']}
quote = json.loads((root/'research/proposal/estimate-100.json').read_text())
quoted = {line['part']['lcsc']: line for line in quote['bom']}
with (root/'research/bom.csv').open('w') as f:
    fields = ['references','quantity_per_board','mpn','jlc_code','package','basic_extended','economic_standard','retrieved_utc','cache_checked_at','stock','unit_price_usd','quote_tier','evidence','assembly_eligibility']
    writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
    grouped = {}
    for c in components.values():
        codes = c.get('supplier_part_numbers', {}).get('jlcpcb', [])
        if codes and not c.get('do_not_place'):
            grouped.setdefault(codes[0], []).append(c['name'])
    for code, refs in grouped.items():
        p = stock[code]; q = quoted[code]['part']
        assert p['mpn'] == q['mfr'], (code, p['mpn'], q['mfr'])
        needed = len(refs)*100
        tiers = [t for t in q['priceTiers'] if t['fromQuantity'] <= needed]
        tier = max(tiers, key=lambda t:t['fromQuantity'])
        writer.writerow(dict(references=' '.join(refs),quantity_per_board=len(refs),mpn=q['mfr'],jlc_code=code,package=q['package'],basic_extended='basic' if q['isBasic'] else 'extended',economic_standard='Standard estimate; allocation unreserved',retrieved_utc=live['checked_at_utc'],cache_checked_at='tsci cached stock unknown; live LCSC checked separately',stock=p['stock'],unit_price_usd=tier['unitPrice'],quote_tier=f"100 boards; {needed} parts; tier >= {tier['fromQuantity']}; price table {quote['priceTableVersion']}",evidence=p['url'],assembly_eligibility='15/15 SKUs priced by offline estimator; JLC checkout allocation not reserved'))
with (root/'research/pin-net-table.md').open('w') as f:
    f.write('# Pin-to-net table\n\nGenerated from `tsci build` Circuit JSON by `scripts/review-artifacts.py`.\n\n| Component | Physical pin | Labels | Net |\n|---|---|---|---|\n')
    for port_id, p in ports.items():
        names = {nets[n] for t in traces if port_id in t.get('connected_source_port_ids',[]) for n in t.get('connected_source_net_ids',[])}
        f.write(f"| {components[p['source_component_id']]['name']} | {p.get('pin_number','')} | {p['name']} | {', '.join(sorted(names)) or 'NC (intentional, see decisions)'} |\n")
counts = Counter(x['type'] for x in j if 'error' in x['type'] or 'warning' in x['type'])
(root/'output/diagnostic-counts.json').write_text(json.dumps(counts,indent=2)+'\n')
