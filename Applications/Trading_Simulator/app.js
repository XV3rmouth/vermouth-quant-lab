"use strict";
const $ = (id) => document.getElementById(id),
  fmt = (x) =>
    Number.isFinite(x)
      ? x.toLocaleString("en-US", { maximumFractionDigits: 2 })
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
let cfg = JSON.parse(localStorage.getItem("trading-simulator-settings-v1")) || {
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
  localStorage.setItem("trading-simulator-settings-v1", JSON.stringify(cfg));
  if (s && !s.review) {
    s.settings = structuredClone(cfg);
    io("sessions", "put", s.id, s);
  }
}
let req = indexedDB.open("trading-simulator-v1", 1);
req.onupgradeneeded = () =>
  ["data", "sessions"].forEach((k) => req.result.createObjectStore(k));
req.onerror = () => notice("Enable browser storage to use the simulator");
req.onsuccess = async () => {
  db = req.result;
  latest = localStorage.getItem("trading-simulator-latest");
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
  if (old && (old.basis !== d.basis || JSON.stringify(old.assets) !== JSON.stringify(d.assets)))
    throw Error("Version conflict");
  await io("data", "put", d.version, d);
  latest = d.version;
  localStorage.setItem("trading-simulator-latest", latest);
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
const currency = () => s.localCurrency || "KRW";
async function start() {
  stop();
  if (!latest) return $("file").click();
  let d = await io("data", "get", latest),
    past = await io("sessions", "all");
  const limited = d.basis === "price-only";
  dialog(
    limited ? "New session · Price only" : "New session",
    '<div class="row"><label>Mode<select id="type">' +
      options(
        limited
          ? ["Individual", "Chart Explorer"]
          : ["Chart Explorer", "Individual", "Portfolio"],
      ) +
      '</select></label><label>Market<select id="market">' +
      options(["All Markets", ...new Set(d.assets.map((a) => a.market))]) +
      '</select></label><label id="single">Instrument<select id="asset"></select></label></div><div class="row">' +
      field("day", "Start date", "", "date") +
      check("random", "Random · prefer unseen", false) +
      field("capital", '<span id="unit">Capital · KRW</span>', 10000000) +
      check("blind", "Hide names", false) +
      check("mask", "Hide dates", false) +
      "</div>" +
      (limited
        ? "<p>Raw prices in local currency. Corporate actions and trading restrictions are unverified. Splits may distort returns. No FX conversion or dividends.</p>"
        : "") +
      '<p>Dates use completed UTC days. Prices are unadjusted. Check cost assumptions in Settings before trading.</p><button id="go" class="primary">Start</button>',
  );
  let list, valid;
  function range() {
    let portfolio = $("type").value == "Portfolio";
    $("single").hidden = portfolio;
    let chosen = portfolio ? list : [list[$("asset").selectedIndex]];
    if (limited)
      $("unit").textContent =
        "Capital · " + { KR: "KRW", US: "USD", JP: "JPY" }[chosen[0].market];
    valid = dates(chosen);
    $("day").min = valid[0] || "";
    $("day").max = valid.at(-1) || "";
    $("day").value =
      $("type").value == "Chart Explorer" ? valid.at(-1) : valid[0];
    return chosen;
  }
  function change() {
    list = d.assets.filter(
      (a) =>
        $("market").value == "All Markets" || $("market").value == a.market,
    );
    $("asset").innerHTML = options(list.map((a) => a.code + " · " + a.name));
    range();
  }
  $("market").onchange = change;
  $("asset").onchange = $("type").onchange = range;
  change();
  $("go").onclick = () => {
    let date = $("day").value,
      chosen = range();
    $("day").value = date;
    if (!valid.length) throw Error("No common learning dates");
    if ($("random").checked) {
      let unseen = valid
        .slice(0, -1)
        .filter(
          (day) =>
            !past.some(
              (p) =>
                p.mode != "Chart Explorer" &&
                p.ids.some((id) => chosen.some((a) => a.id == id)) &&
                p.start <= day &&
                p.day >= day,
            ),
        );
      let pool = unseen.length ? unseen : valid.slice(0, -1);
      date = pool[Math.floor(Math.random() * pool.length)] || valid[0];
    }
    if (!valid.includes(date)) throw Error("Choose a trading date");
    let next = session(chosen, date, num("capital"), d.version);
    if (limited)
      next.localCurrency = { KR: "KRW", US: "USD", JP: "JPY" }[
        chosen[0].market
      ];
    Object.assign(next, {
      mode: $("type").value,
      blind: $("blind").checked,
      mask: $("mask").checked,
    });
    loadSession(next, d);
  };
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
function loadSession(next, d) {
  stop();
  modal.close();
  data = d;
  s = next;
  assets = d.assets.filter((a) => s.ids.includes(a.id));
  days = dates(assets);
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
const nameOf = (a) =>
  s.blind ? "Asset " + (assets.indexOf(a) + 1) : esc(a.code + " · " + a.name);
const dateLabel = (d) =>
  s.mask
    ? "#" + Math.round((Date.parse(d) - Date.parse(s.start)) / 86400000)
    : d;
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
  $("jump").hidden = !explorer() || s.mask;
  $("jump").value = s.day;
  $("today").textContent = dateLabel(s.day);
  $("mode").textContent = s.review
    ? "Review"
    : s.mode +
      (s.localCurrency ? " · Price only" : "") +
      (s.ended ? " · Ended" : "");
  $("tf").value = cfg.tf;
  $("ink").value = cfg.ink;
  $("weight").value = cfg.weight;
  $("sync").classList.toggle("active", cfg.sync);
  $("show").classList.toggle("active", cfg.visible);
  $("focus").textContent = expanded ? "Restore" : "Expand";
  let list = expanded ? [active] : assets,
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
      { KR: "KRW", US: "USD", JP: "JPY" }[a.market] +
      ' <button title="Expand or restore">⛶</button></div><canvas></canvas>' +
      (trading()
        ? '<div><button>−1</button><span class="grow">' +
          q +
          " → " +
          (q + delta) +
          " · " +
          sum(pending.map((o) => o.qty)) +
          " open</span><button>+1</button><button>Order</button></div>"
        : "");
    grid.append(el);
    el.onpointerdown = () => selectChart(a);
    let [zoom, minus, plus, order] = el.querySelectorAll("button");
    zoom.onclick = () => {
      selectChart(a);
      focusChart();
    };
    if (order) {
      minus.onclick = () => quick("Sell", a);
      plus.onclick = () => quick("Buy", a);
      order.onclick = () => ticket("Buy", a);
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
function quick(side, a = active) {
  if (!trading()) return;
  let opposite = s.orders.findLast(
    (o) => o.id == a.id && o.quick && o.side != side,
  );
  if (opposite) cancel(s, opposite.num);
  else {
    place(s, assets, {
      id: a.id,
      side,
      kind: "Next Open",
      method: "Quantity",
      amount: 1,
      tif: "DAY",
    });
    s.orders.at(-1).quick = true;
  }
  save();
  draw();
}
function ticket(side, a = active, order) {
  if (!trading()) return;
  let buy = side == "Buy";
  dialog(
    side + " · " + nameOf(a),
    '<div class="row"><label>Size<select id="method">' +
      options(
        order
          ? ["Quantity"]
          : [
              "Quantity",
              "Amount",
              ...(buy ? ["Max Order", "Max Position"] : ["Sell All"]),
            ],
      ) +
      "</select></label>" +
      field("amount", "Shares or " + currency(), order?.qty || 1) +
      '<label>Execution<select id="kind">' +
      options(["Next Open", "Current Close", "Limit"]) +
      "</select></label>" +
      field("limit", "Limit · local", order?.price || lastBar(a, s.day).c) +
      '<label>Validity<select id="tif">' +
      options(["DAY", "GTC"]) +
      "</select></label></div><p>Free " +
      currency() +
      " " +
      fmt(freeCash(s)) +
      " · Available " +
      available(s, a.id) +
      ' shares. Current Close uses a known price for practice and may be unrealistic. Next Open uses an estimated reservation. Gaps may cause rejection.</p><button class="primary" id="submit">' +
      (order ? "Replace" : "Place") +
      " order</button>",
  );
  if (order) {
    $("kind").value = order.kind;
    $("tif").value = order.tif;
  }
  function toggle() {
    $("limit").disabled = $("tif").disabled = $("kind").value != "Limit";
    $("amount").disabled = !["Quantity", "Amount"].includes($("method").value);
  }
  $("kind").onchange = $("method").onchange = toggle;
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
          method: $("method").value,
          amount: num("amount"),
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
  if (confirm("End this session and cancel pending orders?")) {
    for (let o of [...s.orders]) cancel(s, o.num, "Ended");
    s.ended = true;
    save();
    draw();
    review();
  }
};
$("options").onclick = () => {
  let edit = s && trading();
  dialog(
    "Settings",
    '<h3>Charts</h3><div class="row">' +
      field("count", "Bars", cfg.count) +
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
          field("oc", "Max Order", s.orderCap) +
          field("pc", "Max Position", s.positionCap) +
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
                        s.localCurrency ? "FX (unused)" : "Exchange",
                      ][i],
                      v,
                    ),
                  )
                  .join("") +
                "</div>",
            )
            .join("")
        : "") +
      '<p>B / S order · + / − stage next open · → next day · Shift → five days · Space play · Tab cycle · F expand · T / H / V draw · Delete remove · Ctrl Z / Y history · Ctrl Shift S capture</p><button id="apply" class="primary">Apply</button>',
  );
  $("apply").onclick = () => {
    if (
      ![num("count"), num("cols"), num("panel")].every(Number.isInteger) ||
      num("count") < 8 ||
      num("count") > 1500 ||
      num("cols") < 0 ||
      num("cols") > 12 ||
      num("panel") < 30 ||
      num("panel") > 500
    )
      throw Error("Bars 8–1500, columns 0–12, panel 30–500");
    if (edit) {
      let costs = structuredClone(s.costs);
      for (let m in costs) costs[m] = costs[m].map((_, i) => num(m + i));
      if (
        Object.values(costs)
          .flat()
          .some((x) => x < 0 || x > 1000) ||
        num("oc") <= 0 ||
        num("pc") <= 0
      )
        throw Error("Check limits and fees");
      if (
        s.orders.length &&
        (JSON.stringify(costs) != JSON.stringify(s.costs) ||
          (s.useTax !== false) != $("tax").checked)
      )
        throw Error("Cancel orders first");
      Object.assign(s, {
        costs,
        useTax: $("tax").checked,
        orderCap: num("oc"),
        positionCap: num("pc"),
      });
    }
    Object.assign(cfg, {
      count: num("count"),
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
  let name = "Trading-Simulator-" + Date.now() + ".png";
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
  let all = (await io("sessions", "all")).reverse();
  dialog(
    "Sessions",
    all
      .map(
        (p, i) =>
          '<div class="row"><span class="grow">' +
          p.mode +
          (p.localCurrency ? " · Price only · " + p.localCurrency : "") +
          " · " +
          p.ids.length +
          " assets · " +
          (p.mask ? "Day " + p.curve.length : p.day) +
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
        : k == "id" && s.blind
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
    '<div class="row">' +
      stats +
      "</div><h3>Equity · " +
      currency() +
      (s.localCurrency ? " · Price only" : "") +
      '</h3><canvas id="curve" width="760" height="130"></canvas><div class="row"><button id="csv">Export CSV</button> FIFO · returns per sale · holding period in calendar days</div><table><tr><th>Date</th><th>#</th><th>Asset</th><th>Status</th><th>Side</th><th>Execution</th><th>Qty</th><th>Price</th><th>P/L</th><th>Timing</th></tr>' +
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
  let ctx = $("curve").getContext("2d"),
    v = [s.initial, ...s.curve.map((x) => x[1])],
    lo = Math.min(...v),
    hi = Math.max(...v);
  ctx.strokeStyle = cfg.up;
  ctx.lineWidth = 2;
  v.forEach((x, i) =>
    ctx.lineTo(
      (i * 755) / (v.length - 1),
      120 - (110 * (x - lo)) / (hi - lo || 1),
    ),
  );
  ctx.stroke();
  $("csv").onclick = () =>
    download(
      new Blob([[keys, ...rows].map((r) => r.map((v) => {
        const text = String(v);
        return '"' + text.replaceAll('"', '""') + '"';
      }).join(",")).join("\r\n")], {
        type: "text/csv",
      }),
      "Trading-Simulator.csv",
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
        arrowright: e.shiftKey ? "five" : "next",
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
  if (k == "tab") {
    e.preventDefault();
    selectChart(
      assets[
        (assets.indexOf(active) + (e.shiftKey ? -1 : 1) + assets.length) %
          assets.length
      ],
    );
    if (expanded) draw();
  } else if (["+", "-"].includes(k)) quick(k == "+" ? "Buy" : "Sell");
  else if (["h", "t", "v", "escape"].includes(k))
    drawingTool(
      { h: "Horizontal", t: "Trend", v: "Vertical", escape: "Pan" }[k],
    );
});
