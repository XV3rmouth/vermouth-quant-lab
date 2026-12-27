"use strict";
const initialCosts = {
  KR: [1.5, 20, 0, 0],
  US: [10, 0, 0, 10],
  JP: [10, 0, 0, 10],
};
function session(assets, day, cash, version) {
  if (!(cash > 0 && Number.isFinite(cash))) throw Error("Check capital");
  let ids = assets.map((a) => a.id);
  const costs = structuredClone(initialCosts);
  for (const a of assets) {
    if (/^X-[A-Z0-9]{1,12}$/.test(a.market) && !Object.hasOwn(costs, a.market))
      costs[a.market] = [10, 0, 0, 0]; // illustrative, not a historical fee schedule
  }
  return {
    id: crypto.randomUUID(),
    version,
    ids,
    start: day,
    day,
    cash,
    initial: cash,
    positions: Object.fromEntries(ids.map((id) => [id, []])),
    orders: [],
    log: [],
    curve: [[day, cash]],
    costs,
    benchmarkCosts: { costs: structuredClone(costs), legacy: false },
    seq: 0,
    lines: {},
    orderCap: 1000000,
    positionCap: 3000000,
  };
}
function parseOrderQuantity(text) {
  const raw = String(text).trim();
  if (!/^(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)$/.test(raw))
    throw Error("Enter a positive whole number of shares");
  const qty = Number(raw.replaceAll(",", ""));
  if (!Number.isSafeInteger(qty) || qty < 1)
    throw Error("Enter a positive whole number of shares");
  return qty;
}
function snapshotBenchmark(s, legacy = false) {
  s.benchmarkCosts = { costs: structuredClone(s.costs), legacy };
}
function ensureBenchmark(s) {
  if (!s.benchmarkCosts)
    snapshotBenchmark(s, s.day !== s.start || s.ended || s.log.some((x) => x.status === "Filled"));
}
function setSessionCosts(s, costs, useTax) {
  if (s.ended || s.review) throw Error("Read-only session");
  if (Object.keys(costs).length !== Object.keys(s.costs).length ||
      Object.keys(s.costs).some((m) => !Object.hasOwn(costs, m) || !Array.isArray(costs[m]) ||
      costs[m].length !== 4 || costs[m].some((x) => !Number.isFinite(x) || x < 0 || x > 1000)))
    throw Error("Check fees");
  const next = structuredClone(costs);
  if (s.virtual || s.localCurrency)
    for (const m in next) next[m][3] = 0;
  const current = structuredClone(s.costs);
  if (s.virtual || s.localCurrency)
    for (const m in current) current[m][3] = 0;
  if (s.orders.length && (JSON.stringify(next) !== JSON.stringify(current) ||
      (s.useTax !== false) !== useTax)) throw Error("Cancel orders first");
  ensureBenchmark(s);
  s.costs = next;
  s.useTax = useTax;
  if (s.day === s.start && !s.log.some((x) => x.status === "Filled"))
    snapshotBenchmark(s);
}
const held = (s, id) => sum(s.positions[id].map((l) => l.qty));
const lastBar = (a, d) => a.bars.findLast((b) => b.d <= d);
const freeCash = (s) => s.cash - sum(s.orders.map((o) => o.reserve));
const available = (s, id) =>
  held(s, id) -
  sum(s.orders.filter((o) => o.id == id && o.side == "Sell").map((o) => o.qty));
function unitPrice(s, b, price) {
  return s.localCurrency || s.virtual ? price : price * b.fx;
}
function value(s, a, b, side, price, qty) {
  let [commission, tax, other, fx] = s.costs[a.market],
    buy = side == "Buy",
    gross = unitPrice(s, b, price) * qty;
  if (s.localCurrency || s.virtual) fx = 0;
  if (s.useTax !== false && b.tax != null) tax = b.tax;
  let fee = (gross * (commission + other + fx + (buy ? 0 : tax))) / 10000;
  return { fee, gross, total: gross + (buy ? fee : -fee) };
}
function mark(s, assets) {
  let equity =
    s.cash +
    sum(
      assets.map((a) => {
        let b = lastBar(a, s.day);
        return held(s, a.id) * (b ? unitPrice(s, b, b.c) : 0);
      }),
    );
  if (s.curve.at(-1)[0] == s.day) s.curve.pop();
  s.curve.push([s.day, equity]);
}
function cancel(s, num, status = "Cancelled") {
  let i = s.orders.findIndex((o) => o.num === num);
  if (i < 0) throw Error("Unknown order");
  s.log.push({ ...s.orders.splice(i, 1)[0], date: s.day, status });
}
function place(s, assets, input, replace) {
  if (s.ended || s.review) throw Error("Read-only session");
  let draft = structuredClone(s);
  if (replace) cancel(draft, replace, "Replaced");
  let { id, side, kind, method, amount, limit, tif } = input;
  let a = assets.find((x) => x.id == id),
    b = lastBar(a, s.day),
    buy = side == "Buy";
  if (
    !b ||
    !["Buy", "Sell"].includes(side) ||
    !["Current Close", "Next Open", "Limit"].includes(kind) ||
    !["DAY", "GTC"].includes(tif)
  )
    throw Error("Invalid ticket");
  if (kind == "Current Close" && b.d !== s.day) throw Error("Market closed");
  let price = kind == "Limit" ? limit : b.c;
  if (!Number.isFinite(price) || price <= 0) throw Error("Invalid price");
  let unit = value(draft, a, b, side, price, 1).total;
  let qty = amount;
  if (method == "Amount")
    qty = Math.floor(amount / (buy ? unit : unitPrice(s, b, price)));
  else if (buy && method == "Max")
    qty = Math.floor(freeCash(draft) / unit);
  else if (buy && method == "Max Order")
    qty = Math.floor(Math.min(freeCash(draft), s.orderCap) / unit);
  else if (buy && method == "Max Position") {
    let pending = sum(
      draft.orders.filter((o) => o.id == id).map((o) => o.reserve),
    );
    qty = Math.floor(
      Math.min(
        freeCash(draft),
        s.positionCap - held(s, id) * unitPrice(s, b, b.c) - pending,
      ) / unit,
    );
  } else if (!buy && (method == "Sell All" || method == "Max"))
    qty = available(draft, id);
  else if (method != "Quantity") throw Error("Invalid method");
  if (!buy && qty > available(draft, id))
    throw Error("No short selling: only shares you hold can be sold");
  if (!Number.isSafeInteger(qty) || qty < 1)
    throw Error("Quantity must be a positive whole number you can afford or hold");
  let reserve = buy ? value(draft, a, b, side, price, qty).total : 0;
  if (
    !Number.isFinite(reserve) ||
    reserve > freeCash(draft) ||
    (!buy && qty > available(draft, id))
  )
    throw Error("Insufficient free cash or shares");
  let o = {
    num: ++draft.seq,
    id,
    side,
    qty,
    kind,
    price,
    tif: kind == "Limit" ? tif : "DAY",
    reserve,
    budget:
      buy && method == "Amount"
        ? amount
        : buy && method == "Max Order"
          ? s.orderCap
          : null,
    date: s.day,
    method,
  };
  ensureBenchmark(draft);
  draft.orders.push(o);
  draft.log.push({ ...o, status: "Placed" });
  if (kind == "Current Close") {
    if (!fill(draft, a, b, o, price, freeCash(draft)))
      throw Error("Close unavailable or insufficient volume");
    mark(draft, assets);
  }
  Object.assign(s, draft);
}
function fill(s, a, b, o, price, spare, timing = "Practice close") {
  let buy = o.side == "Buy",
    lots = s.positions[a.id],
    v = value(s, a, b, o.side, price, o.qty);
  let used = sum(
    s.log
      .filter((x) => x.date == b.d && x.id == a.id && x.status == "Filled")
      .map((x) => x.qty),
  );
  if (
    b.blocked ||
    used + o.qty > (b.cap ?? b.v) ||
    !Number.isFinite(v.total) ||
    (buy && (v.total > spare + o.reserve || v.total > s.cash)) ||
    (!buy && held(s, a.id) < o.qty)
  )
    return false;
  let record = {
    ...o,
    ...v,
    status: "Filled",
    timing,
    taxSource: buy
      ? "N/A"
      : s.useTax !== false && b.tax != null
        ? "Dataset"
        : "Assumed",

    date: b.d,
    price,
    fx: b.fx,
    lines: structuredClone(s.lines),
    views: structuredClone(s.views),
    settings: structuredClone(s.settings),
  };
  if (buy) {
    s.cash -= v.total;
    lots.push({ qty: o.qty, cost: v.total, local: o.qty * price, date: b.d });
  } else {
    let left = o.qty,
      cost = 0,
      days = 0;
    while (left) {
      let lot = lots[0],
        take = Math.min(lot.qty, left),
        ratio = take / lot.qty;
      cost += lot.cost * ratio;
      days += (take * (Date.parse(b.d) - Date.parse(lot.date))) / 86400000;
      lot.cost *= 1 - ratio;
      lot.local *= 1 - ratio;
      lot.qty -= take;
      left -= take;
      if (!lot.qty) lots.shift();
    }
    s.cash += v.total;
    Object.assign(record, {
      profit: v.total - cost,
      ret: v.total / cost - 1,
      days: days / o.qty,
    });
  }
  s.orders.splice(s.orders.indexOf(o), 1);
  s.log.push(record);
  return true;
}
function advance(s, assets, day) {
  if (day <= s.day || s.ended || s.review) throw Error("Forward only");
  if (s.end && day > s.end) throw Error("Investment period is over");
  // Never skip a local session (including a split, payout or expiry).
  if (
    !assets.some((a) => lastBar(a, day)?.d === day) ||
    assets.some((a) => a.bars.some((b) => b.d > s.day && b.d < day))
  )
    throw Error("Expected the next market date");
  let bars = Object.fromEntries(assets.map((a) => [a.id, lastBar(a, day)]));
  for (let a of assets) {
    let b = bars[a.id];
    if (
      !s.localCurrency &&
      b?.d === day &&
      s.positions[a.id].some((l) => !Number.isSafeInteger(l.qty * b.split))
    )
      throw Error("Fractional split needs cash-in-lieu data");
  }
  ensureBenchmark(s);
  s.day = day;
  let spare = freeCash(s),
    filled = false;
  for (let a of assets) {
    let b = bars[a.id];
    if (s.localCurrency || b?.d !== day) continue;
    let dividend = held(s, a.id) * unitPrice(s, b, b.dividend);
    if (dividend) {
      s.cash += dividend;
      s.log.push({ status: "Dividend", id: a.id, date: day, total: dividend });
    }
    if (b.split != 1) {
      for (let o of [...s.orders])
        if (o.id == a.id) cancel(s, o.num, "Split cancelled");
      for (let l of s.positions[a.id]) l.qty *= b.split;
      s.log.push({ status: "Split", id: a.id, date: day, ratio: b.split });
    }
  }
  // Opening prints precede intraday touches on the same exchange.
  // Remaining ties use an allocation policy, never an inferred high/low path.
  const candidates = [];
  for (const o of [...s.orders]) {
    const b = bars[o.id];
    if (b?.d !== day) continue;
    const buy = o.side === "Buy",
      limit = o.kind === "Limit";
    const hit = !limit || (buy ? b.l <= o.price : b.h >= o.price);
    if (!hit || b.blocked || !b.v) {
      if (o.tif === "DAY") cancel(s, o.num, "Expired");
      continue;
    }
    const touch = limit && (buy ? b.o > o.price : b.o < o.price);
    candidates.push({ o, b, touch, price: touch ? o.price : b.o });
  }
  candidates.sort(
    (x, y) =>
      Number(x.touch) - Number(y.touch) ||
      (!s.localCurrency && !x.touch && x.b.open.localeCompare(y.b.open)) ||
      x.o.num - y.o.num,
  );
  for (const { o, b, price, touch } of candidates) {
    const a = assets.find((a) => a.id === o.id);
    const timing = touch ? "Daily touch · sequence unknown" : "Open";
    if (o.side === "Buy" && o.method === "Max") {
      const unit = value(s, a, b, o.side, price, 1).total;
      const qty = Math.floor((spare + o.reserve) / unit);
      if (!Number.isSafeInteger(qty) || qty < 1) {
        cancel(s, o.num, "Rejected · cash or volume");
        continue;
      }
      o.qty = qty;
    }
    const v = value(s, a, b, o.side, price, o.qty);
    if (o.budget != null && v.total > o.budget) {
      cancel(s, o.num, "Rejected · budget");
      continue;
    }
    if (fill(s, a, b, o, price, spare, timing)) {
      if (o.side === "Buy") spare -= Math.max(0, v.total - o.reserve);
      filled = true;
    } else {
      const used = sum(
        s.log
          .filter(
            (x) => x.id === o.id && x.status === "Filled" && x.date === day,
          )
          .map((x) => x.qty),
      );
      if (o.tif === "GTC" && used + o.qty > (b.cap ?? b.v))
        s.log.push({ ...o, date: day, status: "Deferred · volume", timing });
      else cancel(s, o.num, "Rejected · cash or volume");
    }
  }
  mark(s, assets);
  return filled;
}
function metrics(s) {
  let trades = s.log.filter((x) => x.ret != null),
    r = trades.map((x) => x.ret),
    w = r.filter((x) => x > 0),
    l = r.filter((x) => x < 0);
  let peak = s.initial,
    dd = 0;
  for (let [, v] of s.curve) {
    peak = Math.max(peak, v);
    dd = Math.min(dd, v / peak - 1);
  }
  return {
    "Total return": s.curve.at(-1)[1] / s.initial - 1,
    "Average trade": mean(r),
    "Average win": mean(w),
    "Average loss": mean(l),
    "Payoff ratio": mean(w) / -mean(l),
    "Max drawdown": dd,
    "Total trades": r.length,
    "Holding days": mean(trades.map((x) => x.days)),
  };
}

// Completed holding cycles per asset: first buy from flat to a full exit.
// Fees mode uses net totals; gross mode uses pre-fee amounts. Zero P/L is
// decided after rounding to the display precision and is excluded from wins/losses.
function cycles(s) {
  let open = {},
    done = [];
  for (let x of s.log) {
    let c = open[x.id];
    if (c && x.status == "Split") c.qty *= x.ratio;
    if (c && x.status == "Dividend") {
      c.proceeds += x.total;
      c.proceedsGross += x.total;
    }
    if (x.status != "Filled") continue;
    if (x.side == "Buy") {
      c ??= open[x.id] = {
        id: x.id,
        qty: 0,
        cost: 0,
        costGross: 0,
        proceeds: 0,
        proceedsGross: 0,
      };
      c.qty += x.qty;
      c.cost += x.total;
      c.costGross += x.gross;
    } else if (c) {
      c.qty -= x.qty;
      c.proceeds += x.total;
      c.proceedsGross += x.gross;
      if (c.qty <= 1e-9) {
        done.push(c);
        delete open[x.id];
      }
    }
  }
  return { done, open: Object.values(open) };
}
function cycleStats(s, decimals = 0) {
  let { done, open } = cycles(s);
  let mode = (pl) => {
    let r = { cycles: done.length, wins: 0, losses: 0, zero: 0, open: open.length };
    for (let c of done) {
      let p = pl(c),
        k = Math.sign(p) * Math.round(Math.abs(p) * 10 ** decimals);
      if (k > 0) r.wins++;
      else if (k < 0) r.losses++;
      else r.zero++;
    }
    r.rate = r.wins + r.losses ? r.wins / (r.wins + r.losses) : NaN;
    return r;
  };
  return {
    fees: mode((c) => c.proceeds - c.cost),
    gross: mode((c) => c.proceedsGross - c.costGross),
  };
}

// Benchmark: equal cash per session asset, bought at the first tradable close on
// or after the start date and held. Starting buy fees; splits and dividends
// match the session. Days follow the session equity curve, so no later price is used.
function buyHold(s, assets) {
  const policy = s.benchmarkCosts || { costs: s.costs, legacy: true };
  const benchmark = { ...s, costs: policy.costs };
  let holdings = assets.map((a) => ({
    a,
    next: 0,
    qty: 0,
    cash: s.initial / assets.length,
    bought: false,
    last: null,
  }));
  let curve = s.curve.map(([day]) => {
    let total = 0;
    for (let h of holdings) {
      for (; h.next < h.a.bars.length && h.a.bars[h.next].d <= day; h.next++) {
        let b = (h.last = h.a.bars[h.next]);
        if (h.bought) {
          if (!s.localCurrency) {
            h.cash += h.qty * unitPrice(s, b, b.dividend);
            h.qty *= b.split;
          }
        } else if (b.d >= s.start && !b.blocked && b.v > 0) {
          let unit = value(benchmark, h.a, b, "Buy", b.c, 1).total;
          h.qty = Math.floor(h.cash / unit);
          h.cash -= value(benchmark, h.a, b, "Buy", b.c, h.qty).total;
          h.bought = true;
        }
      }
      total += h.cash + (h.qty ? h.qty * unitPrice(s, h.last, h.last.c) : 0);
    }
    return [day, total];
  });
  return { curve, held: holdings.filter((h) => h.qty > 0).length, legacy: policy.legacy };
}

function dates(list) {
  let min = list
      .map((a) => a.bars[0].d)
      .concat("2010-01-01")
      .sort()
      .at(-1),
    max = list.map((a) => a.bars.at(-1).d).sort()[0];
  return [...new Set(list.flatMap((a) => a.bars.map((b) => b.d)))]
    .filter((d) => d >= min && d <= max)
    .sort();
}

// Virtual prices: each asset's close on the start date becomes 100 and volume is
// shown relative to the average of the 60 bars up to that date. Order capacity
// keeps the same traded value, and no exchange rate is applied.
function virtualScale(list, start) {
  return Object.fromEntries(
    list.map((a) => {
      let past = a.bars.filter((b) => b.d <= start).slice(-60);
      return [a.id, { k: 100 / past.at(-1).c, v: mean(past.map((b) => b.v)) || 1 }];
    }),
  );
}
function virtualize(list, scale) {
  return list.map((a) => {
    let { k, v } = scale[a.id],
      price = (x) => Math.round(x * k * 10000) / 10000;
    return {
      ...a,
      bars: a.bars.map((b) => ({
        ...b,
        o: price(b.o),
        h: price(b.h),
        l: price(b.l),
        c: price(b.c),
        v: (b.v / v) * 100,
        cap: b.v / k,
        fx: 1,
        dividend: (b.dividend || 0) * k,
      })),
    };
  });
}

// Start dates that leave the whole period after them and enough history before.
function startDates(list, period, warmup = 60) {
  let days = dates(list),
    ready = list
      .map((a) => a.bars[warmup]?.d ?? "9999")
      .sort()
      .at(-1);
  return days.slice(0, Math.max(0, days.length - period)).filter((d) => d >= ready);
}
function pickStart(list, period, past, random = Math.random) {
  let valid = startDates(list, period),
    days = dates(list),
    ids = list.map((a) => a.id);
  let unseen = valid.filter((day) => {
    let end = days[days.indexOf(day) + period];
    return !past.some(
      (p) =>
        p.mode != "Chart Explorer" &&
        p.ids.some((id) => ids.includes(id)) &&
        p.start <= end &&
        p.day >= day,
    );
  });
  let pool = unseen.length ? unseen : valid;
  return pool[Math.floor(random() * pool.length)];
}
// Random distinct assets that share a playable window.
function pickAssets(pool, count, period, random = Math.random) {
  if (count > pool.length) return null;
  for (let attempt = 0; attempt < 400; attempt++) {
    let rest = [...pool],
      chosen = [];
    while (chosen.length < count) {
      let next = rest.splice(Math.floor(random() * rest.length), 1)[0];
      if (!next) break;
      if (startDates([...chosen, next], period).length) chosen.push(next);
    }
    if (chosen.length == count) return chosen;
  }
  return null;
}
