"use strict";
const $ = (id) => document.getElementById(id),
  fmt = (x) =>
    Number.isFinite(x)
      ? (Math.abs(x) < 0.005 ? 0 : x).toLocaleString("en-US", { maximumFractionDigits: 2 })
      : "—";
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const colors = [
  "#f1be68",
  "#76b4ff",
  "#bf93ff",
  "#58dec6",
  "#ee909a",
  "#91b6ba",
];
// One-time copy of settings from the former Arrakis key. The old key is kept.
if (!localStorage.getItem("dune1") && localStorage.getItem("arrakis1"))
  localStorage.setItem("dune1", localStorage.getItem("arrakis1"));
let cfg = JSON.parse(localStorage.getItem("dune1")) || {
  tf: "D",
  count: 120,
  panel: 85,
  up: "#42cfac",
  down: "#f47785",
  weight: 2,
  ink: "#f9cd74",
  sync: true,
  visible: true,
  markers: true,
  pnl: true,
  columns: 0,
  presets: {},
  indicators: Object.entries(parameters).flatMap(([key, args]) =>
    (["SMA", "EMA", "Volume MA"].includes(key)
      ? args.map((n) => [n])
      : [args]
    ).map((args, i) => ({
      key,
      args,
      color: key == "Volume" ? "#47738a" : colors[i],
      width: 1.5,
      on: key == "Volume" || (key == "SMA" && [20, 60].includes(args[0])),
    })),
  ),
};
let db,
  data,
  s,
  assets = [],
  active,
  views = {},
  replayOrigin = null,
  timeline = [],
  expanded = false,
  timer,
  timeout,
  days = [],
  folded = false,
  latest;
const modal = $("modal");
function notice(msg) {
  $("toast").textContent = msg;
  $("toast").hidden = false;
  clearTimeout(timeout);
  timeout = setTimeout(() => ($("toast").hidden = true), 4500);
}
function error(e) {
  if (modal.open && $("error")) $("error").textContent = e.message;
  else notice(e.message);
}
document.addEventListener("click", (e) => {
  if (e.detail && e.target.matches("button") && !modal.open) e.target.blur();
});
window.onunhandledrejection = (e) => error(e.reason);
window.onerror = (msg) => notice(msg);
function stop() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "▶";
}
function dialog(title, html) {
  stop();
  modal.innerHTML =
    '<div class="row"><h2 class="grow">' +
    title +
    '</h2><button id="close">Close</button></div>' +
    html +
    '<div id="error"></div>';
  $("close").onclick = () => modal.close();
  if (!modal.open) modal.showModal();
}
function io(store, op, key, value) {
  return new Promise((resolve, reject) => {
    let t = db.transaction(store, op == "put" ? "readwrite" : "readonly"),
      table = t.objectStore(store);
    let r =
      op == "put"
        ? table.put(value, key)
        : op == "get"
          ? table.get(key)
          : table.getAll();
    t.oncomplete = () => resolve(r.result);
    t.onabort = () => reject(t.error || Error("Storage failed"));
  });
}
function save() {
  if (s?.review) return;
  localStorage.setItem("dune1", JSON.stringify(cfg));
  if (s && !s.review) {
    s.settings = structuredClone(cfg);
    io("sessions", "put", s.id, s);
  }
}
// One-time copy of saved datasets and sessions from the former Arrakis database.
// The old database is never modified or deleted. Runs once per browser profile.
async function migrateLegacy(target) {
  if (localStorage.getItem("dune-migrated")) return;
  const known = indexedDB.databases ? await indexedDB.databases() : null;
  if (known && !known.some((d) => d.name === "arrakis-v1")) {
    localStorage.setItem("dune-migrated", "none");
    return;
  }
  const old = await new Promise((resolve) => {
    const r = indexedDB.open("arrakis-v1", 1);
    r.onupgradeneeded = () => r.transaction.abort();
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => resolve(null);
  });
  if (!old) {
    localStorage.setItem("dune-migrated", "none");
    return;
  }
  const tx = old.transaction(["data", "sessions"], "readonly");
  const read = (store, op) =>
    new Promise((resolve, reject) => {
      const r = tx.objectStore(store)[op]();
      r.onsuccess = () => resolve(r.result);
      r.onerror = () => reject(r.error);
    });
  const [dk, dv, sk, sv] = await Promise.all([
    read("data", "getAllKeys"),
    read("data", "getAll"),
    read("sessions", "getAllKeys"),
    read("sessions", "getAll"),
  ]);
  const wtx = target.transaction(["data", "sessions"], "readwrite");
  dk.forEach((k, i) => wtx.objectStore("data").put(dv[i], k));
  sk.forEach((k, i) => wtx.objectStore("sessions").put(sv[i], k));
  await new Promise((resolve, reject) => {
    wtx.oncomplete = resolve;
    wtx.onerror = () => reject(wtx.error);
    wtx.onabort = () => reject(wtx.error);
  });
  old.close();
  localStorage.setItem("dune-migrated", "done");
  notice("Imported " + sv.length + " sessions from the previous Arrakis storage");
}

let req = indexedDB.open("dune-v1", 1);
req.onupgradeneeded = () =>
  ["data", "sessions"].forEach((k) => req.result.createObjectStore(k));
req.onerror = () => notice("Enable browser storage to use Dune");
req.onsuccess = async () => {
  db = req.result;
  await migrateLegacy(db).catch((e) => notice("Migration failed: " + e.message));
  latest = localStorage.getItem("latest");
  if (latest) {
    data = await io("data", "get", latest);
    if (data)
      $("status").textContent =
        data.assets.length +
        " assets ready · New session or Sessions to resume";
  }
};
$("choose").onclick = $("dataset").onclick = () => {
  stop();
  $("file").click();
};
$("file").onchange = async (e) => {
  let f = e.target.files[0];
  if (!f) return;
  e.target.value = "";
  let d = JSON.parse(await f.text()),
    warnings = validate(d);
  let old = await io("data", "get", d.version);
  if (old && JSON.stringify(old.assets) !== JSON.stringify(d.assets))
    throw Error("Version conflict");
  await io("data", "put", d.version, d);
  latest = d.version;
  localStorage.setItem("latest", latest);
  if (!s) data = d;
  $("status").textContent = d.assets.length + " assets ready";
  if (s && trading()) {
    notice("Imported for new sessions");
    return;
  }
  dialog(
    "Dataset imported",
    "<p>Version " +
      d.version.slice(0, 12) +
      " · Existing sessions keep their original data.</p>" +
      d.assets
        .map(
          (a) =>
            esc(a.name) +
            " · " +
            a.bars[0].d +
            " – " +
            a.bars.at(-1).d +
            " · " +
            a.bars.length +
            " bars",
        )
        .join("<br>") +
      "<p>" +
      warnings.join(" · ") +
      '</p><button id="newNow" class="primary">New session</button>',
  );
  $("newNow").onclick = start;
};
window.addEventListener("pagehide", () => {
  if (s) save();
});
const options = (arr) =>
  arr.map((x) => "<option>" + esc(x) + "</option>").join("");
const field = (key, label, value, type = "number") =>
  "<label>" +
  label +
  '<input id="' +
  key +
  '" type="' +
  type +
  '" value="' +
  esc(value) +
  '"></label>';
const check = (id, name, on) =>
  "<label>" +
  name +
  '<input type="checkbox" id="' +
  id +
  '" ' +
  (on ? "checked" : "") +
  "></label>";
const num = (id) => Number($(id).value);
const currency = () => (s.virtual ? "P" : s.localCurrency || "KRW");
const markets = { KR: "KRW", US: "USD", JP: "JPY" };
const assetCurrency = (a) => a.price_model === "yahoo-total-return-adjusted" ? a.currency : markets[a.market];
function buildSession(d, setup) {
  let {
    ids,
    start,
    period,
    capital,
    mode,
    blind = true,
    mask = true,
    virtual = true,
  } = setup;
  let chosen = ids.map((id) => d.assets.find((a) => a.id == id));
  let next = session(chosen, start, capital, d.version);
  if (d.basis === "price-only")
    next.localCurrency = virtual ? "P" : assetCurrency(chosen[0]);
  if (virtual) {
    next.virtual = virtualScale(chosen, start);
    for (let m in next.costs) next.costs[m][3] = 0;
  }
  if (period) {
    let calendar = dates(chosen);
    next.end = calendar[calendar.indexOf(start) + period];
    next.period = period;
  }
  Object.assign(next, { mode, blind, mask });
  snapshotBenchmark(next);
  return next;
}
async function start() {
  stop();
  if (!latest) return $("file").click();
  let d = await io("data", "get", latest),
    past = await io("sessions", "all");
  dialog(
    "New session",
    '<div class="row"><label>Mode<select id="type">' +
      options(["Individual", "Portfolio"]) +
      '</select></label><label>Market<select id="market">' +
      options(["All Markets", ...new Set(d.assets.map((a) => a.market))]) +
      "</select></label>" +
      check("blind", "Hide names", true) +
      '</div><div class="row">' +
      check("random", "Random stocks", true) +
      '<label id="countBox">Number of stocks<input id="count" type="number" min="2" value="3"></label><label id="single">Stock<select id="asset"></select></label><label id="multi">Stocks · Ctrl+click<select id="assets" multiple size="6"></select></label></div><div class="row">' +
      field("period", "Period · trading days", 60) +
      check("mask", "Hide dates", true) +
      field("capital", "Capital · P", 10000) +
      '<label>Candles shown<select id="preset">' +
      options(["20", "40", "60", "120", "Custom"]) +
      "</select></label>" +
      field("candles", "Custom · 8–1500", cfg.count) +
      '</div><p>The start date is random. Each stock starts at 100 (virtual price) and no exchange rate is applied.' +
      (d.basis === "price-only"
        ? (yahooAdjusted(d.assets)
          ? " Yahoo-adjusted prices approximate total-return movements. No separate payouts, splits, FX or verified trading status. Execution prices are simulated."
          : " Corporate actions and trading restrictions are unverified, so splits may distort returns.")
        : "") +
      (d.assets.some(a => a.calendar_quality === "provider-observed") ? " Some instruments lack an independent trading calendar; missing sessions are unverified." : "") +
      ' Check cost assumptions in Settings before trading.</p><button id="go" class="primary">Start</button>',
  );
  let pool = [];
  $("preset").value = [20, 40, 60, 120].includes(cfg.count)
    ? String(cfg.count)
    : "Custom";
  function refresh() {
    let portfolio = $("type").value == "Portfolio";
    $("error").textContent = "";
    if ($("blind").checked) $("random").checked = true;
    $("random").disabled = $("blind").checked;
    let random = $("random").checked;
    $("countBox").hidden = !portfolio || !random;
    $("single").hidden = portfolio || random;
    $("multi").hidden = !portfolio || random;
    let custom = $("preset").value == "Custom";
    $("candles").parentElement.hidden = !custom;
    if (!custom) $("candles").value = $("preset").value;
  }
  function change() {
    pool = d.assets.filter(
      (a) =>
        $("market").value == "All Markets" || $("market").value == a.market,
    );
    let names = options(pool.map((a) => a.code + " · " + a.name));
    $("asset").innerHTML = names;
    $("assets").innerHTML = names;
    $("count").max = pool.length;
    if (num("count") > pool.length) $("count").value = pool.length;
    refresh();
  }
  $("market").onchange = change;
  $("type").onchange = $("blind").onchange = $("random").onchange = $("preset").onchange = refresh;
  change();
  function begin() {
    let portfolio = $("type").value == "Portfolio",
      period = num("period"),
      candles = num("candles"),
      chosen;
    if (!Number.isInteger(period) || period < 1)
      throw Error("Enter the period as a whole number of trading days");
    if (!Number.isInteger(candles) || candles < 8 || candles > 1500)
      throw Error("Candles shown: 8–1500");
    if ($("random").checked) {
      let count = portfolio ? num("count") : 1;
      if (!Number.isInteger(count) || (portfolio && count < 2))
        throw Error("Portfolio needs at least 2 stocks");
      chosen = pickAssets(pool, count, period);
    } else {
      chosen = portfolio
        ? [...$("assets").selectedOptions].map((o) => pool[o.index])
        : [pool[$("asset").selectedIndex]];
      if (portfolio && chosen.length < 2)
        throw Error("Select at least 2 stocks");
    }
    let day = chosen && pickStart(chosen, period, past);
    if (!day)
      throw Error(
        "No common window for these stocks. Try a shorter period, fewer stocks or another market.",
      );
    cfg.count = candles;
    loadSession(
      buildSession(d, {
        ids: chosen.map((a) => a.id),
        start: day,
        period,
        capital: num("capital"),
        mode: $("type").value,
        blind: $("blind").checked,
        mask: $("mask").checked,
      }),
      d,
    );
  }
  $("go").onclick = () => {
    try {
      begin();
    } catch (e) {
      error(e);
    }
  };
}
async function explore() {
  stop();
  if (!latest) return $("file").click();
  let d = await io("data", "get", latest),
    past = await io("sessions", "all");
  if (
    past.some((p) => p.mode != "Chart Explorer" && !p.ended && (p.blind || p.mask)) &&
    !confirm(
      "A hidden session is still running. Chart Explorer shows real names, prices and full history. Continue?",
    )
  )
    return;
  dialog(
    "Chart Explorer",
    '<div class="row"><label>Market<select id="market">' +
      options(["All Markets", ...new Set(d.assets.map((a) => a.market))]) +
      '</select></label></div><p>Free chart viewing with instrument names and dataset prices. No trading.</p><button id="go" class="primary">Open</button>',
  );
  $("go").onclick = async () => {
    let market = $("market").value,
      chosen = d.assets.filter(
        (a) => market == "All Markets" || market == a.market,
      ),
      id = "explorer-" + d.version + "-" + market,
      next = await io("sessions", "get", id);
    if (!next) {
      let last = chosen.map((a) => a.bars.at(-1).d).sort().at(-1);
      next = session(chosen, last, 1, d.version);
      if (d.basis === "price-only")
        next.localCurrency = assetCurrency(chosen[0]);
      Object.assign(next, { id, mode: "Chart Explorer" });
    }
    loadSession(next, d);
  };
}
function loadSession(next, d) {
  stop();
  modal.close();
  data = d;
  s = next;
  if (!s.review && s.mode !== "Chart Explorer") ensureBenchmark(s);
  assets = s.ids.map((id) => d.assets.find((a) => a.id == id));
  if (s.virtual) assets = virtualize(assets, s.virtual);
  timeline = [...new Set(assets.flatMap((a) => a.bars.map((b) => b.d)))].sort();
  days = explorer() ? timeline.filter((x) => x >= "2010-01-01") : dates(assets);
  if (!next.replay) replayOrigin = null;
  active = assets[0];
  views = next.views || {};
  expanded = false;
  undoStack = [];
  redoStack = [];
  selected = null;
  pointer = null;
  if (s.settings) {
    let presets = cfg.presets;
    cfg = structuredClone(s.settings);
    cfg.presets = presets;
  }
  draw();
  save();
}
const explorer = () => s.mode == "Chart Explorer",
  trading = () => !explorer() && !s.ended && !s.review;
const namesHidden = () => s.blind && !s.ended,
  datesHidden = () => s.mask && !s.ended;
const nameOf = (a) =>
  namesHidden()
    ? "Asset " + (assets.indexOf(a) + 1)
    : esc(a.code + " · " + a.name);
function dateLabel(d) {
  if (!datesHidden()) return d;
  let n = timeline.indexOf(d) - timeline.indexOf(s.start);
  return "D" + (n < 0 ? "" : "+") + n;
}
const progress = () => days.indexOf(s.day) - days.indexOf(s.start);
function summary() {
  if (!s) return;
  if (s.review) {
    $("summary").textContent = "Historical chart · Sessions to resume";
    return;
  }
  let b = lastBar(active, s.day),
    id = active.id,
    lots = s.positions[id],
    qty = held(s, id);
  $("summary").textContent = folded
    ? ""
    : explorer()
      ? "Chart Explorer · " + dateLabel(s.day)
      : "Equity " +
        currency() +
        " " +
        fmt(s.curve.at(-1)[1]) +
        "   ·   Free " +
        currency() +
        " " +
        fmt(freeCash(s)) +
        "   ·   " +
        qty +
        " held   ·   Avg " +
        fmt(sum(lots.map((x) => x.local)) / qty) +
        (cfg.pnl
          ? "   ·   P/L " +
            currency() +
            " " +
            fmt(qty * unitPrice(s, b, b.c) - sum(lots.map((x) => x.cost)))
          : "");
  $("orders").textContent = "Orders (" + s.orders.length + ")";
}
function draw() {
  if (!s.review) s.views = views;
  if (s) s.settings = structuredClone(cfg);
  $("welcome").hidden = true;
  for (let id of ["bar", "tools", "grid", "bottom"]) $(id).hidden = false;
  for (let id of ["buy", "sell", "orders", "end"]) $(id).hidden = !trading();
  $("playback").hidden = !trading();
  $("jump").hidden = !explorer();
  $("jump").value = s.day;
  $("today").textContent =
    dateLabel(s.day) + (s.period ? " · " + progress() + "/" + s.period : "");
  $("mode").textContent = s.review
    ? "Review"
    : s.mode +
      (s.localCurrency ? (yahooAdjusted(assets) ? " · Adjusted practice" : " · Price only") : "") +
      (s.ended ? " · Ended" : "");
  $("tf").value = cfg.tf;
  showCandles();
  $("replay").hidden = !s.replay;
  $("ink").value = cfg.ink;
  $("weight").value = cfg.weight;
  $("sync").classList.toggle("active", cfg.sync);
  $("show").classList.toggle("active", cfg.visible);
  $("focus").textContent = expanded ? "Restore" : "Expand";
  let visible = assets.filter((a) => lastBar(a, s.day));
  if (!visible.includes(active)) active = visible[0];
  let list = expanded ? [active] : visible,
    n = list.length,
    cols = Math.min(n, cfg.columns || (n > 4 ? 4 : 2));
  let grid = $("grid");
  grid.style.gridTemplateColumns =
    "repeat(" + cols + ",minmax(" + (n == 1 ? 250 : 220) + "px,1fr))";
  grid.style.gridTemplateRows =
    "repeat(" +
    Math.ceil(n / cols) +
    ", minmax(" +
    (175 +
      Math.max(
        0,
        new Set(
          cfg.indicators
            .filter((i) => i.on && !["SMA", "EMA", "Bollinger"].includes(i.key))
            .map((i) => i.key),
        ).size - 1,
      ) *
        80) +
    "px,1fr))";
  grid.replaceChildren();
  charts = list.map((a) => {
    let el = document.createElement("article"),
      b = lastBar(a, s.day),
      q = held(s, a.id),
      pending = s.orders.filter((o) => o.id == a.id);
    let delta = sum(pending.map((o) => o.qty * (o.side == "Buy" ? 1 : -1)));
    el.innerHTML =
      '<div><b class="grow">' +
      nameOf(a) +
      "</b>" +
      fmt(b.c) +
      " " +
      (s.virtual ? "P" : assetCurrency(a)) +
      ' <button title="Expand or restore">⛶</button></div><canvas></canvas>' +
      (trading()
        ? '<div><span class="grow">' +
          q +
          " → " +
          (q + delta) +
          " · " +
          sum(pending.map((o) => o.qty)) +
          " open</span><button>Buy</button><button>Sell</button></div>"
        : "");
    grid.append(el);
    el.onpointerdown = () => selectChart(a);
    let [zoom, buy, sell] = el.querySelectorAll("button");
    zoom.onclick = () => {
      selectChart(a);
      focusChart();
    };
    if (buy) {
      buy.onclick = () => ticket("Buy", a);
      sell.onclick = () => ticket("Sell", a);
    }
    return makeChart(a, el);
  });
  selectChart(active);
  repaint();
}
window.onresize = repaint;
new ResizeObserver(repaint).observe($("grid"));
function focusChart() {
  expanded = !expanded;
  draw();
}
$("focus").onclick = focusChart;
$("fold").onclick = () => {
  folded = !folded;
  summary();
  requestAnimationFrame(repaint);
};
$("start").onclick = start;
$("jump").onchange = () => {
  if (explorer() && days.includes($("jump").value)) {
    s.day = $("jump").value;
    views = {};
    draw();
    save();
  } else notice("Choose a trading date");
};
$("tf").onchange = () => {
  cfg.tf = $("tf").value;
  views = {};
  draw();
  save();
};
$("bars").onchange = () => {
  let n = Number($("bars").value);
  if (!Number.isInteger(n) || n < 8 || n > 1500) {
    notice("Candles shown: 8–1500");
    showCandles();
    return;
  }
  cfg.count = n;
  for (let v of Object.values(views)) v.count = n;
  save();
  draw();
};
$("reset").onclick = () => {
  views = {};
  draw();
};
for (let [id, k] of [
  ["sync", "sync"],
  ["show", "visible"],
])
  $(id).onclick = () => {
    cfg[k] = !cfg[k];
    save();
    draw();
  };
document
  .querySelectorAll("[data-tool]")
  .forEach((b) => (b.onclick = () => drawingTool(b.dataset.tool)));
$("undo").onclick = () => restore(undoStack, redoStack);
$("redo").onclick = () => restore(redoStack, undoStack);
$("remove").onclick = () => {
  if (selected)
    mutate(() => {
      for (let id in s.lines)
        s.lines[id] = s.lines[id].filter((l) => l !== selected);
      selected = null;
    });
};
$("clear").onclick = () => mutate(() => (s.lines[active.id] = []));
$("ink").onchange = $("weight").onchange = () => {
  cfg.ink = $("ink").value;
  cfg.weight = Math.min(8, Math.max(1, num("weight")));
  mutate(() => {
    if (selected)
      Object.assign(selected, { color: cfg.ink, width: cfg.weight });
  });
};
function ticket(side, a = active, order) {
  if (!trading()) return;
  let buy = side == "Buy",
    max = order?.method == "Max",
    price = lastBar(a, s.day).c;
  dialog(
    side + " · " + nameOf(a),
    '<div class="row">' +
      field("amount", "Shares", order?.qty || 1, "text") +
      check("max", buy ? "Max buy" : "Max sell", max) +
      '<label>Execution<select id="kind">' +
      options(["Next Open", "Current Close", "Limit"]) +
      "</select></label>" +
      field("limit", "Limit price", order?.price || price) +
      '<label>Validity<select id="tif">' +
      options(["DAY", "GTC"]) +
      "</select></label></div><p>Free " +
      currency() +
      " " +
      fmt(freeCash(s)) +
      " · Available " +
      available(s, a.id) +
      " shares. Current Close uses a known price for practice and may be unrealistic. Next Open reserves cash at an estimated price, and a gap may cause rejection" +
      (buy ? ". Max buy recalculates the quantity at the fill price." : ".") +
      '</p><button class="primary" id="submit">' +
      (order ? "Replace" : "Place") +
      " " +
      side.toLowerCase() +
      " order</button>",
  );
  if (order) {
    $("kind").value = order.kind;
    $("tif").value = order.tif;
  }
  $("amount").inputMode = "numeric";
  $("amount").oninput = () => { $("error").textContent = ""; };
  let typed = $("amount").value;
  function estimate() {
    if (!buy)
      return available(s, a.id) + (order?.side == "Sell" ? order.qty : 0);
    let at = $("kind").value == "Limit" ? num("limit") : price,
      cash = freeCash(s) + (order?.reserve || 0),
      unit = value(s, a, lastBar(a, s.day), side, at, 1).total;
    return at > 0 && Number.isFinite(unit) && unit > 0 ? Math.max(0, Math.floor(cash / unit)) : 0;
  }
  function toggle() {
    $("limit").disabled = $("tif").disabled = $("kind").value != "Limit";
    if ($("max").checked) {
      if (!$("amount").disabled) typed = $("amount").value;
      $("amount").disabled = true;
      $("amount").value = estimate();
    } else if ($("amount").disabled) {
      $("amount").disabled = false;
      $("amount").value = typed;
    }
  }
  $("kind").onchange = $("max").onchange = $("limit").oninput = toggle;
  toggle();
  $("submit").onclick = () => {
    let kind = $("kind").value;
    try {
      place(
        s,
        assets,
        {
          id: a.id,
          side,
          kind,
          method: $("max").checked ? "Max" : "Quantity",
          amount: $("max").checked ? 0 : parseOrderQuantity($("amount").value),
          limit: num("limit"),
          tif: $("tif").value,
        },
        order?.num,
      );
    } catch (e) {
      error(e);
      return;
    }
    modal.close();
    save();
    draw();
    if (kind == "Current Close") afterFill();
  };
}
$("buy").onclick = () => ticket("Buy");
$("sell").onclick = () => ticket("Sell");
$("orders").onclick = () => {
  dialog(
    "Pending orders",
    s.orders
      .map(
        (o) =>
          '<div class="row"><span class="grow">#' +
          o.num +
          " " +
          nameOf(assets.find((a) => a.id == o.id)) +
          " · " +
          o.side +
          " " +
          (o.method == "Max" ? "max ≈" : "") +
          o.qty +
          " · " +
          o.kind +
          " " +
          fmt(o.price) +
          " " +
          o.tif +
          " · " +
          currency() +
          " " +
          fmt(o.reserve) +
          '</span><button id="edit' +
          o.num +
          '">Edit</button><button id="cancel' +
          o.num +
          '">Cancel</button></div>',
      )
      .join("") + '<button id="all">Cancel all</button>',
  );
  function remove(list) {
    for (let o of list) cancel(s, o.num);
    save();
    draw();
    $("orders").click();
  }
  for (let o of s.orders) {
    $("edit" + o.num).onclick = () =>
      ticket(
        o.side,
        assets.find((a) => a.id == o.id),
        o,
      );
    $("cancel" + o.num).onclick = () => remove([o]);
  }
  $("all").onclick = () => remove([...s.orders]);
};
function afterFill() {
  stop();
  notice("Order filled");
  if (cfg.auto) requestAnimationFrame(() => screenshot(false, false));
}
function step(n) {
  if (!trading() || modal.open) return;
  let filled = false;
  for (let i = 0; i < n; i++) {
    let day = days[days.indexOf(s.day) + 1];
    if (!day) {
      stop();
      notice("End of dataset");
      break;
    }
    if (s.end && day > s.end) break;
    try {
      filled = advance(s, assets, day);
    } catch (e) {
      stop();
      error(e);
      break;
    }
    if (filled) break;
  }
  save();
  draw();
  if (filled) afterFill();
  if (s.end && s.day >= s.end) finish();
}
function finish() {
  stop();
  for (let o of [...s.orders]) cancel(s, o.num, "Ended");
  s.ended = true;
  save();
  draw();
  review();
}
$("next").onclick = () => step(1);
$("five").onclick = () => step(5);
$("twenty").onclick = () => step(20);
$("play").onclick = () => {
  if (timer) stop();
  else if (trading()) {
    timer = setInterval(() => step(1), 1000 / parseInt($("speed").value));
    $("play").textContent = "Ⅱ";
  }
};
$("speed").onchange = () => {
  if (timer) {
    stop();
    $("play").click();
  }
};
$("end").onclick = () => {
  stop();
  if (confirm("End this session and cancel pending orders?")) finish();
};
$("explore").onclick = explore;
$("options").onclick = () => {
  let edit = s && trading();
  dialog(
    "Settings",
    '<h3>Charts</h3><div class="row">' +
      field("panel", "Panel px", cfg.panel) +
      field("cols", "Columns · 0 auto", cfg.columns) +
      field("up", "Up", cfg.up, "color") +
      field("down", "Down", cfg.down, "color") +
      check("marks", "Trade markers", cfg.markers) +
      check("pnl", "Open P/L", cfg.pnl) +
      check("auto", "Capture fills", cfg.auto) +
      "</div>" +
      (edit
        ? "<h3>Session · " +
          currency() +
          "</h3>" +
          check("tax", "Use dated sell tax if supplied", s.useTax !== false) +
          "<p>Illustrative rates in basis points. Cancel open orders before changing fees.</p>" +
          Object.entries(s.costs)
            .map(
              ([m, arr]) =>
                '<div class="row">' +
                m +
                arr
                  .map((v, i) =>
                    field(
                      m + i,
                      [
                        "Commission",
                        "Sell tax",
                        "Other",
                        s.localCurrency || s.virtual ? "FX (unused)" : "Exchange",
                      ][i],
                      v,
                    ),
                  )
                  .join("") +
                "</div>",
            )
            .join("")
        : "") +
      '<p>B / S order · → next day · Shift → five days · Space play · Tab cycle · F expand · T / H / V draw · Delete remove · Ctrl Z / Y history · Ctrl Shift S capture</p><button id="apply" class="primary">Apply</button>',
  );
  if (edit && (s.localCurrency || s.virtual))
    for (const m in s.costs) {
      $(m + 3).value = 0;
      $(m + 3).disabled = true;
    }
  $("apply").onclick = () => {
    if (
      ![num("cols"), num("panel")].every(Number.isInteger) ||
      num("cols") < 0 ||
      num("cols") > 12 ||
      num("panel") < 30 ||
      num("panel") > 500
    ) {
      error(Error("Columns 0–12, panel 30–500"));
      return;
    }
    if (edit) {
      let costs = structuredClone(s.costs);
      for (let m in costs) costs[m] = costs[m].map((_, i) => num(m + i));
      try {
        for (const m in costs)
          for (let i = 0; i < 4; i++)
            if (!$(m + i).disabled && !$(m + i).value.trim())
              throw Error("Check fees");
        setSessionCosts(s, costs, $("tax").checked);
      } catch (e) {
        error(e);
        return;
      }
    }
    Object.assign(cfg, {
      panel: num("panel"),
      columns: num("cols"),
      up: $("up").value,
      down: $("down").value,
      markers: $("marks").checked,
      pnl: $("pnl").checked,
      auto: $("auto").checked,
    });
    views = {};
    save();
    modal.close();
    if (s) draw();
  };
};
$("studies").onclick = () => {
  let list = structuredClone(cfg.indicators);
  function show() {
    dialog(
      "Indicators",
      '<div class="row"><select id="preset">' +
        options(Object.keys(cfg.presets)) +
        '</select><button id="load">Load</button><button id="store">Save preset</button><select id="extra">' +
        options(Object.keys(parameters)) +
        '</select><button id="add">Add</button><button id="apply" class="primary">Apply</button></div><table><tr><th>On</th><th>Study</th><th>Parameters</th><th>Color</th><th>Width</th></tr>' +
        list
          .map(
            (i, j) =>
              "<tr><td>" +
              check("on" + j, "", i.on) +
              "</td><td>" +
              i.key +
              "</td><td>" +
              i.args.map((n, k) => field("arg" + j + "_" + k, "", n)).join("") +
              "</td><td>" +
              field("color" + j, "", i.color, "color") +
              "</td><td>" +
              field("width" + j, "", i.width) +
              '</td><td><button id="del' +
              j +
              '">×</button></td></tr>',
          )
          .join("") +
        "</table>",
    );
    function read() {
      list.forEach((i, j) => {
        i.args = i.args.map((_, k) => num("arg" + j + "_" + k));
        i.width = num("width" + j);
        i.on = $("on" + j).checked;
        i.color = $("color" + j).value;
        if (
          i.args.some(
            (n, k) =>
              n <= 0 ||
              n > 500 ||
              (!(i.key == "Bollinger" && k == 1) && !Number.isInteger(n)),
          ) ||
          i.width < 0.5 ||
          i.width > 8
        )
          throw Error("Check periods (1–500) and width (0.5–8)");
      });
    }
    list.forEach(
      (_, j) =>
        ($("del" + j).onclick = () => {
          read();
          list.splice(j, 1);
          show();
        }),
    );
    $("add").onclick = () => {
      read();
      let key = $("extra").value;
      list.push({
        key,
        args: parameters[key].slice(
          0,
          ["SMA", "EMA", "Volume MA"].includes(key) ? 1 : 3,
        ),
        width: 1,
        color: colors[0],
        on: true,
      });
      show();
    };
    $("load").onclick = () => {
      if ($("preset").value) {
        list = structuredClone(cfg.presets[$("preset").value]);
        show();
      }
    };
    $("store").onclick = () => {
      read();
      let k = prompt("Preset name");
      if (k && k != "__proto__") {
        cfg.presets[k] = structuredClone(list);
        save();
        show();
      }
    };
    $("apply").onclick = () => {
      read();
      cfg.indicators = list;
      save();
      modal.close();
      draw();
    };
  }
  show();
};
function download(blob, name) {
  let url = URL.createObjectURL(blob),
    a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
async function screenshot(single, copy, pick = false) {
  let target = single ? charts.find((c) => c.a == active).el : document.body;
  let name = "Dune-" + Date.now() + ".png";
  let file =
    pick && window.showSaveFilePicker
      ? await showSaveFilePicker({ suggestedName: name })
      : null;
  let image = htmlToImage.toBlob(target, {
    backgroundColor: "#0a101a",
    filter: (n) => n !== modal && n !== $("toast"),
  });
  if (copy)
    return navigator.clipboard.write([
      new ClipboardItem({ "image/png": image }),
    ]);
  let blob = await image;
  if (file) {
    let stream = await file.createWritable();
    await stream.write(blob);
    await stream.close();
  } else download(blob, name);
}
$("capture").onclick = () => {
  dialog(
    "Capture",
    '<div class="row"><select id="area">' +
      options(["Selected chart", "Full app"]) +
      '</select><button id="png">Save PNG</button><button id="copy">Copy</button></div>',
  );
  for (let key of ["png", "copy"])
    $(key).onclick = () => {
      modal.close();
      screenshot(!$("area").selectedIndex, key == "copy", key == "png");
    };
};
$("sessions").onclick = async () => {
  stop();
  let all = (await io("sessions", "all"))
    .filter((p) => !p.id.startsWith("explorer-"))
    .reverse();
  dialog(
    "Sessions",
    all
      .map(
        (p, i) =>
          '<div class="row"><span class="grow">' +
          p.mode +
          (p.virtual
            ? " · Virtual price"
            : p.localCurrency
              ? " · Price only · " + p.localCurrency
              : "") +
          " · " +
          p.ids.length +
          " assets · " +
          (p.ended
            ? p.start + " – " + p.day
            : p.mask
              ? "Day " + p.curve.length
              : p.day) +
          " · " +
          p.version.slice(0, 8) +
          " / " +
          p.id.slice(0, 5) +
          '</span><button id="resume' +
          i +
          '">' +
          (p.ended ? "View" : "Resume") +
          "</button></div>",
      )
      .join("") || "No saved sessions",
  );
  all.forEach(
    (p, i) =>
      ($("resume" + i).onclick = async () =>
        loadSession(p, await io("data", "get", p.version))),
  );
};
function review() {
  if (s?.review) return $("sessions").click();
  if (!s || explorer()) return notice("Open a trading session first");
  let decimals = currency() == "KRW" ? 0 : 2,
    cs = cycleStats(s, decimals);
  let stats = Object.entries(metrics(s))
    .map(
      ([label, x]) =>
        '<div class="stat">' +
        label +
        "<h3>" +
        (!Number.isFinite(x)
          ? "—"
          : ["Payoff ratio", "Total trades", "Holding days"].includes(label)
            ? fmt(x)
            : fmt(x * 100) + "%") +
        "</h3></div>",
    )
    .join("");
  const keys = [
    "date",
    "num",
    "id",
    "status",
    "side",
    "kind",
    "method",
    "tif",
    "qty",
    "price",
    "fx",
    "fee",
    "total",
    "profit",
    "ret",
    "days",
    "ratio",
    "timing",
    "taxSource",
    "accountCurrency",
    "priceOnly",
  ];
  let rows = s.log.map((f) =>
    keys.map((k) =>
      k == "date"
        ? dateLabel(f.date)
        : k == "id" && namesHidden()
          ? "Asset " + (s.ids.indexOf(f.id) + 1)
          : k === "accountCurrency"
            ? currency()
            : k === "priceOnly"
              ? !!s.localCurrency
              : (f[k] ?? ""),
    ),
  );
  dialog(
    "Session review",
    (s.ended
      ? "<p><b>" +
        s.start +
        " – " +
        s.day +
        " · " +
        progress() +
        " trading days</b><br>" +
        assets.map((a) => esc(a.market + " " + a.code + " · " + a.name)).join("<br>") +
        "</p>"
      : "") +
      '<div class="row">' +
      stats +
      "</div>" +
      cycleTable(cs) +
      "<h3>Equity · " +
      currency() +
      (s.localCurrency ? (yahooAdjusted(assets) ? " · Adjusted practice" : " · Price only") : "") +
      '</h3><canvas id="curve"></canvas><div class="row">' +
      check("hold", "Compare Buy &amp; Hold", false) +
      '</div><div class="legend" id="curveNote"></div><div class="row">' +
      (s.log.some((f) => f.status == "Filled")
        ? '<button id="replayTrades" class="primary">Replay trades</button>'
        : "") +
      '<button id="csv">Export CSV</button> FIFO · returns per sale · holding period in calendar days</div><table><tr><th>Date</th><th>#</th><th>Asset</th><th>Status</th><th>Side</th><th>Execution</th><th>Qty</th><th>Price</th><th>P/L</th><th>Timing</th></tr>' +
      rows
        .map(
          (r, i) =>
            "<tr>" +
            [0, 1, 2, 3, 4, 5, 8, 9, 13, 17]
              .map(
                (k) =>
                  "<td>" +
                  esc(typeof r[k] == "number" ? fmt(r[k]) : r[k]) +
                  "</td>",
              )
              .join("") +
            "<td>" +
            (r[3] == "Filled"
              ? '<button id="at' + i + '">Chart</button>'
              : "") +
            "</td></tr>",
        )
        .join("") +
      "</table>",
  );
  drawEquity(false);
  $("hold").onchange = () => drawEquity($("hold").checked);
  if ($("replayTrades"))
    $("replayTrades").onclick = () => startReplay();
  $("csv").onclick = () =>
    download(
      new Blob([[keys, ...rows].map((r) => r.join(",")).join("\r\n")], {
        type: "text/csv",
      }),
      "Dune.csv",
    );
  s.log.forEach((f, i) => {
    if (f.status == "Filled")
      $("at" + i).onclick = () => {
        let p = structuredClone(s);
        Object.assign(p, {
          review: true,
          views: f.views || {},
          day: f.date,
          lines: f.lines,
          settings: f.settings,
          log: p.log.slice(0, i + 1),
          curve: p.curve.filter((x) => x[0] <= f.date),
        });
        loadSession(p, data);
        active = assets.find((a) => a.id == f.id);
        expanded = true;
        draw();
        $("summary").textContent = "Read-only · Sessions to resume";
      };
  });
}
$("review").onclick = review;
document.addEventListener("keydown", (e) => {
  if (
    !s ||
    modal.open ||
    e.isComposing ||
    e.repeat ||
    e.altKey ||
    e.metaKey ||
    e.target.closest("input,select,textarea,[contenteditable]")
  )
    return;
  let k = e.key.toLowerCase();
  if (e.target.closest("button") && [" ", "enter"].includes(k)) return;
  let action = e.ctrlKey
    ? { z: "undo", y: "redo", s: e.shiftKey ? "capture" : null }[k]
    : {
        b: "buy",
        s: "sell",
        arrowright: s.replay ? null : e.shiftKey ? "five" : "next",
        " ": "play",
        f: "focus",
        delete: "remove",
      }[k];
  if (action) {
    if (!$(action).hidden && !$(action).closest("[hidden]")) {
      e.preventDefault();
      $(action).click();
    }
    return;
  }
  if (e.ctrlKey) return;
  if (s.replay && ["arrowleft", "arrowright"].includes(k)) {
    e.preventDefault();
    showTrade(s.replay.i + (k == "arrowright" ? 1 : -1));
    return;
  }
  if (k == "tab") {
    e.preventDefault();
    selectChart(
      assets[
        (assets.indexOf(active) + (e.shiftKey ? -1 : 1) + assets.length) %
          assets.length
      ],
    );
    if (expanded) draw();
  } else if (["h", "t", "v", "escape"].includes(k))
    drawingTool(
      { h: "Horizontal", t: "Trend", v: "Vertical", escape: "Pan" }[k],
    );
});

function cycleTable(cs) {
  let pct = (x) => (Number.isFinite(x) ? fmt(x * 100) + "%" : "—");
  let rows = [
    ["Completed cycles", (m) => m.cycles],
    ["Wins", (m) => m.wins],
    ["Losses", (m) => m.losses],
    ["Zero P/L · excluded", (m) => m.zero],
    ["Open at end · excluded", (m) => m.open],
    ["Cycle win rate", (m) => pct(m.rate)],
  ];
  return (
    '<table><tr><th>Cycles</th><th>With fees</th><th>Without fees</th></tr>' +
    rows
      .map(
        ([label, f]) =>
          "<tr><td>" + label + "</td><td>" + f(cs.fees) + "</td><td>" + f(cs.gross) + "</td></tr>",
      )
      .join("") +
    "</table>"
  );
}

function showCandles() {
  $("bars").value = views[active?.id]?.count ?? cfg.count;
}
function drawEquity(compare) {
  let canvas = $("curve"),
    ctx = canvas.getContext("2d"),
    ratio = devicePixelRatio,
    W = canvas.clientWidth,
    H = canvas.clientHeight,
    mine = [s.initial, ...s.curve.map((x) => x[1])],
    hold = compare ? buyHold(s, assets) : null,
    other = hold ? [s.initial, ...hold.curve.map((x) => x[1])] : [];
  let all = mine.concat(other),
    lo = Math.min(...all),
    hi = Math.max(...all),
    left = 78,
    width = W - left - 6,
    bottom = H - 20;
  let X = (i) => left + (i * width) / (mine.length - 1 || 1),
    Y = (v) => bottom - ((bottom - 10) * (v - lo)) / (hi - lo || 1);
  canvas.width = Math.round(W * ratio);
  canvas.height = Math.round(H * ratio);
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.font = "11px Segoe UI, sans-serif";
  ctx.fillStyle = "#93a7be";
  ctx.fillText(fmt(hi), 0, 14);
  if (hi != lo) ctx.fillText(fmt(lo), 0, bottom);
  ctx.fillText(dateLabel(s.start), left, H - 4);
  ctx.textAlign = "right";
  ctx.fillText(dateLabel(s.day), W - 6, H - 4);
  ctx.textAlign = "left";
  ctx.setLineDash([3, 4]);
  ctx.strokeStyle = "#45566b";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(left, Y(s.initial));
  ctx.lineTo(W - 6, Y(s.initial));
  ctx.stroke();
  ctx.setLineDash([]);
  for (let [values, color] of [
    [other, "#f5b942"],
    [mine, cfg.up],
  ]) {
    if (!values.length) continue;
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    values.forEach((v, i) => ctx.lineTo(X(i), Y(v)));
    ctx.stroke();
  }
  let ret = (values) => values.at(-1) / s.initial - 1,
    pct = (x) => fmt(x * 100) + "%";
  $("curveNote").innerHTML =
    '<b style="color:' +
    esc(cfg.up) +
    '">━ Session ' +
    pct(ret(mine)) +
    "</b>" +
    (hold
      ? ' &nbsp; <b style="color:#f5b942">━ Buy &amp; Hold ' +
        pct(ret(other)) +
        "</b> &nbsp; Difference " +
        fmt((ret(mine) - ret(other)) * 100) +
        "%p<br>Equal cash per instrument at the first close from the start date, then held. " +
        hold.held +
        " of " +
        assets.length +
        " bought in whole shares; the rest stays in cash. " +
        (hold.legacy
          ? "Legacy session: original fee settings unavailable; rates frozen at migration."
          : "Benchmark uses the session's starting fee rates.")
      : "");
}
const fills = () => s.log.filter((f) => f.status == "Filled");
function startReplay() {
  let origin = s,
    copy = structuredClone(s);
  Object.assign(copy, { review: true, views: {}, replay: { i: 0 } });
  loadSession(copy, data);
  replayOrigin = origin;
  showTrade(0);
}
function showTrade(i) {
  let list = fills();
  i = Math.min(Math.max(0, i), list.length - 1);
  let f = list[i];
  s.replay = { i, id: f.id, date: f.date };
  active = assets.find((a) => a.id == f.id);
  expanded = true;
  draw();
  charts[0].center(f.date);
  $("tradeInfo").innerHTML =
    i +
    1 +
    " / " +
    list.length +
    " · " +
    nameOf(active) +
    " · " +
    f.side +
    " " +
    fmt(f.qty) +
    " @ " +
    fmt(f.price) +
    " · " +
    dateLabel(f.date) +
    (f.profit == null
      ? ""
      : " · P/L " + fmt(f.profit) + " (" + fmt(f.ret * 100) + "%)");
  $("summary").textContent = "Read-only";
  $("prevTrade").disabled = i == 0;
  $("nextTrade").disabled = i == list.length - 1;
}
$("prevTrade").onclick = () => showTrade(s.replay.i - 1);
$("nextTrade").onclick = () => showTrade(s.replay.i + 1);
$("exitReplay").onclick = () => loadSession(replayOrigin, data);
