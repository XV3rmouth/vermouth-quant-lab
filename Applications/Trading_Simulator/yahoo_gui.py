"""Local picker, explicit security confirmation, and asynchronous dataset builder."""
import datetime as dt
import json
import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

from yahoo_builder import build_dataset, default_root, selection_request, parse_tickers, NOTICE
from yahoo_dates import picker_bounds, clamp_date, month_grid, shift_month
from yahoo_lookup import search_tickers, preview_tickers, append_tickers, display_name


def choose_date(parent, variable, side, other):
    low, high = picker_bounds(side, other.get())
    initial = clamp_date(variable.get(), low, high)
    win = tk.Toplevel(parent)
    win.title("Choose " + side + " date")
    win.transient(parent)
    win.resizable(False, False)
    outer = ttk.Frame(win, padding=12)
    outer.pack(fill="both", expand=True)
    nav = ttk.Frame(outer)
    nav.pack(fill="x")
    year = tk.StringVar(value=str(initial.year))
    month = tk.StringVar(value=f"{initial.month:02d}")
    ybox = ttk.Combobox(nav, textvariable=year, values=[str(y) for y in range(low.year, high.year+1)],
                        width=6, state="readonly")
    mbox = ttk.Combobox(nav, textvariable=month, width=4, state="readonly")
    frame = ttk.Frame(outer)
    frame.pack(pady=8)
    def select(d):
        variable.set(d.isoformat())
        win.destroy()
    def draw(*_):
        y = int(year.get())
        months = list(range(low.month if y == low.year else 1, (high.month if y == high.year else 12)+1))
        mbox.configure(values=[f"{m:02d}" for m in months])
        m = min(months[-1], max(months[0], int(month.get())))
        month.set(f"{m:02d}")
        for w in frame.winfo_children():
            w.destroy()
        for c, day in enumerate(("Mo","Tu","We","Th","Fr","Sa","Su")):
            ttk.Label(frame, text=day, anchor="center", width=4).grid(row=0, column=c)
        for r, week in enumerate(month_grid(y, m), 1):
            for c, day in enumerate(week):
                if not day:
                    ttk.Label(frame, text="", width=4).grid(row=r, column=c)
                    continue
                date = dt.date(y,m,day)
                ttk.Button(frame, text=str(day), width=4, command=lambda d=date: select(d),
                           state="normal" if low <= date <= high else "disabled").grid(row=r,column=c,padx=1,pady=1)
        prev.configure(state="normal" if (y,m) > (low.year,low.month) else "disabled")
        nxt.configure(state="normal" if (y,m) < (high.year,high.month) else "disabled")
    def move(delta):
        y,m=shift_month(int(year.get()),int(month.get()),delta)
        year.set(str(y)); month.set(f"{m:02d}"); draw()
    prev=ttk.Button(nav,text="‹",width=3,command=lambda:move(-1))
    nxt=ttk.Button(nav,text="›",width=3,command=lambda:move(1))
    prev.pack(side="left"); ybox.pack(side="left",padx=5); mbox.pack(side="left",padx=2); nxt.pack(side="left")
    ybox.bind("<<ComboboxSelected>>",draw); mbox.bind("<<ComboboxSelected>>",draw)
    ttk.Button(outer,text="Cancel",command=win.destroy).pack(anchor="e")
    draw()
    win.bind("<Escape>", lambda _:win.destroy())
    win.grab_set()


def table(parent, *, height=5, currency=False):
    cols = ("ticker", "name", "exchange", "market", "type") + (("currency",) if currency else ())
    holder = ttk.Frame(parent)
    tree = ttk.Treeview(holder, columns=cols, show="headings", height=height, selectmode="extended")
    for key, title, width in (("ticker","Ticker",100),("name","Company / fund",280),
                               ("exchange","Exchange",120),("market","Market",62),
                               ("type","Type",70),("currency","Currency",70)):
        if key in cols:
            tree.heading(key,text=title)
            tree.column(key,width=width,minwidth=50,stretch=key=="name")
    sy=ttk.Scrollbar(holder,orient="vertical",command=tree.yview)
    sx=ttk.Scrollbar(holder,orient="horizontal",command=tree.xview)
    tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
    tree.grid(row=0,column=0,sticky="nsew"); sy.grid(row=0,column=1,sticky="ns"); sx.grid(row=1,column=0,sticky="ew")
    holder.rowconfigure(0,weight=1); holder.columnconfigure(0,weight=1)
    return holder,tree


def table_rows(tree, items):
    tree.delete(*tree.get_children())
    for x in items:
        values=(x["ticker"],display_name(x),f'{x["exchange_name"]} ({x["exchange"]})',
                x["market"],x["instrument_type"])
        if "currency" in tree["columns"]:
            values+= (x["currency"],)
        tree.insert("", "end", iid=x["ticker"], values=values)


def confirmation(parent, identities, start, end):
    win=tk.Toplevel(parent)
    win.title("Confirm instruments and dates")
    win.transient(parent)
    win.geometry("850x420")
    win.minsize(620,300)
    panel=ttk.Frame(win,padding=12);panel.pack(fill="both",expand=True)
    ttk.Label(panel,text=f"{len(identities)} instrument(s) · {start} — {end} (inclusive)",
              font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(0,8))
    ttk.Label(panel,text="Confirm company, ticker, exchange, type and currency before downloading.\nUnmapped exchanges use provider-observed dates; missing sessions are unverified.").pack(anchor="w")
    holder,tree=table(panel,height=8,currency=True)
    holder.pack(fill="both",expand=True,pady=8)
    table_rows(tree,identities.values())
    accepted=False
    def approve():
        nonlocal accepted
        accepted=True;win.destroy()
    buttons=ttk.Frame(panel);buttons.pack(anchor="e")
    ttk.Button(buttons,text="Cancel",command=win.destroy).pack(side="left",padx=5)
    ttk.Button(buttons,text="Confirm & build",command=approve).pack(side="left")
    win.bind("<Escape>",lambda _:win.destroy())
    win.grab_set()
    parent.wait_window(win)
    return accepted


def launch():
    root=tk.Tk()
    root.title("Dune — Yahoo Dataset Builder")
    root.geometry("880x680")
    root.minsize(660,620)
    panel=ttk.Frame(root,padding=14);panel.pack(fill="both",expand=True)
    ttk.Label(panel,text="Dataset Builder",font=("Segoe UI",18,"bold")).pack(anchor="w")
    ttk.Label(panel,text="Yahoo Finance · Daily OHLCV · Global stocks and ETFs").pack(anchor="w",pady=(0,5))
    accepted=tk.BooleanVar()
    ttk.Checkbutton(panel,text="I have applicable permission to retrieve these data.",
                    variable=accepted).pack(anchor="w",pady=(0,4))
    ttk.Label(panel,text=NOTICE,wraplength=630,justify="left").pack(anchor="w",pady=(0,5))
    searchrow=ttk.Frame(panel);searchrow.pack(fill="x",pady=(2,2))
    ttk.Label(searchrow,text="Company name or ticker").pack(side="left")
    query=tk.StringVar()
    query_entry=ttk.Entry(searchrow,textvariable=query);query_entry.pack(side="left",fill="x",expand=True,padx=6)
    search=ttk.Button(searchrow,text="Search");search.pack(side="left")
    holder,tree=table(panel,height=5);holder.pack(fill="both",expand=True,pady=(2,3))
    add=ttk.Button(panel,text="Add selected tickers");add.pack(anchor="e")
    ttk.Label(panel,text="Selected tickers (or type directly, e.g. AAPL, 005930.KS, VOD.L, 0700.HK)").pack(anchor="w",pady=(4,2))
    symbols=tk.Text(panel,height=3,wrap="word",font=("Consolas",10))
    symbols.pack(fill="x",pady=(0,5))
    dates=ttk.Frame(panel);dates.pack(fill="x")
    first=tk.StringVar(value="2010-01-01")
    last=tk.StringVar(value=(dt.datetime.now(dt.UTC).date()-dt.timedelta(days=1)).isoformat())
    for col,(label,var,side,other) in enumerate((("Start (inclusive)",first,"start",last),("End (inclusive)",last,"end",first))):
        dates.columnconfigure(col,weight=1)
        box=ttk.Frame(dates,padding=(0,0,10,0));box.grid(row=0,column=col,sticky="ew")
        ttk.Label(box,text=label).pack(anchor="w")
        inner=ttk.Frame(box);inner.pack(fill="x",pady=(2,0))
        ttk.Entry(inner,textvariable=var,width=13).pack(side="left",fill="x",expand=True)
        ttk.Button(inner,text="Calendar",command=lambda v=var,s=side,o=other:choose_date(root,v,s,o)).pack(side="left",padx=(4,0))
    status=tk.StringVar(value="Search by English company name or enter exact tickers. At least 62 valid bars per ticker; markets without a reference calendar use observed sessions.")
    ttk.Label(panel,textvariable=status,wraplength=630,justify="left").pack(anchor="w",pady=(6,3))
    bar=ttk.Progressbar(panel,mode="indeterminate");bar.pack(fill="x")
    buttons=ttk.Frame(panel);buttons.pack(fill="x",pady=(5,0))
    events=queue.Queue()
    result=None
    running=False
    request=None

    def busy(value):
        nonlocal running
        running=value
        for w in (search,add,build):
            w.configure(state="disabled" if value else "normal")
        if value: bar.start(12)
        else: bar.stop()

    def worker(kind, action):
        busy(True)
        def run():
            try: events.put((kind,action()))
            except Exception as exc:
                events.put(("error",str(exc) if isinstance(exc,ValueError) else type(exc).__name__))
        threading.Thread(target=run,daemon=True).start()

    def permission():
        if not accepted.get():
            messagebox.showerror("Permission required","Confirm provider permission first.",parent=root)
            return False
        return True

    def do_search():
        if running or not permission(): return
        q=query.get()
        tree.delete(*tree.get_children())
        status.set("Searching Yahoo Finance…")
        worker("search",lambda:search_tickers(q,authorized=True))

    def do_add():
        if running: return
        chosen=tree.selection()
        if not chosen:
            status.set("Select one or more search results first.")
            return
        try:
            value=append_tickers(symbols.get("1.0","end"),chosen)
        except ValueError as exc:
            messagebox.showerror("Cannot add",str(exc),parent=root);return
        symbols.delete("1.0","end");symbols.insert("1.0",value)
        status.set(f"{len(parse_tickers(value))} ticker(s) selected. Review before building.")

    def start():
        nonlocal request,result
        if running or not permission(): return
        text,a,b=symbols.get("1.0","end").strip(),first.get(),last.get()
        try:
            text,a,b=selection_request(text,a,b)
        except ValueError as exc:
            messagebox.showerror("Cannot start",str(exc),parent=root);return
        request=(text,a,b)
        result=None
        open_folder.configure(state="disabled");open_dune.configure(state="disabled")
        status.set("Confirming instrument identities…")
        worker("preview",lambda:preview_tickers(text,authorized=True,progress=lambda message:events.put(("progress",message))))

    def proceed(identities):
        text,a,b=request
        if not accepted.get():
            status.set("Permission acknowledgment was withdrawn. No dataset created.");return
        try:
            current=selection_request(symbols.get("1.0","end"),first.get(),last.get())
        except ValueError:
            current=None
        if current!=request:
            status.set("Selection changed during confirmation. Please confirm again.");return
        if not confirmation(root,identities,a,b):
            status.set("Confirmation cancelled. No dataset created.");return
        # Modal prevents editing during approval. Freeze the confirmed tickers, dates and identities.
        status.set("Building dataset…")
        worker("done",lambda:build_dataset(text,a,b,default_root(),authorized=True,confirmed=identities,
                                             progress=lambda message:events.put(("progress",message))))

    def poll():
        nonlocal result
        try:
            while True:
                kind,value=events.get_nowait()
                if kind=="progress":
                    status.set(value);continue
                busy(False)
                if kind=="search":
                    table_rows(tree,value)
                    status.set(f"{len(value)} eligible result(s). Select and add tickers." if value else
                               "No eligible results. Try an English company name or exact ticker; local-language search may be incomplete.")
                elif kind=="preview":
                    proceed(value)
                elif kind=="done":
                    result=value
                    report=json.loads((value.parent/"coverage.report.json").read_text(encoding="utf8"))
                    common=report["common_range_after_warmup"]["maximum_combined_period"]
                    excluded=sum(a["excluded_returned_rows"] for a in report["assets"].values())
                    status.set(f"Dataset ready: {len(report['assets'])} tickers · common period {common} steps · {excluded} excluded rows. "
                               "Check coverage.report.json, then Import in Dune.")
                    open_folder.configure(state="normal");open_dune.configure(state="normal")
                else: status.set(f"Request failed: {value}")
        except queue.Empty:
            pass
        root.after(100,poll)

    def open_result():
        if result: os.startfile(str(result.parent))
    def open_app():
        os.startfile(str(Path(__file__).resolve().with_name("index.html")))
    def close():
        if not running or messagebox.askyesno("Cancel request?","Close while a request is running? An incomplete report may remain.",parent=root):
            root.destroy()

    build=ttk.Button(buttons,text="Review & build",command=start);build.pack(side="left")
    open_folder=ttk.Button(buttons,text="Open Folder",command=open_result,state="disabled");open_folder.pack(side="left",padx=6)
    open_dune=ttk.Button(buttons,text="Open Dune",command=open_app,state="disabled");open_dune.pack(side="left")
    search.configure(command=do_search);add.configure(command=do_add)
    query_entry.bind("<Return>",lambda _:do_search())
    tree.bind("<Double-1>",lambda _:do_add())
    root.protocol("WM_DELETE_WINDOW",close)
    root.after(100,poll)
    root.mainloop()
