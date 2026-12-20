"""Optional: render a static portfolio visualization from clean CSV (requires matplotlib)."""
from pathlib import Path
import csv,collections
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
p=Path(__file__).resolve().parents[1]
r=list(csv.DictReader((p/'data/orders_clean.csv').open()))
bg='#eff5f3'; ink='#17383e'; muted='#60797b'; teal='#007f79'; blue='#4d83b8'
def group(key):
 d=collections.defaultdict(float)
 for x in r: d[x[key]]+=float(x['SalesAmount'])
 return sorted(d.items(),key=lambda a:-a[1])
def inr(n):
 s=str(int(round(n))); return '₹'+(s[:-3][::-1][0:0] if False else format(int(round(n)),','))
def lakh(n):return f'₹{n/1e5:.2f}L'
def box(x,y,w,h):
 fig.add_artist(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008,rounding_size=0.013',edgecolor='#d7e6e1',linewidth=1,facecolor='white',transform=fig.transFigure,zorder=-1))
def label(x,y,s,size=10,color=muted,weight='normal'):
 fig.text(x,y,s,fontsize=size,color=color,fontweight=weight,va='center')
fig=plt.figure(figsize=(15,9.4),facecolor=bg,dpi=120)
fig.add_artist(FancyBboxPatch((0,0.928),1,.072,boxstyle='square,pad=0',facecolor='#17383e',edgecolor='none',transform=fig.transFigure,zorder=-1))
label(.036,.962,'RETAIL INSIGHT  /  SALES ANALYTICS',15,'white','bold'); label(.75,.962,'2025  •  Synthetic data',12,'#b9dad5')
label(.035,.889,'Sales overview',28,ink,'bold'); label(.035,.853,'Portfolio report preview  ·  Full-year revenue, profit and product performance',12)
sales=sum(float(x['SalesAmount']) for x in r);profit=sum(float(x['ProfitAmount']) for x in r);units=sum(int(x['Quantity']) for x in r)
for i,(title,val,sub) in enumerate([('TOTAL SALES',lakh(sales),'After discounts'),('TOTAL PROFIT',lakh(profit),'Sales less product cost'),('TOTAL ORDERS',str(len(r)),f'{units:,} units sold'),('PROFIT MARGIN',f'{profit/sales:.1%}','Revenue retained as profit')]):
 x=.035+i*.238;box(x,.705,.215,.119);label(x+.014,.804,title,11,teal,'bold');label(x+.014,.765,val,27,ink,'bold');label(x+.014,.725,sub,10)
def axes(x,y,w,h):
 ax=fig.add_axes([x,y,w,h]);ax.set_facecolor('white');ax.spines[['top','right','left','bottom']].set_visible(False);ax.tick_params(colors=muted,length=0,labelsize=9);return ax
box(.035,.36,.555,.315);label(.052,.647,'Monthly sales trend',16,ink,'bold')
m=collections.defaultdict(float)
for x in r:m[x['OrderDate'][5:7]]+=float(x['SalesAmount'])
ax=axes(.085,.425,.475,.175);xx=list(range(1,13));ys=[m[f'{i:02d}'] for i in xx]
ax.fill_between(xx,0,ys,color='#d8eeea');ax.plot(xx,ys,color=teal,linewidth=2.5,marker='o',markersize=4);ax.set_xticks(xx,['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']);ax.yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n/1e5:.1f}L'));ax.set_ylim(0,max(ys)*1.20);ax.grid(axis='y',alpha=.22);ax.set_axisbelow(True)
label(.052,.382,f'Highest month: {["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][ys.index(max(ys))]}  ·  {lakh(max(ys))}',10,teal,'bold')
def bars(key,x,y,w,h,title,color):
 box(x,y,w,h);label(x+.018,y+h-.028,title,16,ink,'bold')
 items=group(key);ax=axes(x+.095,y+.035,w-.145,h-.092);names,vals=zip(*items)
 ax.barh(range(len(vals)),vals,color=color,height=.52);ax.set_yticks(range(len(vals)),names);ax.invert_yaxis();ax.set_xlim(0,max(vals)*1.30);ax.set_xticks([])
 for idx,v in enumerate(vals):ax.text(v+max(vals)*.022,idx,lakh(v),va='center',color=ink,fontsize=10,fontweight='medium')
bars('Category',.613,.36,.35,.315,'Sales by category',teal)
bars('Region',.035,.075,.355,.255,'Sales by region',blue)
box(.415,.075,.548,.255);label(.431,.302,'Top products by sales',16,ink,'bold')
cols=[.433,.65,.77,.87]; y=.266
for x,s in zip(cols,['Product','Sales','Profit','Units']):label(x,y,s,10,muted,'bold')
prods=group('Product')[:5]
for i,(name,val) in enumerate(prods):
 y=.233-i*.032; items=[x for x in r if x['Product']==name]
 for x,s in zip(cols,[name,lakh(val),lakh(sum(float(x['ProfitAmount']) for x in items)),str(sum(int(x['Quantity']) for x in items))]):label(x,y,s,11,ink)
label(.035,.04,'414 valid orders  •  INR  •  Static full-dataset visual; interactive companion included in docs/index.html',10)
fig.savefig(p/'assets/dashboard-preview.png',dpi=120,bbox_inches=None)
