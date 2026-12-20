"""Validate source integrity, independent CSV reconciliation and report bindings."""
import csv,json,math,pathlib
p=pathlib.Path(__file__).resolve().parents[1]
raw=list(csv.DictReader((p/'data/orders_raw.csv').open()))
clean=list(csv.DictReader((p/'data/orders_clean.csv').open()))
q=json.loads((p/'data/quality_report.json').read_text())
assert len(raw)==424 and len(clean)==414 and len({r['OrderID'] for r in clean})==414
assert len(raw)-q['invalid_rows_removed']-q['duplicate_rows_removed']==len(clean)
for r in clean:
 assert r['Region'] and int(r['Quantity'])>0 and 0<=int(r['DiscountPct'])<=100
 assert math.isclose(float(r['SalesAmount']),int(r['Quantity'])*int(r['UnitPrice'])*(1-int(r['DiscountPct'])/100),abs_tol=.005)
 assert math.isclose(float(r['ProfitAmount']),float(r['SalesAmount'])-float(r['CostAmount']),abs_tol=.005)
assert abs(sum(float(r['SalesAmount']) for r in clean)-q['total_sales_inr'])<.01
assert abs(sum(float(r['ProfitAmount']) for r in clean)-q['total_profit_inr'])<.01
assert sum(int(r['Quantity']) for r in clean)==q['units']
pbip=json.loads((p/'RetailSales.pbip').read_text())
report=p/pbip['artifacts'][0]['report']['path']
defn=json.loads((report/'definition.pbir').read_text())
model=(report/defn['datasetReference']['byPath']['path']).resolve()
bim=json.loads((model/'model.bim').read_text())
fields={}
for t in bim['model']['tables']:
 fields[t['name']]={'Column':{c['name'] for c in t['columns']},'Measure':{m['name'] for m in t.get('measures',[])}}
visuals=list(report.glob('definition/pages/*/visuals/*/visual.json'))
assert len(visuals)==12
for path in visuals:
 d=json.loads(path.read_text()); assert d['name']==path.parent.name
 pos=d['position']; assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
 for role in d['visual']['query']['queryState'].values():
  for projection in role['projections']:
   kind,e=next(iter(projection['field'].items()))
   assert e['Property'] in fields[e['Expression']['SourceRef']['Entity']][kind]
for path in p.rglob('*.json'): json.loads(path.read_text())
data=(p/'docs/data.js').read_text().removeprefix('window.SALES_DATA = ').strip().removesuffix(';')
assert len(json.loads(data))==len(clean)
print('PASS: row totals, unique keys, calculated amounts, KPI reconciliation, JSON syntax, report paths, 12 visual field bindings, canvas bounds and web data size.')
