"""Exercise the actual bundle with an independent temporary browser profile."""

import json
import os
import platform
import tempfile

from playwright.sync_api import sync_playwright


def check(html, snapshot, *, fixture=False, limited=False):
    if not fixture and os.name != "nt":
        raise RuntimeError("Desktop verification needs Windows")
    evidence = {
        "platform": platform.platform(),
        "dataset": json.loads(snapshot.read_text(encoding="utf8"))["version"],
        "profile": "PRICE_ONLY" if limited else "FULL",
        "source": "synthetic" if fixture else "local input, provenance requires review",
        "passed": [],
        "status": "INCOMPLETE",
    }
    log = snapshot.parent / "browser.report.json"

    def record(name):
        evidence["passed"].append(name)
        log.write_text(json.dumps(evidence, indent=2), encoding="utf8")

    def require(ok, step):
        if not ok:
            raise ValueError(step)
        record(step)

    with tempfile.TemporaryDirectory() as profile, sync_playwright() as pw:

        def launch():
            args = (
                {"executable_path": os.getenv("CHROMIUM", "/usr/bin/chromium")}
                if fixture
                else {"channel": "msedge"}
            )
            # Do not pass database credentials to the validation browser.
            ctx = pw.chromium.launch_persistent_context(
                profile,
                offline=True,
                viewport={"width": 1366, "height": 768},
                env={
                    k: v
                    for k, v in os.environ.items()
                    if not any(x in k.upper() for x in ("PASSWORD", "_TOKEN", "_SECRET", "_KEY", "_DB_"))
                },
                **args,
            )
            page = ctx.pages[0]
            page.set_default_timeout(15000)
            if fixture:
                page.route(
                    "http://localhost:3000/index.html",
                    lambda r: r.fulfill(path=html, content_type="text/html"),
                )
            page.goto("http://localhost:3000/index.html" if fixture else html.as_uri())
            page.evaluate(
                "async()=>{if (!db) await new Promise((ok,fail)=>{req.addEventListener('success',ok,{once:true});req.addEventListener('error',fail,{once:true})})}"
            )
            evidence["browser"] = page.evaluate("navigator.userAgent")
            return ctx, page

        ctx, p = launch()
        record("offline launch")
        p.set_input_files("#file", snapshot)
        p.click("#newNow")
        p.wait_for_selector("#type")
        if limited:
            require(p.locator("#type option").count() == 2, "individual and portfolio")
            p.uncheck("#blind")
            p.uncheck("#random")
            p.fill("#period", "20")
            p.click("#go")
            p.wait_for_selector("article")
            require(
                p.evaluate("s.version") == evidence["dataset"],
                "practice snapshot loaded",
            )
            tested = p.evaluate("""()=>data.assets.map(a=>{
              const demo=session([a],a.bars[0].d,1e12,data.version)
              demo.localCurrency=({KR:'KRW',US:'USD',JP:'JPY'})[a.market]
              const order={id:a.id,amount:1,method:'Quantity',side:'Buy',kind:'Next Open',tif:'DAY'}
              place(demo,[a],order)
              advance(demo,[a],a.bars[1].d)
              const x=a.bars[1].o
              if(held(demo,a.id)!==1 ||demo.log.at(-1).price!==x ||
                 Math.abs(demo.cash-(1e12-x*(1+(a.market==='KR'?1.5:10)/10000)))>0.01)
                throw Error('Native price accounting')
              return a.id
            })""")
            evidence["instruments"] = tested
            record("local currency next-open simulation")
            p.click("#buy")
            p.click("#submit")
            p.click("#next")
            require(p.evaluate("held(s,active.id)===1"), "practice buy")
            sid = p.evaluate("async()=> (await io('sessions','get',s.id)).id")
            ctx.close()
            ctx, p = launch()
            p.click("#sessions")
            p.click("#resume0")
            p.wait_for_selector("article")
            require(
                p.evaluate("held(s,active.id)===1 && s.id") == sid,
                "restart and holdings",
            )
            ctx.close()
            evidence["status"] = (
                "SYNTHETIC_PASS" if fixture else "WINDOWS_PRICE_ONLY_SMOKE_PASS"
            )
            record("completed")
            return
        p.click("#close")
        candidate = p.evaluate("""async()=>{
          const d=await io('data','get',latest), all=dates(d.assets);
          return all[Math.min(120,Math.floor(all.length/2),all.length-2)]
        }""")
        p.evaluate(
            """async day=>{const d=await io('data','get',latest);
              loadSession(buildSession(d,{ids:d.assets.map(a=>a.id),start:day,capital:100000000,
                mode:'Portfolio',blind:false,mask:false,virtual:false}),d)}""",
            candidate,
        )
        p.wait_for_selector("article")
        require(
            p.evaluate("s.initial===100000000 && charts.length===12 && s.version")
            == snapshot.stem,
            "portfolio and dataset version",
        )
        p.wait_for_timeout(250)
        require(
            p.evaluate("charts.every(c=>c.el.querySelector('canvas').width>0)"),
            "twelve canvases",
        )
        # Run assertions on the imported bars without changing the saved session.
        diagnostics = p.evaluate("""() => assets.map(a=>{
          const rows=a.bars;
          const i=rows.findIndex((b,i)=>b.d>='2010-01-01' && i>0 && i<rows.length-1 &&
              !b.blocked && b.v>=3 && !rows[i+1].blocked && rows[i+1].v>=2 && rows[i+1].split===1)
          if(i<0)throw Error('No testable adjacent sessions for '+a.id)
          const b=rows[i], next=rows[i+1], list=[a]
          for (const tf of ['D','W','M']){
            const bars=history(a,b.d,tf), tail=bars.at(-1)
            const part=rows.slice(0,i+1).filter(x=>period(x.d,tf)===period(b.d,tf))
            if(tail.d!==b.d||tail.c!==b.c||tail.o!==part[0].o||
               tail.v!==sum(part.map(x=>x.v))||tail.h!==Math.max(...part.map(x=>x.h))||
               tail.l!==Math.min(...part.map(x=>x.l)))throw Error('Aggregation '+a.id)
          }
          const run=()=>{
            const demo=session(list,b.d,1e12,s.version)
            const order={id:a.id,method:'Quantity',amount:3,kind:'Current Close',side:'Buy',tif:'DAY'}
            place(demo,list,order)
            place(demo,list,{...order,amount:1,kind:'Next Open',side:'Sell'})
            advance(demo,list,next.d)
            const sale=demo.log.at(-1),entry=demo.log[1]
            const commission=a.market==='KR'?1.5:20
            const tax=next.tax??(a.market==='KR'?20:0)
            const cost=3*b.c*b.fx*(1+commission/10000)
            const net=next.o*next.fx*(1-(commission+tax)/10000)
            if(entry.price!==b.c||sale.price!==next.o||held(demo,a.id)!==2||
              Math.abs(sale.profit-(net-cost/3))>0.001||
              Math.abs(demo.cash-(1e12-cost+net+3*next.dividend*next.fx))>0.01)
              throw Error('Fill accounting '+a.id)
            return JSON.stringify(demo.log)
          }
          if(run()!==run())throw Error('Replay divergence '+a.id)
          return a.id
        })""")
        require(
            len(diagnostics) == 12,
            "aggregation, practice close, next open, partial FIFO, FX, costs and deterministic replay per asset",
        )
        require(
            p.evaluate("""() => {
          const longest = assets.map(a=>a.bars).sort((a,b)=>b.length-a.length)[0]
          const sample = longest.slice(-400)
          if(sample.length < 40) return false
          return Object.entries(parameters).length===13 && Object.entries(parameters).every(([key,args])=>{
            const cut=sample.slice(0,-1)
            const series=study(cut,key,args)
            return series.every((line,i)=>line.some(Number.isFinite) &&
              JSON.stringify(line)===JSON.stringify(study(sample,key,args)[i].slice(0,-1)))
          })
        }"""),
            "13 indicator prefixes invariant to an added bar",
        )
        # Report absent cases as zero. No historical replacements or injected prices.
        evidence["observed_cases"] = p.evaluate("""() => assets.map(a=>{
          const stats={id:a.id, split:0, distribution:0, gapUp:0, gapDown:0,
             otherMarketOnly:0, fractionalSkipped:0};
          const list=[a], rows=a.bars
          const order={id:a.id,method:"Quantity",amount:1,kind:"Current Close",side:"Buy",tif:"DAY"}
          const datesHere=new Set(rows.map(b=>b.d))
          const holiday=days.find(day=>!datesHere.has(day) && day>days[0])
          if(holiday){
            const prior=days[days.indexOf(holiday)-1], demo=session(assets,prior,1e12,s.version);
            place(demo,assets,{...order,kind:'Next Open'})
            advance(demo,assets,holiday)
            if(demo.orders.length!==1||held(demo,a.id)!==0)throw Error("Holiday "+a.id)
            stats.otherMarketOnly=1
          }
          for(let i=1;i<rows.length;i++){
            const b=rows[i], before=rows[i-1]
            if(before.d<'2010-01-01'||before.blocked||before.v<1)continue
            if(b.split!==1||b.dividend){
              const demo=session(list,before.d,1e12,s.version)
              place(demo,list,order)
              const cash=demo.cash
              if(!Number.isSafeInteger(b.split)){stats.fractionalSkipped++;continue}
              advance(demo,list,b.d)
              if(held(demo,a.id)!==b.split||Math.abs(demo.cash-cash-b.dividend*b.fx)>0.01)
                throw Error("Corporate action "+a.id)
              if(b.split!==1)stats.split++
              if(b.dividend)stats.distribution++
            }
            if(b.blocked||b.v<1||b.split!==1||b.o===before.c)continue
            const up=b.o>before.c, key=up?'gapUp':'gapDown'
            if(stats[key])continue
            const demo=session(list,before.d,1e12,s.version)
            if(up)place(demo,list,order)
            place(demo,list,{...order,kind:'Limit',side:up?'Sell':'Buy',limit:before.c})
            advance(demo,list,b.d)
            const trade=demo.log.at(-1)
            if(trade.status!=='Filled'||trade.price!==b.o)throw Error("Limit gap "+a.id)
            stats[key]++
          }
          return stats
        })""")
        record("available gap, corporate action and calendar cases (see counts)")
        p.click("#focus")
        p.click('[data-tool="Trend"]')
        box = p.locator("article canvas").bounding_box()
        x, y = box["x"] + 140, box["y"] + 90
        p.mouse.move(x, y)
        p.mouse.down()
        p.mouse.move(x + 250, y + 70, steps=5)
        p.mouse.up()
        anchor = p.evaluate("JSON.stringify(s.lines)")
        require("Trend" in anchor, "trend drawing")
        p.wait_for_timeout(120)
        p.mouse.move(x + 250, y + 70)
        p.mouse.down()
        p.mouse.move(x + 220, y + 45, steps=5)
        p.mouse.up()
        edited = p.evaluate("JSON.stringify(s.lines)")
        require(edited != anchor, "trend edit")
        p.keyboard.press("Delete")
        require(p.evaluate("s.lines[active.id].length===0"), "drawing delete")
        p.keyboard.press("Control+z")
        require(p.evaluate("JSON.stringify(s.lines)") == edited, "drawing undo")
        anchor = edited
        p.mouse.wheel(0, -120)
        p.wait_for_timeout(250)
        p.mouse.move(x + 40, y + 100)
        p.mouse.down()
        p.mouse.move(x + 130, y + 100, steps=4)
        p.mouse.up()
        require(
            p.evaluate("views[active.id].count < 120 && views[active.id].offset>0"),
            "zoom and pan",
        )
        p.keyboard.press("ArrowRight")
        require(p.evaluate("s.day!==s.start"), "keyboard advance")
        state = p.evaluate(
            "async()=>{let row=await io('sessions','get',s.id);return [row.id,row.day,row.version]}"
        )
        ctx.close()
        ctx, p = launch()
        p.click("#sessions")
        p.click("#resume0")
        p.wait_for_selector("article")
        require(
            p.evaluate("[s.id,s.day,s.version]") == state
            and p.evaluate("JSON.stringify(s.lines)") == anchor,
            "persistent browser restart and session restoration",
        )
        p.evaluate(
            """async()=>{const d=await io('data','get',latest),a=d.assets.find(x=>x.market==='KR');
              loadSession(buildSession(d,{ids:[a.id],start:dates([a])[0],capital:10000000,
                mode:'Individual',blind:false,mask:false,virtual:false}),d)}"""
        )
        require(
            p.evaluate("assets.length===1 && active.market==='KR'"), "individual market"
        )
        p.keyboard.press("b")
        p.select_option("#kind", "Limit")
        p.fill("#limit", "1")
        p.click("#submit")
        p.click("#orders")
        p.click("#edit1")
        p.fill("#amount", "2")
        p.click("#submit")
        p.click("#orders")
        p.click("#cancel2")
        p.click("#close")
        require(
            p.evaluate(
                "s.log.some(e=>e.status==='Replaced') && freeCash(s)===s.initial && !s.orders.length"
            ),
            "amend and cancel reservations",
        )
        p.click("#review")
        with p.expect_download() as download:
            p.click("#csv")
        require(
            "Cancelled" in download.value.path().read_text(encoding="utf8"),
            "CSV export",
        )
        p.click("#close")
        p.click("#explore")
        p.select_option("#market", "US")
        p.click("#go")
        p.wait_for_selector("#mode:has-text('Chart Explorer')")
        require(
            p.locator("#buy").is_hidden() and p.evaluate("active.market==='US'"),
            "explorer",
        )
        require(
            p.evaluate("async()=> (await htmlToImage.toBlob(document.body)).size>1000"),
            "PNG rendering",
        )
        ctx.close()
    evidence["status"] = "SYNTHETIC_PASS" if fixture else "WINDOWS_SMOKE_PASS"
    record("completed")
