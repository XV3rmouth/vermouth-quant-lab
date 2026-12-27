"use strict";
const parameters = {
  SMA: [5, 10, 20, 60, 120, 200],
  EMA: [12, 26],
  Bollinger: [20, 2],
  RSI: [14],
  MACD: [12, 26, 9],
  Stochastic: [14, 3, 3],
  ATR: [14],
  ADX: [14],
  "Z-Score": [20],
  Volume: [],
  "Volume MA": [5, 20],
  OBV: [],
  MFI: [14],
};
const sum = (a) => a.reduce((x, y) => x + y, 0),
  mean = (a) => sum(a) / a.length;
function rolling(a, n, fn = mean) {
  return a.map((_, i) => {
    if (i < n - 1) return null;
    let part = a.slice(i - n + 1, i + 1);
    return part.every(Number.isFinite) ? fn(part) : null;
  });
}
function smooth(a, n, k = 2 / (n + 1)) {
  let seed = [],
    prev = null;
  return a.map((x) => {
    if (x == null) return null;
    if (prev == null) {
      seed.push(x);
      if (seed.length < n) return null;
      return (prev = mean(seed));
    }
    return (prev += k * (x - prev));
  });
}
function study(b, key, [n, p, q]) {
  const c = b.map((x) => x.c),
    v = b.map((x) => x.v);
  const diff = (a) => a.map((x, i) => (i ? x - a[i - 1] : null));
  const sub = (a, d) =>
    a.map((x, i) => (x == null || d[i] == null ? null : x - d[i]));
  const range = (x, y) => (x + y ? (100 * x) / (x + y) : 50);
  const w = (a) => smooth(a, n, 1 / n);
  const pair = (a, d) =>
    a.map((x, i) => (x == null || d[i] == null ? null : range(x, d[i])));
  switch (key) {
    case "SMA":
      return [rolling(c, n)];
    case "EMA":
      return [smooth(c, n)];
    case "Volume":
      return [v];
    case "Volume MA":
      return [rolling(v, n)];
    case "OBV": {
      let total = 0;
      return [diff(c).map((d, i) => (total += Math.sign(d) * v[i]))];
    }
    case "MACD": {
      let line = sub(smooth(c, n), smooth(c, p)),
        signal = smooth(line, q);
      return [line, signal, sub(line, signal)];
    }
    case "Bollinger":
    case "Z-Score": {
      let mid = rolling(c, n),
        sd = rolling(c, n, (a) => {
          let m = mean(a);
          return Math.sqrt(mean(a.map((x) => (x - m) ** 2)));
        });
      if (key == "Z-Score")
        return [
          c.map((x, i) =>
            sd[i] == null ? null : sd[i] ? (x - mid[i]) / sd[i] : 0,
          ),
        ];
      return [
        mid,
        ...[-p, p].map((k) =>
          mid.map((m, i) => (m == null ? null : m + k * sd[i])),
        ),
      ];
    }
    case "RSI":
    case "MFI": {
      let money = key == "MFI",
        a = money ? b.map((x) => (x.h + x.l + x.c) / 3) : c;
      let d = diff(a),
        flow = (k) =>
          d.map((x, i) =>
            x == null ? null : k * x > 0 ? (money ? a[i] * v[i] : k * x) : 0,
          );
      let avg = (x) => (money ? rolling(x, n, sum) : w(x));
      return [pair(avg(flow(1)), avg(flow(-1)))];
    }
    case "Stochastic": {
      let raw = rolling(
        b.map((_, i) => i),
        n,
        (ids) => {
          let l = Math.min(...ids.map((i) => b[i].l)),
            h = Math.max(...ids.map((i) => b[i].h));
          return range(c[ids.at(-1)] - l, h - c[ids.at(-1)]);
        },
      );
      let k = rolling(raw, p);
      return [k, rolling(k, q)];
    }
    case "ATR":
    case "ADX": {
      let atr = w(
        b.map((x, i) =>
          i ? Math.max(x.h, c[i - 1]) - Math.min(x.l, c[i - 1]) : null,
        ),
      );
      if (key == "ATR") return [atr];
      let up = diff(b.map((x) => x.h)),
        down = diff(b.map((x) => -x.l));
      let dm = (a, d) =>
        w(a.map((x, i) => (!i ? null : x > 0 && x > d[i] ? x : 0)));
      let plus = dm(up, down),
        minus = dm(down, up);
      return [
        w(
          plus.map((x, i) =>
            x == null
              ? null
              : (100 * Math.abs(x - minus[i])) / (x + minus[i] || 1),
          ),
        ),
      ];
    }
    default:
      throw Error(key);
  }
}
function period(d, tf) {
  if (tf == "D") return d;
  if (tf == "M") return d.slice(0, 7);
  let date = new Date(d);
  date.setUTCDate(date.getUTCDate() - ((date.getUTCDay() + 6) % 7));
  return date.toISOString().slice(0, 10);
}
function history(asset, day, tf) {
  let out = [],
    key;
  for (let b of asset.bars) {
    if (b.d > day) break;
    let k = period(b.d, tf);
    if (k !== key) {
      out.push({ ...b });
      key = k;
    } else {
      let x = out.at(-1);
      x.h = Math.max(x.h, b.h);
      x.l = Math.min(x.l, b.l);
      x.c = b.c;
      x.d = b.d;
      x.v += b.v;
    }
  }
  return out;
}
const yahooAdjusted = (assets) => assets.length > 0 &&
  assets.every((a) => a.price_model === "yahoo-total-return-adjusted");
function validate(data) {
  const limited = data.basis === "price-only";

  if (
    data.schema !== 1 ||
    (!limited && data.basis !== "raw") ||
    !Array.isArray(data.assets) ||
    !data.assets.length ||
    !/^[a-f0-9]{64}$/.test(data.version)
  )
    throw Error("Expected a raw Dune v1 snapshot");
  let ids = new Set(),
    markets = {},
    warnings = [];
  for (let a of data.assets) {
    let id = a.market + "-" + a.code;
    const legacyMarket = ["KR", "US", "JP"].includes(a.market);
    const globalMarket = /^X-[A-Z0-9]{1,12}$/.test(a.market);
    const adjusted = a.price_model === "yahoo-total-return-adjusted";
    if (
      (!legacyMarket && !(limited && adjusted && globalMarket)) ||
      !/^[A-Za-z0-9.-]+$/.test(a.code) ||
      ids.has(id) ||
      !Array.isArray(a.bars) ||
      !a.bars.length ||
      typeof a.name != "string"
    )
      throw Error("Invalid or duplicate asset " + id);
    if (adjusted && (
      !limited || typeof a.currency !== "string" || !/^[A-Za-z]{3}$/.test(a.currency) ||
      (legacyMarket && a.currency !== ({ KR: "KRW", US: "USD", JP: "JPY" })[a.market]) ||
      (globalMarket && (a.market !== "X-" + a.exchange ||
        !["reference", "provider-observed"].includes(a.calendar_quality) ||
        typeof a.timezone !== "string" || !/^[A-Za-z0-9_+/-]{1,80}$/.test(a.timezone))) ||
      (a.calendar_quality != null && !["reference", "provider-observed"].includes(a.calendar_quality))
    )) throw Error("Invalid adjusted-price metadata " + id);
    if (adjusted && a.calendar_quality === "provider-observed")
      warnings.push(id + ": provider-observed dates only; missing trading sessions cannot be independently verified.");
    ids.add(id);
    a.id = id;
    let prev = "";
    for (let b of a.bars) {
      if (
        !/^\d{4}-\d\d-\d\d$/.test(b.d) ||
        new Date(b.d).toISOString().slice(0, 10) !== b.d ||
        prev >= b.d ||
        ![b.o, b.h, b.l, b.c].every((x) => Number.isFinite(x) && x > 0) ||
        (!limited &&
          ![b.fx, b.split, b.index].every(
            (x) => Number.isFinite(x) && x > 0,
          )) ||
        b.l > Math.min(b.o, b.c) ||
        b.h < Math.max(b.o, b.c) ||
        !Number.isSafeInteger(b.v) ||
        b.v < 0 ||
        (limited &&
          (b.v === 0 ||
            Object.keys(b).some(
              (k) => !["d", "o", "h", "l", "c", "v"].includes(k),
            ))) ||
        (!limited &&
          ((b.tax != null &&
            (!Number.isFinite(b.tax) || b.tax < 0 || b.tax > 1000)) ||
            ![0, 1].includes(b.blocked) ||
            !Number.isFinite(b.dividend) ||
            b.dividend < 0 ||
            (a.market == "KR" && b.fx !== 1) ||
            ![b.open, b.close].every(
              (x) =>
                typeof x == "string" &&
                x.startsWith(b.d + "T") &&
                /^.{10}T([01]\d|2[0-3]):[0-5]\d:[0-5]\dZ$/.test(x) &&
                Number.isFinite(Date.parse(x)),
            ) ||
            (b.fxKnownAt != null &&
              (typeof b.fxKnownAt !== "string" ||
                !Number.isFinite(Date.parse(b.fxKnownAt)) ||
                new Date(b.fxKnownAt).toISOString().replace(".000Z", "Z") !==
                  b.fxKnownAt ||
                Date.parse(b.fxKnownAt) > Date.parse(b.open))) ||
            Date.parse(b.open) >= Date.parse(b.close)))
      )
        throw Error("Check " + id + " " + b.d);
      prev = b.d;
    }
    if (limited) continue;
    // Use the longest observed calendar per market; allow staggered listings.
    const calendar = (markets[a.market] ??= new Map());
    for (const b of a.bars) {
      const data = JSON.stringify([
        b.open,
        b.close,
        b.index,
        b.fx,
        b.tax,
        b.fxKnownAt,
      ]);
      if (calendar.has(b.d) && calendar.get(b.d) !== data)
        throw Error("Calendar mismatch " + id + " " + b.d);
      calendar.set(b.d, data);
    }
    if (a.market !== "KR" && a.bars.some((b) => !b.fxKnownAt))
      warnings.push(id + " FX timestamp unverified");
    if (a.bars.some((b) => b.tax == null))
      warnings.push(id + " uses assumed sell tax on some dates");
    if (a.bars.filter((b) => b.d < "2010-01-01").length < 200)
      warnings.push(id + " short warm-up");
  }
  if (limited)
    return [
      yahooAdjusted(data.assets)
        ? "Yahoo adjusted OHLC · Virtual-price practice. No separate dividend/split cash flows, FX or verified trading status. Not actual historical execution prices. Check the coverage report."
        : "Price-only · Local currency. No FX, dividends, splits or trading status. Returns may be distorted. Check the coverage report for excluded dates.",
      ...warnings,
    ];
  for (const a of data.assets) {
    const seen = new Set(a.bars.map((b) => b.d));
    for (const day of markets[a.market].keys()) {
      if (day > a.bars[0].d && day < a.bars.at(-1).d && !seen.has(day))
        throw Error("Missing session " + a.id + " " + day);
    }
  }
  return warnings;
}
