"""Generate deterministic sample data, cleaned CSV, DAX and Power BI project source."""
from pathlib import Path
from datetime import date, timedelta
from decimal import Decimal
import csv, json, random, base64, uuid, collections, hashlib

ROOT = Path(__file__).resolve().parents[1]
def write(path, obj):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
def txt(path, content):
    p=ROOT/path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding='utf-8')
def csvwrite(path, rows):
    with (ROOT/path).open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

random.seed(2025)
catalog = [
    ('Electronics','Headphones',2499,1450), ('Electronics','Smart Watch',4999,3350),
    ('Home','Desk Lamp',1299,710), ('Home','Storage Set',899,490),
    ('Fashion','Sneakers',1999,1080), ('Fashion','Backpack',1599,850),
    ('Accessories','Water Bottle',699,290), ('Accessories','Phone Case',499,170)
]
regions=['North','South','East','West']
raw=[]
for month in range(1,13):
    for i in range(28+month):
        category,product,price,cost=random.choices(catalog,weights=[16,11,12,9,14,13,13,12])[0]
        region=random.choices(regions,weights=[28,33,16,23])[0]
        quantity=random.randint(1,5)
        disc=random.choice([0,5,10,15,20])
        d=date(2025,month,random.randint(1,28))
        raw.append(dict(OrderID=f'ORD-{len(raw)+1:04d}',OrderDate=d.isoformat(),Region=region,Category=category,Product=product,Channel=random.choice(['Online','Retail']),Quantity=quantity,UnitPrice=price,UnitCost=cost,DiscountPct=disc))
# Deliberate source defects: repeated IDs, inconsistent case/spacing, missing dimension, invalid inputs.
for i in [5,42,100,210]: raw[i]['Region']=' '+raw[i]['Region'].lower()+' '
for i in [9,44,151]: raw[i]['Category']=' '+raw[i]['Category'].upper()+' '
for i in [31,230]: raw[i]['Region']=''
for i in [70,105]: raw[i]['Channel']=' online '
for i in [12,88,139,188,290,330]: raw.append(raw[i].copy())
for i, (field,value) in enumerate([('Quantity',0),('OrderDate','bad date'),('UnitPrice',''),('DiscountPct',120)]):
    bad=raw[20+i].copy();bad['OrderID']=f'BAD-{i+1:02d}';bad[field]=value;raw.append(bad)
csvwrite('data/orders_raw.csv',raw)

clean=[]; rejected=duplicates=0; seen=set()
for row in raw:
    try:
        r=row.copy()
        r['OrderID']=str(r['OrderID']).strip()
        r['OrderDate']=date.fromisoformat(r['OrderDate']).isoformat()
        for k in ['Quantity','UnitPrice','UnitCost','DiscountPct']: r[k]=int(r[k])
        assert r['OrderID'] and r['Quantity']>0 and r['UnitPrice']>0 and r['UnitCost']>=0 and 0<=r['DiscountPct']<=100
        for k in ['Region','Category','Channel']: r[k]=r[k].strip().title() or 'Unknown'
        r['Product']=r['Product'].strip().title() or 'Unknown'
    except (ValueError,TypeError,AssertionError): rejected+=1; continue
    if r['OrderID'] in seen: duplicates+=1; continue
    seen.add(r['OrderID'])
    r['SalesAmount']=float(Decimal(r['Quantity']*r['UnitPrice'])*(100-r['DiscountPct'])/100)
    r['CostAmount']=r['Quantity']*r['UnitCost']
    r['ProfitAmount']=round(r['SalesAmount']-r['CostAmount'],2)
    clean.append(r)
csvwrite('data/orders_clean.csv',clean)
sales=round(sum(x['SalesAmount'] for x in clean),2); profit=round(sum(x['ProfitAmount'] for x in clean),2)
qa={'raw_rows':len(raw),'invalid_rows_removed':rejected,'duplicate_rows_removed':duplicates,'clean_rows':len(clean),'unique_orders':len(seen),'unknown_region_rows':sum(x['Region']=='Unknown' for x in clean),'total_sales_inr':sales,'total_profit_inr':profit,'profit_margin':round(profit/sales,8),'units':sum(x['Quantity'] for x in clean),'average_order_value_inr':round(sales/len(seen),2)}
assert qa['raw_rows']==qa['clean_rows']+rejected+duplicates
assert len(clean)==len(seen)
write('data/quality_report.json',qa)
def grouped(key):
    g=collections.defaultdict(float)
    for r in clean:g[r[key]]+=r['SalesAmount']
    return {k:round(v,2) for k,v in sorted(g.items(),key=lambda x:-x[1])}
write('data/summary.json',{'kpis':qa,'sales_by_category':grouped('Category'),'sales_by_region':grouped('Region'),'sales_by_product':grouped('Product')})
encoded=base64.b64encode((ROOT/'data/orders_raw.csv').read_bytes()).decode()
m=f'''let
    // Embedded CSV keeps the PBIP portable. To use your own file, replace Input with File.Contents("C:\\path\\orders_raw.csv").
    Input = Binary.FromText("{encoded}", BinaryEncoding.Base64),
    Source = Csv.Document(Input,[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    TextClean = Table.TransformColumns(Headers, {{
        {{"OrderID", each Text.Trim(Text.From(_)), type text}},
        {{"Region", each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Proper(Text.Trim(_)), type text}},
        {{"Category", each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Proper(Text.Trim(_)), type text}},
        {{"Product", each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Proper(Text.Trim(_)), type text}},
        {{"Channel", each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Proper(Text.Trim(_)), type text}}
    }}),
    SafeTypes = Table.TransformColumns(TextClean, {{
        {{"OrderDate", each try Date.FromText(_, [Format="yyyy-MM-dd", Culture="en-US"]) otherwise null, type date}},
        {{"Quantity", each try Int64.From(Number.FromText(_, "en-US")) otherwise null, Int64.Type}},
        {{"UnitPrice", each try Number.FromText(_, "en-US") otherwise null, Currency.Type}},
        {{"UnitCost", each try Number.FromText(_, "en-US") otherwise null, Currency.Type}},
        {{"DiscountPct", each try Number.FromText(_, "en-US") otherwise null, type number}}
    }}),
    ValidRows = Table.SelectRows(SafeTypes, each [OrderID] <> null and [OrderID] <> "" and [OrderDate] <> null and [Quantity] <> null and [Quantity] > 0 and [UnitPrice] <> null and [UnitPrice] > 0 and [UnitCost] <> null and [UnitCost] >= 0 and [DiscountPct] <> null and [DiscountPct] >= 0 and [DiscountPct] <= 100),
    UniqueOrders = Table.Distinct(Table.Buffer(ValidRows), {{"OrderID"}}),
    Sales = Table.AddColumn(UniqueOrders, "SalesAmount", each Number.Round([Quantity]*[UnitPrice]*(1-[DiscountPct]/100), 2), Currency.Type),
    Cost = Table.AddColumn(Sales, "CostAmount", each [Quantity]*[UnitCost], Currency.Type),
    Profit = Table.AddColumn(Cost, "ProfitAmount", each [SalesAmount]-[CostAmount], Currency.Type)
in
    Profit
'''
txt('power-query/Sales.pq',m)
date_m='''let
    First = #date(2025,1,1),
    Last = #date(2025,12,31),
    Dates = List.Dates(First, Duration.Days(Last-First)+1, #duration(1,0,0,0)),
    Calendar = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Calendar,{{"Date",type date}}),
    Year = Table.AddColumn(Typed,"Year",each Date.Year([Date]),Int64.Type),
    MonthNumber = Table.AddColumn(Year,"MonthNumber",each Date.Month([Date]),Int64.Type),
    Month = Table.AddColumn(MonthNumber,"Month",each Date.ToText([Date],"MMM","en-US"),type text),
    YearMonth = Table.AddColumn(Month,"YearMonth",each Date.ToText([Date],"yyyy-MM","en-US"),type text)
in
    YearMonth
'''
txt('power-query/Calendar.pq',date_m)
measures=[
 ('Total Sales','SUM(Sales[SalesAmount])','₹#,0.00'),
 ('Total Profit','SUM(Sales[ProfitAmount])','₹#,0.00'),
 ('Total Orders','DISTINCTCOUNT(Sales[OrderID])','#,0'),
 ('Profit Margin','DIVIDE([Total Profit], [Total Sales], 0)','0.0%'),
 ('Units Sold','SUM(Sales[Quantity])','#,0'),
 ('Average Order Value','DIVIDE([Total Sales], [Total Orders], 0)','₹#,0.00'),
 ('Previous Month Sales','CALCULATE([Total Sales], DATEADD(\'Calendar\'[Date], -1, MONTH))','₹#,0.00'),
 ('MoM Sales Growth','DIVIDE([Total Sales] - [Previous Month Sales], [Previous Month Sales])','0.0%')]
txt('dax/measures.dax','// Create measures one at a time in Power BI Desktop.\n\n'+'\n\n'.join(f'{n} = {e}' for n,e,_ in measures)+'\n')
# Source-control friendly model. Import mode, embedded raw data, calendar relationship.
def col(name,kind,**kwargs):
    d={'name':name,'dataType':kind,'sourceColumn':name,'summarizeBy':'none'}
    d.update(kwargs);return d
sales_cols=[col(k,'string') for k in ['OrderID','Region','Category','Product','Channel']]
sales_cols += [col('OrderDate','dateTime',formatString='yyyy-MM-dd'),col('Quantity','int64',summarizeBy='sum'),col('DiscountPct','double',formatString='0')]
sales_cols += [col(k,'decimal',formatString='₹#,0.00',summarizeBy='sum') for k in ['UnitPrice','UnitCost','SalesAmount','CostAmount','ProfitAmount']]
calendar_cols=[col('Date','dateTime',formatString='yyyy-MM-dd',isKey=True),col('Year','int64'),col('MonthNumber','int64',isHidden=True),col('Month','string',sortByColumn='MonthNumber'),col('YearMonth','string')]
def partition(name,expr):return {'name':name,'mode':'import','source':{'type':'m','expression':expr.splitlines()}}
def guid(n):return str(uuid.uuid5(uuid.NAMESPACE_DNS,n))
tables=[
 {'name':'Sales','columns':sales_cols,'measures':[{'name':n,'expression':e,'formatString':f,'lineageTag':guid(n)} for n,e,f in measures],'partitions':[partition('Sales',m)],'lineageTag':guid('Sales')},
 {'name':'Calendar','dataCategory':'Time','columns':calendar_cols,'partitions':[partition('Calendar',date_m)],'lineageTag':guid('Calendar')}
]
for t in tables:
    for c in t['columns']:c['lineageTag']=guid(t['name']+'.'+c['name'])
model={'name':'RetailSales','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','tables':tables,'relationships':[{'name':guid('CalendarSales'),'fromTable':'Sales','fromColumn':'OrderDate','toTable':'Calendar','toColumn':'Date','crossFilteringBehavior':'oneDirection'}],'annotations':[{'name':'PBI_QueryOrder','value':'["Sales","Calendar"]'},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
schema='https://developer.microsoft.com/json-schemas/fabric/'
write('RetailSales.pbip',{'$schema':schema+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'RetailSales.Report'}}],'settings':{'enableAutoRecovery':True}})
write('RetailSales.SemanticModel/definition.pbism',{'$schema':schema+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'4.0','settings':{'qnaEnabled':False}})
write('RetailSales.SemanticModel/model.bim',model)
write('RetailSales.Report/definition.pbir',{'$schema':schema+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../RetailSales.SemanticModel'}}})
for typ in ['Report','SemanticModel']:
    write(f'RetailSales.{typ}/.platform',{'$schema':schema+'gitIntegration/platformProperties/2.0.0/schema.json','metadata':{'type':typ,'displayName':'Retail Sales'},'config':{'version':'2.0','logicalId':guid(typ)}})
R='RetailSales.Report/definition/'
def rs(kind,version):return schema+f'item/report/definition/{kind}/{version}/schema.json'
write(R+'version.json',{'$schema':rs('versionMetadata','1.0.0'),'version':'2.0.0'})
# Reference a built-in theme; separately provide a custom theme for manual import.
theme='CY24SU10'
write(R+'report.json',{'$schema':rs('report','1.0.0'),'themeCollection':{'baseTheme':{'name':theme,'reportVersionAtImport':'5.61','type':'SharedResources'}},'resourcePackages':[{'name':'SharedResources','type':'SharedResources','items':[{'name':theme,'path':f'BaseThemes/{theme}.json','type':'BaseTheme'}]}]})
write('assets/retail-theme.json',{'name':'Retail Insight','dataColors':['#007F79','#4D83B8','#E0A34D','#7A6EB0','#7BBEAC','#D16C5B'],'background':'#F2F6F7','foreground':'#17353B','tableAccent':'#007F79'})
pid=hashlib.sha1(b'retail overview').hexdigest()[:20]
write(R+'pages/pages.json',{'$schema':rs('pagesMetadata','1.0.0'),'pageOrder':[pid],'activePageName':pid})
P=R+f'pages/{pid}/'
write(P+'page.json',{'$schema':rs('page','2.1.0'),'name':pid,'displayName':'Retail Sales Overview','displayOption':'FitToPage','height':720,'width':1280})
def projection(table,field,kind='Column'):
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':table}},'Property':field}},'queryRef':f'{table}.{field}','nativeQueryRef':field}
def lit(s):return {'expr':{'Literal':{'Value':"'"+s.replace("'","''")+"'"}}}
def visual(name,typ,x,y,w,h,roles,title=None,sort=None):
    vid=hashlib.sha1(name.encode()).hexdigest()[:20]
    z=len(list((ROOT/P/'visuals').glob('*')))*1000
    query={'queryState':{role:{'projections':plist} for role,plist in roles.items()}}
    if sort:
        query['sortDefinition']={'sort':[{'field':sort[0]['field'],'direction':sort[1]}],'isDefaultSort':False}
    v={'visualType':typ,'query':query,'drillFilterOtherVisuals':True}
    if title:v['visualContainerObjects']={'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':lit(title)}}]}
    write(P+f'visuals/{vid}/visual.json',{'$schema':rs('visualContainer','2.7.0'),'name':vid,'position':{'x':x,'y':y,'z':z,'height':h,'width':w,'tabOrder':z},'visual':v})
mp=lambda n:projection('Sales',n,'Measure')
cp=lambda n:projection('Sales',n)
for idx,n in enumerate(['Total Sales','Total Profit','Total Orders','Profit Margin']):
    visual(n,'cardVisual',20+idx*315,12,300,100,{'Data':[mp(n)]})
visual('Region filter','slicer',20,125,300,80,{'Values':[cp('Region')]},'Region')
visual('Category filter','slicer',335,125,300,80,{'Values':[cp('Category')]},'Category')
visual('Channel filter','slicer',650,125,300,80,{'Values':[cp('Channel')]},'Channel')
visual('Month filter','slicer',965,125,295,80,{'Values':[projection('Calendar','Month')]},'Month')
month=projection('Calendar','YearMonth')
visual('Sales trend','lineChart',20,220,760,230,{'Category':[month],'Y':[mp('Total Sales')]},'Monthly sales (INR)',(month,'Ascending'))
visual('Category sales','barChart',795,220,465,230,{'Category':[cp('Category')],'Y':[mp('Total Sales')]},'Sales by category',(mp('Total Sales'),'Descending'))
visual('Region sales','columnChart',20,465,500,235,{'Category':[cp('Region')],'Y':[mp('Total Sales')]},'Sales by region',(mp('Total Sales'),'Descending'))
visual('Product performance','tableEx',535,465,725,235,{'Values':[cp('Product'),mp('Total Sales'),mp('Total Profit'),mp('Units Sold')]},'Product performance',(mp('Total Sales'),'Descending'))
txt('.gitignore','**/.pbi/localSettings.json\n**/.pbi/cache.abf\n**/.pbi/unappliedChanges.json\n__pycache__/\n')
# JSON embedded directly in static portfolio site to work offline and on GitHub Pages.
txt('docs/data.js','window.SALES_DATA = '+json.dumps(clean,separators=(',',':'))+';\n')
print(json.dumps(qa,indent=2))
print('Category sales:',grouped('Category'))
print('Region sales:',grouped('Region'))
print('Product sales:',grouped('Product'))
