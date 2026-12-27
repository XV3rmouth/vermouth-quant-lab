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
  console.log(JSON.stringify(fixture(12, Number(process.argv[3]) || 400)));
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

// Cycle win rate: completed cycles per asset, with and without fees.
{
  let rec = (id, side, qty, total, gross) => ({
    id,
    side,
    qty,
    total,
    gross,
    status: "Filled",
  });
  let log = [
    rec("A", "Buy", 10, 1010, 1000),
    rec("A", "Buy", 10, 1010, 1000),
    rec("B", "Buy", 4, 400, 400),
    rec("A", "Sell", 5, 1440, 1500),
    rec("B", "Sell", 4, 420, 400),
    rec("A", "Sell", 15, 2970, 3000),
    rec("A", "Buy", 10, 1010, 1000),
    rec("A", "Sell", 10, 990, 1000),
    rec("A", "Buy", 5, 505, 500),
    { ...rec("C", "Buy", 1, 999, 999), status: "Rejected" },
  ];
  let cs = cycleStats({ log }, 0);
  assert.equal(cs.fees.cycles, 3);
  assert.equal(cs.fees.wins, 2);
  assert.equal(cs.fees.losses, 1);
  assert.equal(cs.fees.zero, 0);
  assert.equal(cs.fees.open, 1);
  assert.ok(Math.abs(cs.fees.rate - 2 / 3) < 1e-12);
  assert.equal(cs.gross.cycles, 3);
  assert.equal(cs.gross.wins, 1);
  assert.equal(cs.gross.losses, 0);
  assert.equal(cs.gross.zero, 2);
  assert.equal(cs.gross.open, 1);
  assert.equal(cs.gross.rate, 1);

  // Zero P/L only counts as zero after rounding to display precision.
  let tiny = [rec("D", "Buy", 1, 100.2, 100.2), rec("D", "Sell", 1, 100.6, 100.6)];
  let t0 = cycleStats({ log: tiny }, 0);
  assert.equal(t0.fees.zero, 1);
  assert.equal(t0.fees.rate, NaN);
  let t2 = cycleStats({ log: tiny }, 2);
  assert.equal(t2.fees.wins, 1);
  assert.ok(Math.abs(t2.fees.rate - 1) < 1e-12);

  // No completed cycles: rate is NaN, not 0.
  let none = cycleStats({ log: [rec("E", "Buy", 1, 10, 10)] }, 0);
  assert.equal(none.fees.cycles, 0);
  assert.equal(none.fees.open, 1);
  assert.ok(Number.isNaN(none.fees.rate));
}
console.log("Cycle win rate passed");

// Splits change the share count inside a cycle; dividends belong to the open cycle.
{
  let buy = { id: "A", side: "Buy", qty: 10, total: 1000, gross: 1000, status: "Filled" };
  let sell = (qty, total) => ({ id: "A", side: "Sell", qty, total, gross: total, status: "Filled" });
  let split = { id: "A", status: "Split", ratio: 2 };
  let half = cycleStats({ log: [buy, split, sell(10, 600)] }, 0);
  assert.equal(half.fees.cycles, 0);
  assert.equal(half.fees.open, 1);
  let full = cycleStats({ log: [buy, split, sell(10, 600), sell(10, 600)] }, 0);
  assert.equal(full.fees.cycles, 1);
  assert.equal(full.fees.wins, 1);
  let reverse = cycleStats({ log: [buy, { ...split, ratio: 0.5 }, sell(5, 900)] }, 0);
  assert.equal(reverse.fees.cycles, 1);
  assert.equal(reverse.fees.losses, 1);
  let paid = cycleStats({ log: [buy, { id: "A", status: "Dividend", total: 50 }, sell(10, 980)] }, 0);
  assert.equal(paid.fees.wins, 1);
  assert.equal(paid.gross.wins, 1);
}
console.log("Cycle split and dividend handling passed");

// Buy and hold: equal cash, start close, buy fees, splits and dividends.
{
  let bar = (d, c, extra) => ({ d, o: c, h: c, l: c, c, v: 1000, fx: 1, split: 1, dividend: 0, blocked: false, tax: null, ...extra });
  let a = { id: "KR-A", market: "KR", bars: [bar("2019-12-31", 50), bar("2020-01-02", 100), bar("2020-01-03", 55, { split: 2 }), bar("2020-01-06", 60, { dividend: 1 }), bar("2020-01-07", 999)] };
  let b = { id: "KR-B", market: "KR", bars: [bar("2020-01-03", 10), bar("2020-01-06", 20)] };
  let run = { start: "2020-01-02", initial: 2000, costs: { KR: [100, 0, 0, 0] }, curve: [["2020-01-02", 0], ["2020-01-03", 0], ["2020-01-06", 0]] };
  let r = buyHold(run, [a, b]);
  let cashA = 1000 - 9 * 101, cashB = 1000 - 99 * 10.1;
  assert.deepEqual(r.curve.map((x) => x[0]), ["2020-01-02", "2020-01-03", "2020-01-06"]);
  assert.ok(Math.abs(r.curve[0][1] - (cashA + 900 + 1000)) < 1e-8);
  assert.ok(Math.abs(r.curve[1][1] - (cashA + 18 * 55 + cashB + 990)) < 1e-8);
  assert.ok(Math.abs(r.curve[2][1] - (cashA + 18 + 18 * 60 + cashB + 99 * 20)) < 1e-8);
  assert.equal(r.held, 2);
  let poor = buyHold({ ...run, initial: 150 }, [a, b]);
  assert.equal(poor.held, 1);
  assert.equal(poor.curve[0][1], 150);
}
console.log("Buy and hold benchmark passed");

{
  let data = fixture(12, 700),
    list = data.assets;
  validate(data);
  let scale = virtualScale(list.slice(0, 3), list[0].bars[200].d),
    virtual = virtualize(list.slice(0, 3), scale);
  for (let [i, a] of virtual.entries()) {
    assert.equal(a.bars[200].c, 100);
    assert.equal(a.bars[200].fx, 1);
    let raw = list[i].bars[210];
    assert.ok(Math.abs(a.bars[210].c / 100 - raw.c / list[i].bars[200].c) < 1e-6);
    assert.ok(Math.abs(a.bars[210].cap * a.bars[210].c - raw.v * raw.c) / (raw.v * raw.c) < 1e-6);
  }
  let start = list[0].bars[200].d,
    s = session(virtual, start, 10000000, data.version);
  s.end = virtual[0].bars[205].d;
  place(s, virtual, { id: virtual[0].id, side: "Buy", kind: "Current Close", method: "Quantity", amount: 10, tif: "DAY" });
  assert.equal(held(s, virtual[0].id), 10);
  for (let j = 201; j <= 205; j++) advance(s, virtual, virtual[0].bars[j].d);
  assert.throws(() => advance(s, virtual, virtual[0].bars[206].d), /over/);

  let days = dates(list.slice(0, 2)),
    valid = startDates(list.slice(0, 2), 120);
  assert.ok(valid.length);
  for (let day of [valid[0], valid.at(-1)]) {
    assert.ok(list[0].bars.filter((b) => b.d < day).length >= 60);
    assert.ok(days.indexOf(day) + 120 < days.length);
  }
  assert.equal(startDates(list.slice(0, 2), 100000).length, 0);
  let ids = list.slice(0, 1).map((a) => a.id),
    cut = valid.length - 40,
    seen = [{ mode: "Individual", ids, start: days[0], day: startDates(list.slice(0, 1), 20)[cut] }];
  for (let r of [0, 0.5, 0.999])
    assert.ok(pickStart(list.slice(0, 1), 20, seen, () => r) > seen[0].day);
  let picked = pickAssets(list, 3, 20);
  assert.equal(new Set(picked.map((a) => a.id)).size, 3);
  assert.equal(pickAssets(list, 13, 20), null);
  console.log("Virtual prices, period and random selection passed");
}

{
  let data = fixture(3, 700),
    list = data.assets;
  validate(data);
  let a = list[0],
    i = a.bars.findIndex((b, j) => j > 250 && a.bars[j + 1].o > b.c),
    j = a.bars.findIndex((b, k) => k > 250 && a.bars[k + 1].o < b.c);
  for (let k of [i, j]) {
    let s = session(list.slice(0, 1), a.bars[k].d, 10000, data.version),
      order = { id: a.id, side: "Buy", kind: "Next Open", method: "Max", amount: 0, tif: "DAY" };
    place(s, list.slice(0, 1), order);
    advance(s, list.slice(0, 1), a.bars[k + 1].d);
    let fill = s.log.at(-1);
    assert.equal(fill.status, "Filled");
    assert.ok(s.cash >= 0);
    assert.ok(s.cash < fill.total / fill.qty);
    place(s, list.slice(0, 1), { ...order, side: "Sell", kind: "Current Close" });
    assert.equal(held(s, a.id), 0);
  }
  console.log("Max buy and max sell passed");
}

{
  let data = fixture(3, 700),
    list = data.assets.slice(0, 1);
  validate(data);
  let a = list[0],
    s = session(list, a.bars[300].d, 10000, data.version),
    order = { id: a.id, side: "Buy", kind: "Current Close", method: "Quantity", amount: 5, tif: "DAY" };
  for (let amount of [0, -1, 1.5, NaN])
    assert.throws(() => place(s, list, { ...order, amount }));
  assert.throws(() => place(s, list, { ...order, side: "Sell", amount: 1 }), /short/);
  assert.throws(() => place(s, list, { ...order, side: "Sell", method: "Max" }));
  place(s, list, order);
  assert.throws(() => place(s, list, { ...order, side: "Sell", amount: 6 }), /short/);
  place(s, list, { ...order, side: "Sell", kind: "Next Open", amount: 3 });
  assert.throws(() => place(s, list, { ...order, side: "Sell", amount: 3 }), /short/);
  advance(s, list, a.bars[301].d);
  assert.equal(held(s, a.id), 2);
  console.log("Positive whole quantities and no short selling passed");
}

// Reject malformed input without silently turning it into a different order.
{
  for (const invalid of ["-1", "1.5", "0.5", "1e3", "x", "", "0", "1,00", "9007199254740992"])
    assert.throws(() => parseOrderQuantity(invalid), /positive whole number/);
  for (const [raw, qty] of [["1", 1], ["001", 1], ["1,000", 1000], [" 20 ", 20], ["9007199254740991", Number.MAX_SAFE_INTEGER]])
    assert.equal(parseOrderQuantity(raw), qty);
  console.log("Strict order quantity input passed");
}

// Cost changes before first activity establish the benchmark; later edits do not rewrite it.
{
  const { assets: [a] } = fixture(1);
  const s = session([a], a.bars[370].d, 10000, "fees");
  const fees = (bps) => Object.fromEntries(Object.keys(initialCosts).map(m => [m, [bps, 0, 0, 0]]));
  snapshotBenchmark(s);
  setSessionCosts(s, fees(10), true);
  assert.equal(s.benchmarkCosts.costs.KR[0], 10);
  const order = { id: a.id, side: "Buy", kind: "Current Close", method: "Quantity", amount: 1, tif: "DAY" };
  place(s, [a], order);
  const before = buyHold(s, [a]);
  setSessionCosts(s, fees(500), true);
  assert.equal(s.costs.KR[0], 500);
  assert.deepEqual(buyHold(s, [a]), before);
  assert.equal(s.benchmarkCosts.costs.KR[0], 10);
  advance(s, [a], a.bars[371].d);
  const after = buyHold(s, [a]);
  assert.equal(after.curve[0][1], before.curve[0][1]);
  assert.equal(after.curve.length, 2);
  const saved = JSON.parse(JSON.stringify(s));
  ensureBenchmark(saved);
  assert.deepEqual(buyHold(saved, [a]), after);
  delete saved.benchmarkCosts;
  ensureBenchmark(saved);
  assert.ok(saved.benchmarkCosts.legacy);
  const migrated = buyHold(saved, [a]);
  setSessionCosts(saved, fees(200), true);
  assert.deepEqual(buyHold(saved, [a]), migrated);
  const pending = session([a], a.bars[370].d, 10000, "pending");
  place(pending, [a], { ...order, kind: "Next Open" });
  const old = structuredClone(pending);
  assert.throws(() => setSessionCosts(pending, fees(9), true), /Cancel orders first/);
  assert.deepEqual(pending, old);
  for (const bad of [NaN, Infinity, -1, 1001]) {
    const invalid = fees(1);
    invalid.KR[0] = bad;
    assert.throws(() => setSessionCosts(pending, invalid, true), /Check fees/);
  }
  console.log("Benchmark cost freeze, migration and cost validation passed");
}

// Virtual and local-currency accounts never charge FX; genuine foreign currency accounts still do.
{
  const s = session([b], b.bars[0].d, 1e7, "fx");
  const bar = { ...b.bars[0], fx: 1 };
  const costs = structuredClone(s.costs);
  costs.US = [0, 0, 0, 100];
  s.costs = costs;
  assert.equal(value(s, b, bar, "Buy", 100, 1).fee, 1);
  s.virtual = {};
  assert.equal(value(s, b, bar, "Buy", 100, 1).fee, 0);
  assert.equal(value(s, b, { ...bar, fx: 1300 }, "Buy", 100, 1).total, 100);
  setSessionCosts(s, costs, true);
  assert.equal(s.costs.US[3], 0);
  delete s.virtual;
  s.localCurrency = "USD";
  s.costs.US[3] = 100;
  assert.equal(value(s, b, bar, "Sell", 100, 1).fee, 0);
  console.log("Virtual and local-currency FX exclusion passed");
}

// Tie cases must classify equal-sized positive and negative P/L symmetrically.
{
  const fill = (id, side, price) => ({ id, status: "Filled", side, qty: 1, gross: price, total: price });
  const s = { log: [fill("A","Buy",10),fill("A","Sell",10.5),
    fill("B","Buy",10),fill("B","Sell",9.5)] };
  for (const stats of Object.values(cycleStats(s, 0))) {
    assert.equal(stats.wins, 1);
    assert.equal(stats.losses, 1);
    assert.equal(stats.rate, 0.5);
  }
  console.log("Symmetric cycle P/L rounding passed");
}

// An extreme gap cannot turn a valid maximum order into an unsafe integer fill.
{
  const bar = (d, c) => ({ d, o: c, h: c, l: c, c, v: 1e20, fx: 1,
    split: 1, dividend: 0, blocked: 0, open: d + "T00:00:00Z" });
  const a = { id: "KR-GAP", market: "KR", bars: [bar("2020-01-02", 100), bar("2020-01-03", 1e-16)] };
  const s = session([a], a.bars[0].d, 10000, "gap");
  place(s, [a], { id: a.id, side: "Buy", kind: "Next Open", method: "Max", amount: 0, tif: "DAY" });
  advance(s, [a], a.bars[1].d);
  assert.equal(s.cash, 10000);
  assert.equal(held(s, a.id), 0);
  assert.match(s.log.at(-1).status, /^Rejected/);
  assert.ok(Number.isSafeInteger(s.log.at(-1).qty));
  console.log("Unsafe gap recalculation rejected without account mutation");
}

{
  const data = fixture(2, 200);
  data.basis = "price-only";
  data.assets = data.assets.map((a, i) => ({
    market: i ? "X-NSI" : "X-LSE", code: i ? "RELIANCE.NS" : "VOD.L",
    name: "Synthetic", price_model: "yahoo-total-return-adjusted",
    exchange: i ? "NSI" : "LSE", currency: i ? "INR" : "GBp",
    timezone: i ? "Asia/Kolkata" : "Europe/London",
    calendar_quality: i ? "provider-observed" : "reference",
    bars: a.bars.map(({d,o,h,l,c,v}) => ({d,o,h,l,c,v})),
  }));
  assert.match(validate(data)[1], /missing trading sessions/);
  const invalid = structuredClone(data);
  invalid.assets[0].currency = "<script>";
  assert.throws(() => validate(invalid), /metadata/);
  invalid.assets[0].currency = "GBP";
  invalid.assets[0].exchange = "NSI";
  assert.throws(() => validate(invalid), /metadata/);
  invalid.assets[0].exchange = "LSE";
  invalid.assets[0].calendar_quality = undefined;
  assert.throws(() => validate(invalid), /metadata/);
  const d = data.assets[0].bars[100].d;
  const s = session(data.assets, d, 10000, data.version);
  s.localCurrency = "P";
  assert.deepEqual(s.costs["X-LSE"], [10,0,0,0]);
  assert.deepEqual(s.benchmarkCosts.costs["X-NSI"], [10,0,0,0]);
  const changed = structuredClone(s.costs);
  changed["X-LSE"][0] = 25;
  setSessionCosts(s, changed, true);
  assert.equal(s.benchmarkCosts.costs["X-LSE"][0],25);
  delete changed["X-LSE"];
  assert.throws(() => setSessionCosts(s, changed, true),/fees/);
  const bad = structuredClone(s.costs); bad["X-NSI"][0] = NaN;
  assert.throws(() => setSessionCosts(s,bad,true),/fees/);
  console.log("Global adjusted-price exchanges, quote currencies, calendar warnings and dynamic fees passed");
}
