const fs = require("node:fs"),
  assert = require("node:assert/strict");
const vm = require("node:vm");
for (let file of ["market", "engine"])
  vm.runInThisContext(fs.readFileSync(file + ".js", "utf8"));
function fixture(n = 12, length = 400) {
  let assets = Array.from({ length: n }, (_, i) => {
    let market = ["KR", "US", "JP"][i % 3],
      id = market + "-T" + i;
    return {
      market,
      id,
      name: "Test " + i,
      code: "T" + i,
      bars: Array.from({ length }, (_, j) => {
        let d = new Date(Date.UTC(2009, 0, 1 + j)).toISOString().slice(0, 10),
          c = Math.round(
            100 + j * 0.05 + 8 * Math.sin(j * 0.3) + 3 * Math.sin(j * 0.8),
          );
        return {
          d,
          o: c - 1,
          h: c + 3,
          l: c - 3,
          c,
          v: 10000 + j,
          fx: [1, 1300, 9][i % 3],
          index: 100,
          open: d + "T" + (market == "US" ? "14" : "00") + ":00:00Z",
          close: d + "T" + (market == "US" ? "21" : "06") + ":00:00Z",
          blocked: 0,
          split: 1,
          dividend: 0,
        };
      }),
    };
  });
  return { assets, schema: 1, basis: "raw", version: "a".repeat(64) };
}
if (process.argv[2] == "fixture") {
  const data = fixture(12, Number(process.argv[3]) || 400);
  data.version = require("node:crypto").createHash("sha256").update(JSON.stringify(data.assets)).digest("hex");
  console.log(JSON.stringify(data));
  return;
}
if (process.argv[2] == "study") {
  let bars = fixture(1).assets[0].bars;
  console.log(
    JSON.stringify({
      bars,
      values: Object.fromEntries(
        Object.entries(parameters).map(([k, args]) => [
          k,
          study(bars, k, args),
        ]),
      ),
    }),
  );
  return;
}
let data = fixture(),
  [a, b] = data.assets;
assert.ok(validate(data).some((x) => x.includes("timestamp unverified")));
for (let patch of [
  { d: a.bars[0].d },
  { fx: 0 },
  { close: "bad" },
  { l: NaN },
  { v: -1 },
]) {
  let temp = structuredClone(data);
  Object.assign(temp.assets[0].bars[1], patch);
  assert.throws(() => validate(temp));
}
for (let tf of ["D", "W", "M"]) {
  let bars = history(a, "2010-01-05", tf);
  assert.equal(bars.at(-1).d, "2010-01-05");
  let before = structuredClone(bars),
    future = a.bars.at(-1);
  future.h = 100000;
  assert.deepEqual(history(a, "2010-01-05", tf), before);
  assert.equal(
    bars.at(-1).v,
    sum(
      a.bars
        .slice(0, 370)
        .slice(-{ D: 1, W: 2, M: 5 }[tf])
        .map((x) => x.v),
    ),
  );
}
let list = [a, b],
  s = session(list, "2010-01-01", 1000, "v");
s.costs.KR = [0, 0, 0, 0];
let buy = {
  id: a.id,
  kind: "Limit",
  price: 100,
  limit: 100,
  method: "Quantity",
  amount: 9,
  tif: "GTC",
  side: "Buy",
};
place(s, list, buy);
assert.equal(freeCash(s), 100);
assert.throws(() => place(s, list, { ...buy, amount: 2 }));
assert.throws(() => place(s, list, { ...buy, amount: 11 }, 1));
assert.equal(s.orders[0].qty, 9);
place(s, list, { ...buy, amount: 4 }, 1);
assert.equal(freeCash(s), 600);
cancel(s, 2);
assert.equal(freeCash(s), 1000);
lastBar(a, s.day).c = 105;
lastBar(a, "2010-01-02").o = 120;
place(s, list, { ...buy, kind: "Next Open" });
advance(s, list, "2010-01-02");
assert.equal(s.log.at(-1).status.startsWith("Rejected"), true);
let bar = lastBar(a, "2010-01-03");
Object.assign(bar, { o: 90, c: 100, h: 110, l: 85 });
place(s, list, { ...buy, amount: 4 });
advance(s, list, bar.d);
assert.equal(s.cash, 640);
place(s, list, { ...buy, amount: 2, kind: "Current Close" });
let sell = { ...buy, side: "Sell", amount: 5, limit: 125 };
place(s, list, sell);
assert.throws(() => place(s, list, { ...sell, amount: 2 }));
Object.assign(lastBar(a, "2010-01-04"), { h: 130, o: 110 });
advance(s, list, "2010-01-04");
assert.equal(s.log.at(-1).profit, 165);
assert.equal(s.log.at(-1).days, 1);
assert.equal(held(s, a.id), 1);
assert(Number.isNaN(metrics(s)["Payoff ratio"]));
place(s, list, { ...buy, amount: 1 });
Object.assign(lastBar(a, "2010-01-05"), { split: 2, dividend: 3 });
advance(s, list, "2010-01-05");
assert.equal(held(s, a.id), 2);
assert.equal(s.cash, 1068);
assert.equal(s.orders.length, 0);
assert.throws(() => advance(s, list, s.day));
let f = session(list, "2010-01-01", 1e7, "v");
place(f, list, { ...buy, id: b.id, kind: "Next Open", amount: 2 });
b.bars = b.bars.filter((x) => x.d != "2010-01-02");
advance(f, list, "2010-01-02");
assert.equal(f.orders.length, 1);
advance(f, list, "2010-01-03");
assert.equal(f.cash, 1e7 - lastBar(b, f.day).o * 1300 * 2 * 1.002);
place(f, list, { ...buy, amount: 1, tif: "DAY", limit: 1 });
advance(f, list, "2010-01-04");
assert.equal(f.log.at(-1).status, "Expired");
console.log("Market, replay, orders, FIFO, FX and actions passed");
let g = session(list, "2010-01-01", 10000, "v");
g.costs.KR = [0, 0, 0, 0];
g.orderCap = 250;
g.positionCap = 400;
let closeOrder = { ...buy, kind: "Current Close" };
place(g, list, { ...closeOrder, method: "Max Order" });
assert.equal(held(g, a.id), 2);
place(g, list, { ...closeOrder, method: "Max Position" });
assert.equal(held(g, a.id), 3);
place(g, list, { ...closeOrder, method: "Amount", amount: 222 });
assert.equal(held(g, a.id), 5);
place(g, list, { ...closeOrder, side: "Sell", method: "Sell All" });
assert.equal(held(g, a.id), 0);
assert.equal(g.cash, 10000);
place(g, list, { ...buy, amount: 1, tif: "GTC" });
lastBar(a, "2010-01-02").blocked = 1;
advance(g, list, "2010-01-02");
assert.equal(g.orders.length, 1);
advance(g, list, "2010-01-03");
assert.equal(g.orders.length, 0);
assert.equal(g.cash, 9910);
console.log("Sizing, suspension and GTC passed");
let taxed = { ...lastBar(a, g.day), tax: 35 };
assert.equal(value(g, a, taxed, "Sell", 100, 10).fee, 3.5);
g.useTax = false;
assert.equal(value(g, a, taxed, "Sell", 100, 10).fee, 0);

// Make a collision that would previously allocate volume to an intraday
// limit before the opening order. No assumed intraday path is observable.
function scenario() {
  const asset = fixture(1).assets[0],
    list = [asset];
  const day = "2010-01-01",
    next = "2010-01-02";
  Object.assign(lastBar(asset, day), { l: 95, h: 105, o: 98, c: 100 });
  Object.assign(lastBar(asset, next), { l: 89, h: 115, o: 110, c: 105, v: 2 });
  let demo = session(list, day, 5000, "test");
  demo.costs.KR = [0, 0, 0, 0];
  const bid = { ...buy, amount: 2, limit: 90 };
  place(demo, list, bid);
  place(demo, list, { ...bid, kind: "Next Open" });
  assert.throws(() => advance(demo, list, "2010-01-03"));
  assert.equal(demo.day, day);
  advance(demo, list, next);
  assert.equal(demo.log[2].price, 110);
  assert.equal(demo.log[2].timing, "Open");
  assert.equal(demo.orders[0].num, 1);
  Object.assign(lastBar(asset, "2010-01-03"), { l: 80, h: 120, o: 99, c: 105 });
  advance(demo, list, "2010-01-03");
  assert.equal(demo.log.at(-1).price, 90);
  assert.match(demo.log.at(-1).timing, /unknown/);
  place(demo, list, { ...bid, side: "Sell", limit: 115 });
  Object.assign(lastBar(asset, "2010-01-04"), {
    l: 110,
    h: 140,
    o: 130,
    c: 125,
  });
  advance(demo, list, "2010-01-04");
  assert.equal(demo.log.at(-1).price, 130);
  assert.equal(demo.log.at(-1).profit, 40);
  place(demo, list, {
    ...bid,
    kind: "Next Open",
    method: "Amount",
    amount: 250,
  });
  Object.assign(lastBar(asset, "2010-01-05"), {
    l: 110,
    h: 140,
    o: 130,
    c: 125,
  });
  advance(demo, list, "2010-01-05");
  assert.match(demo.log.at(-1).status, /budget/);
  assert.equal(held(demo, asset.id), 2);
  assert.throws(() => place({ ...demo, review: true }, list, bid));
  return [demo.log, demo.cash, demo.positions, demo.curve];
}
assert.deepEqual(scenario(), scenario());
console.log(
  "Open priority, deferred volume, limits, gap budget and deterministic replay passed",
);
let stale = fixture();
let usbar = stale.assets[1].bars[0];
usbar.fxKnownAt = usbar.close;
assert.throws(() => validate(stale));
let shifted = fixture();
shifted.assets[0].bars.shift();
validate(shifted);
shifted.assets[0].bars.splice(15, 1);
assert.throws(() => validate(shifted), /Missing session/);
const nativeAsset = fixture(2).assets[1];
nativeAsset.bars = nativeAsset.bars.map(({ d, o, h, l, c, v }) => ({
  d,
  o,
  h,
  l,
  c,
  v,
}));
const partial = {
  schema: 1,
  basis: "price-only",
  version: "d".repeat(64),
  assets: [nativeAsset],
};
assert.match(validate(partial)[0], /No FX/);
assert.throws(() => validate({ ...partial, basis: "raw" }));
let local = session([nativeAsset], "2010-01-01", 100000, "test");
local.localCurrency = "USD";
let first = lastBar(nativeAsset, local.day).c;
place(local, [nativeAsset], {
  ...buy,
  id: nativeAsset.id,
  kind: "Current Close",
  amount: 2,
});
assert.ok(Math.abs(100000 - local.cash - 2 * first * 1.001) < 1e-8);
place(local, [nativeAsset], {
  ...sell,
  id: nativeAsset.id,
  kind: "Next Open",
  amount: 1,
});
place(local, [nativeAsset], {
  ...sell,
  id: nativeAsset.id,
  kind: "Next Open",
  amount: 1,
});
advance(local, [nativeAsset], "2010-01-02");
assert.equal(held(local, nativeAsset.id), 0);
assert.ok(
  Math.abs(
    local.log.at(-1).profit -
      (lastBar(nativeAsset, local.day).o * 0.999 - first * 1.001),
  ) < 1e-8,
);
assert.equal(local.log.at(-1).fx, undefined);
console.log("Native price-only replay passed");
