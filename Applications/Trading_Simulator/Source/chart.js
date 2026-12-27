"use strict";
let charts = [],
  selected = null,
  tool = "Pan",
  pointer = null,
  undoStack = [],
  redoStack = [],
  frame;
function repaint() {
  if (!frame)
    frame = requestAnimationFrame(() => {
      frame = null;
      charts.forEach((c) => c.paint());
    });
}
function mutate(fn) {
  undoStack.push(structuredClone(s.lines));
  redoStack = [];
  fn();
  save();
  repaint();
}
function restore(from, to) {
  if (!from.length) return;
  to.push(s.lines);
  s.lines = from.pop();
  selected = null;
  save();
  repaint();
}
function drawingTool(t) {
  tool = t;
  selected = null;
  document
    .querySelectorAll("[data-tool]")
    .forEach((b) => b.classList.toggle("active", b.dataset.tool == t));
  repaint();
}
function selectChart(a) {
  active = a;
  for (let c of charts) c.el.classList.toggle("selected", c.a === a);
  showCandles();
  summary();
}
function makeChart(a, el) {
  let canvas = el.querySelector("canvas"),
    ctx = canvas.getContext("2d"),
    drag,
    paths = [],
    map;
  let view = (views[a.id] ??= { count: cfg.count, offset: 0 });
  let bars = history(a, s.day, cfg.tf);
  let groups = { price: [] };
  for (let i of cfg.indicators.filter((i) => i.on)) {
    let group = ["SMA", "EMA", "Bollinger"].includes(i.key)
      ? "price"
      : i.key == "Volume MA"
        ? "Volume"
        : i.key;
    let series = study(bars, i.key, i.args);
    series.forEach((values, j) =>
      (groups[group] ??= []).push({ ...i, values, j }),
    );
  }
  function paint() {
    let W = canvas.clientWidth,
      H = canvas.clientHeight,
      dpr = devicePixelRatio;
    if (!W || !H) return;
    if (
      canvas.width != Math.round(W * dpr) ||
      canvas.height != Math.round(H * dpr)
    ) {
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.font = "11px Segoe UI, sans-serif";
    function line(x, y, u, v, color, w = 1) {
      ctx.strokeStyle = color;
      ctx.lineWidth = w;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(u, v);
      ctx.stroke();
    }
    function label(text, x, y, color = "#93a7be") {
      ctx.fillStyle = color;
      ctx.fillText(text, x, y);
    }
    if (!bars.length) {
      label("No closed bars", 10, 24);
      return;
    }
    view.offset = Math.min(Math.max(0, view.offset), bars.length - 1);
    let end = bars.length - view.offset,
      start = Math.max(0, end - view.count),
      shown = bars.slice(start, end);
    let width = W - 68,
      dx = width / shown.length,
      X = (i) => (i - start + 0.5) * dx;
    let idx = (d) => {
      let k = period(d, cfg.tf),
        left = 0,
        right = bars.length;
      while (left < right) {
        let mid = (left + right) >> 1;
        if (period(bars[mid].d, cfg.tf) < k) left = mid + 1;
        else right = mid;
      }
      return left < bars.length ? left : -1;
    };
    let lower = Object.keys(groups).length - 1,
      base = H - 20,
      panel = Math.min(cfg.panel, base * Math.min(0.22, 0.55 / (lower || 1))),
      height = base - panel * lower;
    let lo = Math.min(...shown.map((b) => b.l)),
      hi = Math.max(...shown.map((b) => b.h));
    if (hi == lo) {
      hi += 1;
      lo -= 1;
    }
    let Y = (p) => 9 + ((hi - p) / (hi - lo)) * (height - 18);
    map = {
      dx,
      height,
      point: (x, y) => ({
        d: bars[Math.max(0, Math.min(end - 1, start + Math.floor(x / dx)))].d,
        p: hi - ((y - 9) * (hi - lo)) / (height - 18),
      }),
    };
    let steps = Math.max(1, Math.floor(height / 55));
    for (let i = 0; i <= steps; i++) {
      let p = lo + ((hi - lo) * i) / steps,
        y = Y(p);
      line(0, y, width, y, "#202e3e");
      label(fmt(p), width + 4, y + 4);
    }
    for (let i = start; i < end; i += Math.max(1, Math.ceil(90 / dx))) {
      line(X(i), 0, X(i), base, "#192636");
      label(dateLabel(bars[i].d), Math.max(2, X(i) - 18), H - 4);
    }
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, width, height);
    ctx.clip();
    shown.forEach((b, i) => {
      let x = X(start + i),
        color = b.c >= b.o ? cfg.up : cfg.down,
        w = Math.max(1, dx * 0.68);
      line(x, Y(b.h), x, Y(b.l), color);
      ctx.fillStyle = color;
      ctx.fillRect(
        x - w / 2,
        Math.min(Y(b.o), Y(b.c)),
        w,
        Math.max(1, Math.abs(Y(b.o) - Y(b.c))),
      );
    });
    ctx.restore();
    Object.entries(groups).forEach(([name, series], k) => {
      let top = k ? height + (k - 1) * panel : 0,
        h = k ? panel : height;
      let vals = series
        .flatMap((i) => i.values.slice(start, end))
        .filter(Number.isFinite);
      let min = name == "Volume" ? 0 : Math.min(...vals),
        max = Math.max(...vals);
      let y = k ? (p) => top + 4 + ((max - p) / (max - min || 1)) * (h - 8) : Y;
      if (k) {
        line(0, top, W, top, "#2b3949");
        if (vals.length) label(fmt(vals.at(-1)), width + 4, top + h / 2);
      }
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, top, width, h);
      ctx.clip();
      for (let i of series) {
        ctx.globalAlpha = 1 - i.j * 0.21;
        ctx.beginPath();
        ctx.strokeStyle = ctx.fillStyle = i.color;
        ctx.lineWidth = i.width;
        for (let t = start; t < end; t++) {
          let v = i.values[t];
          if (v == null) continue;
          if (i.key == "Volume")
            ctx.fillRect(X(t) - dx * 0.32, y(v), dx * 0.64, top + h - y(v));
          else ctx.lineTo(X(t), y(v));
        }
        ctx.stroke();
      }
      ctx.restore();
      if (k) label(name, 5, top + 12, "#cddae7");
    });
    if (cfg.markers || s.replay)
      for (let f of s.log.filter(
        (f) => f.id == a.id && f.status == "Filled" && f.date <= s.day,
      )) {
        let i = idx(f.date);
        if (i >= start && i < end) {
          let buy = f.side == "Buy",
            x = X(i),
            y = Y(f.price),
            tag = Math.max(
              9,
              Math.min(height - 9, Y(buy ? bars[i].l : bars[i].h) + (buy ? 14 : -14)),
            );
          line(x, y, x, tag, "#ffffff");
          ctx.fillStyle = buy ? cfg.up : cfg.down;
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.arc(x, tag, 8, 0, 2 * Math.PI);
          ctx.fill();
          ctx.stroke();
          ctx.beginPath();
          ctx.arc(x, y, 2.5, 0, 2 * Math.PI);
          ctx.stroke();
          label(f.side[0], x - 3.5, tag + 4, "#07111b");
        }
      }
    if (s.replay && s.replay.id == a.id) {
      let i = idx(s.replay.date);
      if (i >= start && i < end) {
        ctx.setLineDash([4, 4]);
        line(X(i), 0, X(i), base, "#f5b942");
        ctx.setLineDash([]);
      }
    }
    paths = [];
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, width, height);
    ctx.clip();
    if (cfg.visible)
      for (let l of s.lines[a.id] || []) {
        let coord = (p) => [X(idx(p.d)), Y(p.p)],
          u = coord(l.a),
          v = coord(l.b);
        if (l.kind == "Horizontal") {
          u[0] = 0;
          v = [width, u[1]];
        }
        if (l.kind == "Vertical") {
          u[1] = 0;
          v = [u[0], height];
        }
        line(...u, ...v, l.color, l.width);
        paths.push({ l, u, v });
        if (selected === l)
          for (let [x, y] of [u, v]) {
            ctx.fillStyle = "white";
            ctx.fillRect(x - 4, y - 4, 8, 8);
          }
      }
    ctx.restore();
    if (pointer && (cfg.sync || pointer.a == a)) {
      let i = idx(pointer.d);
      if (
        i >= start &&
        i < end &&
        period(bars[i].d, cfg.tf) == period(pointer.d, cfg.tf)
      ) {
        let x = X(i),
          b = bars[i];
        line(x, 0, x, base, "#778ba1");
        if (pointer.a == a) {
          line(0, pointer.y, width, pointer.y, "#778ba1");
          label(fmt(pointer.p), width + 4, pointer.y, "white");
        }
        ctx.fillStyle = "#0a111cee";
        ctx.fillRect(0, 0, width, 17);
        label(
          dateLabel(b.d) +
            "  " +
            (W < 470
              ? fmt(b.c)
              : "O " +
                fmt(b.o) +
                "   H " +
                fmt(b.h) +
                "   L " +
                fmt(b.l) +
                "   C " +
                fmt(b.c) +
                "   V " +
                fmt(b.v)),
          4,
          12,
          "white",
        );
      }
    }
  }
  function linked(fn) {
    for (let c of charts) if (cfg.sync || c.a === a) fn(c.view, c);
    showCandles();
    repaint();
  }
  canvas.onwheel = (e) => {
    e.preventDefault();
    if (!map) return;
    linked((v, c) => {
      let n = Math.min(
        1500,
        Math.max(8, Math.round(v.count * (e.deltaY > 0 ? 1.18 : 0.85))),
      );
      v.offset = Math.max(
        0,
        v.offset +
          Math.round(
            (Math.min(c.size, v.count) - n) *
              (1 - e.offsetX / (canvas.clientWidth - 68)),
          ),
      );
      v.count = n;
    });
  };
  canvas.onpointerdown = (e) => {
    if (!map || e.button !== 0) return;
    selectChart(a);
    canvas.setPointerCapture(e.pointerId);
    let x = e.offsetX,
      y = e.offsetY,
      p = map.point(x, y);
    selected = null;
    if (tool != "Pan" && y < map.height) {
      let l = { kind: tool, a: p, b: p, width: cfg.weight, color: cfg.ink };
      cfg.visible = true;
      mutate(() => (s.lines[a.id] ??= []).push(l));
      selected = l;
      drag = { l, end: "b", origin: p, fresh: true };
      return;
    }
    for (let { l, u, v } of paths.slice().reverse()) {
      let dist = ([r, t]) => Math.hypot(x - r, y - t),
        dx = v[0] - u[0],
        dy = v[1] - u[1];
      let t = Math.min(
        1,
        Math.max(
          0,
          ((x - u[0]) * dx + (y - u[1]) * dy) / (dx * dx + dy * dy || 1),
        ),
      );
      if (y <= map.height && dist([u[0] + t * dx, u[1] + t * dy]) < 8) {
        selected = l;
        drag = {
          l,
          origin: p,
          end:
            l.kind == "Trend"
              ? dist(u) < 10
                ? "a"
                : dist(v) < 10
                  ? "b"
                  : null
              : "a",
          old: structuredClone(l),
        };
        $("ink").value = l.color;
        $("weight").value = l.width;
        repaint();
        return;
      }
    }
    drag = { x };
    repaint();
  };
  canvas.onpointermove = (e) => {
    if (!map) return;
    let x = e.offsetX,
      y = e.offsetY,
      p = map.point(x, y);
    pointer = { a, ...p, y };
    if (drag?.l) {
      let { l, end, old, origin } = drag;
      if (!drag.fresh && !drag.changed) {
        mutate(() => {});
        drag.changed = true;
      }
      if (end) l[end] = p;
      else {
        let index = (d) => bars.findIndex((b) => b.d == d),
          delta = index(p.d) - index(origin.d);
        for (let k of ["a", "b"]) {
          let b = bars[index(old[k].d) + delta];
          if (b) l[k] = { d: b.d, p: old[k].p + p.p - origin.p };
        }
      }
    } else if (drag) {
      let steps = Math.trunc((x - drag.x) / map.dx);
      if (steps) {
        linked((v) => (v.offset += steps));
        drag.x += steps * map.dx;
      }
    }
    repaint();
  };
  canvas.onpointerup = canvas.onpointercancel = () => {
    if (drag?.l) {
      if (drag.fresh && drag.l.kind == "Trend" && drag.l.a === drag.l.b) {
        s.lines[a.id].pop();
        selected = null;
      }
      save();
      tool = "Pan";
      document
        .querySelectorAll("[data-tool]")
        .forEach((b) => b.classList.toggle("active", b.dataset.tool == tool));
    }
    drag = null;
  };
  canvas.onpointerleave = () => {
    pointer = null;
    repaint();
  };
  function center(date) {
    let k = period(date, cfg.tf),
      i = bars.findIndex((b) => period(b.d, cfg.tf) >= k);
    if (i < 0) i = bars.length - 1;
    view.offset = Math.max(
      0,
      Math.min(
        bars.length - view.count,
        bars.length - i - Math.ceil(view.count / 2),
      ),
    );
    paint();
  }
  return { a, el, paint, center, view, size: bars.length };
}
