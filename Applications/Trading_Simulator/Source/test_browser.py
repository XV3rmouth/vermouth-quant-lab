"""Synthetic offline smoke test. Run from Project_Dune."""

import json
import os
import subprocess
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import sync_playwright


def fixture(version):
    data = json.loads(subprocess.check_output(["node", "test.js", "fixture", "4500"]))
    data["version"] = version * 64
    return {
        "name": "test.dune",
        "mimeType": "application/json",
        "buffer": json.dumps(data).encode(),
    }


with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROMIUM", "/usr/bin/chromium"), args=["--no-sandbox"]
    )
    p = browser.new_page(viewport={"width": 1366, "height": 768}, offline=True)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda m: print(m.text[:250]) if m.type == "error" else None)
    p.set_default_timeout(4000)

    def local(route):
        name = route.request.url.split("/")[-1]
        if name == "index.html" and os.getenv("PORTABLE"):
            with ZipFile(Path(__file__).resolve().parent.parent / "Dune-Windows.zip") as package:
                route.fulfill(
                    body=package.read("Dune/index.html"), content_type="text/html"
                )
            return
        path = Path("vendor" if name == "html-to-image.js" else ".") / name
        route.fulfill(path=path) if path.is_file() else route.abort()

    p.route("http://localhost:3000/**", local)
    def open_session(day, mode, count=None, **options):
        p.evaluate(
            """async([day,mode,options])=>{const d=await io('data','get',latest);
              const ids=(mode=='Portfolio'?d.assets:d.assets.slice(0,1)).map(a=>a.id);
              modal.close();
              loadSession(buildSession(d,{ids,start:day,capital:10000000,mode,
                blind:false,mask:false,virtual:false,...options}),d)}""",
            [day, mode, options],
        )

    p.goto("http://localhost:3000/index.html")
    p.wait_for_function("!!db")
    p.set_input_files("#file", fixture("a"))
    p.click("#newNow")
    p.wait_for_selector("#go")
    open_session("2020-01-02", "Portfolio")
    p.wait_for_timeout(300)
    assert p.locator("article").count() == 12
    print(
        "12 charts, 4500 bars/asset, paint ms",
        p.evaluate("""()=>{
      let times=[]
      for(let i=0;i<25;i++){let t=performance.now();charts.forEach(c=>c.paint());times.push(performance.now()-t)}
      return times.sort((a,b)=>a-b)[12]}"""),
    )
    p.click("#focus")
    p.click('[data-tool="Trend"]')
    box = p.locator("article canvas").first.bounding_box()
    x, y = box["x"] + 120, box["y"] + 90
    p.mouse.move(x, y)
    p.mouse.down()
    p.mouse.move(x + 300, y + 95, steps=6)
    p.mouse.up()
    anchor = p.evaluate("JSON.stringify(s.lines)")
    assert "Trend" in anchor
    p.mouse.wheel(0, -100)
    p.wait_for_timeout(150)
    assert p.evaluate("views[active.id].count<120")
    p.click("#undo")
    assert p.evaluate("JSON.stringify(s.lines)") == "{}"
    p.click("#redo")
    p.click("#buy")
    p.fill("#amount", "2")
    p.keyboard.press("ArrowRight")
    p.keyboard.press("b")
    assert p.evaluate("s.day") == "2020-01-02"
    p.click("#submit")
    p.click("#five")
    assert p.evaluate("s.day") == "2020-01-03"
    assert p.evaluate("held(s,active.id)") == 2
    assert p.evaluate("JSON.stringify(s.lines)") == anchor
    p.click("#review")
    with p.expect_download() as download:
        p.click("#csv")
    assert "Filled" in download.value.path().read_text()
    p.click("#close")
    assert p.evaluate("async()=> (await htmlToImage.toBlob(document.body)).size") > 1000
    p.set_input_files("#file", fixture("b"))
    p.wait_for_selector("#toast:text('Imported for new sessions')")
    p.reload()
    p.wait_for_function("!!db")
    p.click("#sessions")
    p.click("#resume0")
    p.wait_for_selector("article")
    assert p.evaluate("s.version") == "a" * 64
    assert p.evaluate("JSON.stringify(s.lines)") == anchor
    assert p.evaluate("held(s,active.id)") == 2
    p.click("#review")
    p.click("#at1")
    assert p.evaluate("!!s.review") and p.locator("#next").is_hidden()
    p.click("#explore")
    p.click("#go")
    p.wait_for_selector("#mode:has-text('Chart Explorer')")
    assert p.locator("#buy").is_hidden() and p.locator("article").count() == 12
    p.select_option("#tf", "M")
    p.fill("#jump", "2010-01-08")
    p.locator("#jump").blur()
    assert p.evaluate("s.day") == "2010-01-08"

    def shot(name):
        if os.getenv("SHOTS"):
            p.screenshot(path=str(Path(os.environ["SHOTS"]) / (name + ".png")))

    def trade(button, shares):
        p.click(button)
        p.select_option("#kind", "Current Close")
        p.fill("#amount", str(shares))
        p.click("#submit")

    p.evaluate("cfg.count = 30")
    open_session("2020-01-02", "Individual")
    p.select_option("#tf", "D")
    assert p.input_value("#bars") == "30"
    assert p.evaluate("views[active.id].count") == 30
    p.fill("#bars", "25")
    p.press("#bars", "Enter")
    assert p.evaluate("[cfg.count, views[active.id].count]") == [25, 25]
    p.fill("#bars", "3")
    p.press("#bars", "Enter")
    assert p.input_value("#bars") == "25"
    p.locator("#bars").blur()
    p.locator("article canvas").hover()
    p.mouse.wheel(0, 100)
    p.wait_for_timeout(150)
    assert p.input_value("#bars") == str(p.evaluate("views[active.id].count"))
    trade("#buy", 3)
    p.click("#five")
    p.click("#twenty")
    trade("#sell", 1)
    p.click("#five")
    trade("#sell", 2)
    p.click("#five")
    trade("#buy", 1)
    p.click("#twenty")
    shot("main")
    before = p.evaluate("JSON.stringify([s.day, s.cash, s.log.length, s.curve])")
    p.click("#review")
    text = p.locator("#modal").inner_text()
    assert "Completed cycles\t1\t1" in text and "Open at end · excluded\t1\t1" in text, text
    assert "Buy & Hold" not in p.locator("#curveNote").inner_text()
    p.check("#hold")
    note = p.locator("#curveNote").inner_text()
    assert "Buy & Hold" in note and "1 of 1 bought" in note, note
    p.locator("#curveNote").scroll_into_view_if_needed()
    shot("review")
    p.click("#replayTrades")
    assert p.locator("#tradeInfo").inner_text().startswith("1 / 4")
    assert p.locator("#next").is_hidden() and p.locator("#buy").is_hidden()
    assert p.locator("#prevTrade").is_disabled()
    p.keyboard.press("ArrowRight")
    p.click("#nextTrade")
    assert p.locator("#tradeInfo").inner_text().startswith("3 / 4")
    assert "P/L" in p.locator("#tradeInfo").inner_text()
    assert p.evaluate("s.day") == json.loads(before)[0]
    shot("replay")
    p.click("#exitReplay")
    assert p.evaluate("!s.review") and p.locator("#replay").is_hidden()
    assert p.evaluate("JSON.stringify([s.day, s.cash, s.log.length, s.curve])") == before
    assert p.locator("#next").is_visible()
    def setup():
        p.click("#start")

    setup()
    assert p.input_value("#capital") == "10000"
    assert p.is_checked("#blind") and p.is_checked("#mask") and p.is_checked("#random")
    assert p.is_disabled("#random") and p.locator("#single").is_hidden()
    assert p.locator("#countBox").is_hidden() and p.input_value("#preset") == "Custom"
    assert p.input_value("#candles") == "25" and p.locator("#candles").is_visible()
    p.fill("#period", "0")
    p.click("#go")
    assert "whole number" in p.locator("#error").inner_text()
    p.fill("#period", "100000")
    p.click("#go")
    assert "No common window" in p.locator("#error").inner_text()
    p.fill("#period", "300")
    p.click("#go")
    p.wait_for_selector("article")
    assert p.evaluate("s.period===300 && days.indexOf(s.end)-days.indexOf(s.start)===300")
    setup()
    p.fill("#period", "60")
    p.uncheck("#blind")
    p.uncheck("#random")
    assert p.locator("#single").is_visible()
    p.select_option("#type", "Portfolio")
    assert p.locator("#multi").is_visible() and p.locator("#single").is_hidden()
    p.click("#go")
    assert "at least 2" in p.locator("#error").inner_text()
    p.check("#blind")
    assert p.locator("#countBox").is_visible() and p.locator("#multi").is_hidden()
    p.fill("#count", "3")
    p.fill("#period", "20")
    p.select_option("#preset", "40")
    assert p.locator("#candles").is_hidden() and p.input_value("#candles") == "40"
    shot("setup")
    p.click("#go")
    p.wait_for_selector("article")
    assert p.locator("article").count() == 3
    assert p.locator("article b").all_inner_texts() == ["Asset 1", "Asset 2", "Asset 3"]
    assert p.locator("#today").inner_text() == "D+0 · 0/20"
    assert p.input_value("#bars") == "40"
    assert p.evaluate("assets.every(a=>lastBar(a,s.start).c===100 && s.virtual[a.id].k>0)")
    assert p.evaluate("currency()") == "P"
    assert p.evaluate("assets.every(a=>a.bars.filter(b=>b.d<s.start).length>=60)")
    assert "KRW" not in p.locator("#grid").inner_text() + p.locator("footer").inner_text()
    cards = p.locator("article button").all_inner_texts()
    assert "Buy" in cards and "Sell" in cards and "+1" not in cards and "−1" not in cards
    p.locator("article").first.get_by_role("button", name="Buy").click()
    state = p.evaluate("JSON.stringify([s.cash, s.positions, s.orders, s.log])")
    for invalid in ["-1", "1.5", "0.5", "1e3", "x", "0", "1,00", "9007199254740992"]:
        p.fill("#amount", invalid)
        assert p.input_value("#amount") == invalid
        p.click("#submit")
        assert "positive whole number" in p.locator("#error").inner_text()
        assert p.evaluate("JSON.stringify([s.cash, s.positions, s.orders, s.log])") == state
    p.fill("#amount", "3")
    p.check("#max")
    assert p.is_disabled("#amount") and int(p.input_value("#amount")) == 99
    p.uncheck("#max")
    assert p.input_value("#amount") == "3"
    p.check("#max")
    shot("ticket")
    p.select_option("#kind", "Current Close")
    p.click("#submit")
    assert p.evaluate("held(s,assets[0].id)") == 99 and p.evaluate("s.cash>=0")
    old_benchmark = p.evaluate("JSON.stringify(buyHold(s,assets).curve)")
    p.click("#options")
    assert all(p.locator("#" + m + "3").is_disabled() for m in ["KR", "US", "JP"])
    p.fill("#KR0", "100")
    p.fill("#US0", "100")
    p.fill("#JP0", "100")
    p.click("#apply")
    assert p.evaluate("JSON.stringify(buyHold(s,assets).curve)") == old_benchmark
    p.locator("article").first.get_by_role("button", name="Sell").click()
    p.check("#max")
    assert p.input_value("#amount") == "99"
    p.select_option("#kind", "Current Close")
    p.click("#submit")
    assert p.evaluate("held(s,assets[0].id)") == 0
    trade("#buy", 10)
    p.click("#review")
    assert "Test" not in p.locator("#modal").inner_text()
    p.click("#close")
    p.click("#five")
    key = p.evaluate("s.id.slice(0, 5)")
    p.reload()
    p.wait_for_function("!!db")
    p.click("#sessions")
    p.locator("#modal .row", has_text=key).locator("button").click()
    p.wait_for_selector("article")
    assert p.evaluate("lastBar(assets[0],s.start).c") == 100
    shot("hidden")
    for _ in range(3):
        if not p.evaluate("!!s.ended"):
            p.click("#twenty")
            p.wait_for_timeout(100)
    assert p.evaluate("s.ended && s.day===s.end && progress()===20")
    text = p.locator("#modal").inner_text()
    assert "20 trading days" in text and "Test " in text and p.evaluate("s.start") in text, text[:300]
    shot("ended")
    p.click("#close")
    assert "Test" in p.locator("article b").first.inner_text()
    assert p.locator("#next").is_hidden()
    assert not errors, errors
    browser.close()
    print("Offline browser passed")
