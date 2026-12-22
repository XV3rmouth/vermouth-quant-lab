"use strict";
const initialCosts = {
  KR: [1.5, 20, 0, 0],
  US: [10, 0, 0, 10],
  JP: [10, 0, 0, 10],
};
function session(assets, day, cash, version) {
  if (!(cash > 0 && Number.isFinite(cash))) throw Error("Check capital");
  let ids = assets.map((a) => a.id);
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
    costs: structuredClone(initialCosts),
    seq: 0,
    lines: {},
    orderCap: 1000000,
    positionCap: 3000000,
  };
}
const held = (s, id) => sum(s.positions[id].map((l) => l.qty));
const lastBar = (a, d) => a.bars.findLast((b) => b.d <= d);
const freeCash = (s) => s.cash - sum(s.orders.map((o) => o.reserve));
const available = (s, id) =>
  held(s, id) -
  sum(s.orders.filter((o) => o.id == id && o.side == "Sell").map((o) => o.qty));
function unitPrice(s, b, price) {
  return s.localCurrency ? price : price * b.fx;
}
function value(s, a, b, side, price, qty) {
  let [commission, tax, other, fx] = s.costs[a.market],
    buy = side == "Buy",
    gross = unitPrice(s, b, price) * qty;
  if (s.localCurrency) fx = 0;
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
  } else if (!buy && method == "Sell All") qty = available(draft, id);
  else if (method != "Quantity") throw Error("Invalid method");
  if (!Number.isSafeInteger(qty) || qty < 1)
    throw Error("Check whole shares or budget");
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
    used + o.qty > b.v ||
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
  s.day = day;
  let spare = freeCash(s),
    filled = false;
  for (let a of assets) {
    let b = bars[a.id];
    if (s.localCurrency || b?.d !== day) continue;
    let dividend = held(s, a.id) * b.dividend * b.fx;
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
      if (o.tif === "GTC" && used + o.qty > b.v)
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
    "Win rate": w.length / r.length,
    "Total trades": r.length,
    "Holding days": mean(trades.map((x) => x.days)),
  };
}
