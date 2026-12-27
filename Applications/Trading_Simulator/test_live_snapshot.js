const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const crypto=require('node:crypto').webcrypto;
const path=process.argv[2];
if(!path) throw Error('Usage: node test_live_snapshot.js <local .dune file> [steps]');
const steps=Number(process.argv[3] || 60);
assert.ok(Number.isSafeInteger(steps) && steps>0);
const app=fs.readFileSync("app.js","utf8");
const sessionSource=app.slice(app.indexOf("function buildSession("),app.indexOf("async function start()"));
vm.runInNewContext(fs.readFileSync("market.js","utf8")+"\n"+fs.readFileSync("engine.js","utf8")+"\n"+sessionSource+"\n"+`
const d=JSON.parse(fs.readFileSync(path,'utf8'));
assert.match(validate(d)[0],/Yahoo adjusted/);
assert.ok(d.assets.length > 0);
const eq=(a,b)=>assert.ok(Math.abs(a-b)<1e-7*Math.max(1,Math.abs(b)),a+' != '+b);
for(const a of d.assets){
 const first=startDates([a],20)[0];
 const s=buildSession(d,{ids:[a.id],start:first,period:20,capital:10000,mode:'Individual'});
 const scaled=virtualize([a],s.virtual),x=scaled[0],b0=lastBar(x,first);
 assert.equal(b0.c,100);
 const next=dates(scaled)[dates(scaled).indexOf(first)+1], b1=x.bars.find(b=>b.d===next);
 const [c,t,o]=s.costs[a.market];
 const buy=10*b0.c*(1+(c+o)/10000);
 place(s,scaled,{id:a.id,side:'Buy',kind:'Current Close',method:'Quantity',amount:10,tif:'DAY'});
 eq(s.cash,10000-buy);assert.equal(held(s,a.id),10);
 advance(s,scaled,next);eq(s.curve.at(-1)[1],s.cash+10*b1.c);
 place(s,scaled,{id:a.id,side:'Sell',kind:'Current Close',method:'Max',amount:0,tif:'DAY'});
 const sell=10*b1.c*(1-(c+o+t)/10000);
 eq(s.cash,10000-buy+sell);assert.equal(held(s,a.id),0);
 const fill=s.log.filter(z=>z.status==='Filled');assert.equal(fill.length,2);eq(fill[1].profit,sell-buy);
 const bench=buyHold(s,scaled).curve.at(-1)[1],q=Math.floor(10000/(b0.c*(1+(c+o)/10000)));
 eq(bench,10000-q*b0.c*(1+(c+o)/10000)+q*b1.c);
 assert.ok(!s.log.some(x=>x.status==='Dividend'||x.status==='Split'));
 for(const tf of ['D','W','M']) {
  const h=history(x,next,tf);assert.ok(h.length&&h.every(z=>z.d<=next));
  for(const [key,params] of Object.entries(parameters)) assert.ok(study(h,key,params).flat().every(n=>n===null||Number.isFinite(n)),key+' '+tf);
 }
 console.log('PASS individual import, virtual price, buy/advance/sell, FIFO P/L, benchmark, studies:',a.id);
}
const first=startDates(d.assets,steps)[0];assert.ok(first,'No shared playable interval for requested steps');
const s=buildSession(d,{ids:d.assets.map(a=>a.id),start:first,period:steps,capital:10000,mode:'Portfolio'});
const scaled=virtualize(d.assets,s.virtual);
const calendar=dates(scaled);
for(const a of scaled) {
 const b=lastBar(a,first);assert.equal(b.c,100);
 place(s,scaled,{id:a.id,side:'Buy',kind:'Next Open',method:'Quantity',amount:2,tif:'DAY'});
}
for(let i=calendar.indexOf(first)+1;i<=calendar.indexOf(first)+steps;i++) advance(s,scaled,calendar[i]);
assert.ok(s.log.filter(z=>z.status==='Filled').length===d.assets.length);
assert.ok(s.curve.every(z=>Number.isFinite(z[1])));assert.ok(buyHold(s,scaled).curve.every(z=>Number.isFinite(z[1])));
assert.equal(s.day,s.end);
console.log('PASS portfolio '+steps+' steps; '+d.assets.length+' Next Open buys; finite equity and benchmark.');
`, {fs, assert, console, crypto, structuredClone, path, steps});
