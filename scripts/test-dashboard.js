// Minimal DOM/canvas harness for checking the web dashboard's calculation and filter logic.
// Run with Node.js; this is not a real browser-rendering test.
const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');
const dir=path.resolve(__dirname,'../docs');
const handlers={};
class El {
 constructor(id=''){this.id=id;this.value='';this.options=[];this.children=[];this.style={};this.clientWidth=700;this.clientHeight=218;this.textContent=''}
 add(opt){this.options.push(opt)} addEventListener(event,cb){handlers[this.id+':'+event]=cb}
 append(...els){this.children.push(...els)} replaceChildren(){this.children=[];this.textContent=''}
 setAttribute(){} getContext(){return new Proxy({createLinearGradient:()=>({addColorStop(){}})},{get:(t,k)=>t[k]||(()=>{})})}
 click(){this.clicked=true}
}
const ids={};const document={getElementById(id){return ids[id]||(ids[id]=new El(id))},createElement(){return new El()}};
class Option {constructor(text,value){this.text=text;this.value=value}}
const context={document,Option,window:{addEventListener(){}},devicePixelRatio:1,Intl,Map,Set,console,URL,Blob,setTimeout:()=>{}};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(dir,'data.js'),'utf8'),context);
const script=fs.readFileSync(path.join(dir,'index.html'),'utf8').match(/<script>\s*([\s\S]*)<\/script>/)[1];
vm.runInContext(script,context);
assert.equal(ids.orders.textContent,'414');assert.equal(ids.sales.textContent,'₹21,25,333');assert.equal(ids.margin.textContent,'35.7%');
ids.region.value='South';handlers['region:change']();assert.notEqual(ids.orders.textContent,'414');
ids.category.value='Electronics';handlers['category:change']();assert.equal(ids['category-bars'].children.length,1);
handlers['reset:click']();assert.equal(ids.orders.textContent,'414');
assert.equal(ids.products.children.length,8);
console.log('PASS: dashboard KPI calculation, filter updates, reset, and product grouping. Browser rendering not tested.');
