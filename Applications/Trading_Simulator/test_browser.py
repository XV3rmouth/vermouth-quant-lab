"""Synthetic offline smoke test. Run from the simulator folder."""

import json
import os
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright


def fixture(version):
    data = json.loads(subprocess.check_output(["node", "test.js", "fixture", "4500"]))
    data["version"] = version * 64
    return {
        "name": "test.json",
        "mimeType": "application/json",
        "buffer": json.dumps(data).encode(),
    }


with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROMIUM_EXECUTABLE"), args=["--no-sandbox"]
    )
    p = browser.new_page(viewport={"width": 1366, "height": 768}, offline=True)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda m: print(m.text[:250]) if m.type == "error" else None)
    p.set_default_timeout(4000)

    def local(route):
        name = route.request.url.split("/")[-1]
        path = Path("vendor" if name == "html-to-image.js" else ".") / name
        route.fulfill(path=path) if path.is_file() else route.abort()

    p.route("http://localhost:3000/**", local)
    p.goto("http://localhost:3000/index.html")
    p.wait_for_function("!!db")
    p.set_input_files("#file", fixture("a"))
    p.click("#newNow")
    p.select_option("#type", "Portfolio")
    p.fill("#day", "2020-01-02")
    p.click("#go")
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
    p.click("#start")
    p.select_option("#type", "Individual")
    p.check("#mask")
    p.check("#blind")
    p.click("#go")
    assert p.locator("#today").inner_text() == "#0"
    assert p.locator("article b").inner_text() == "Asset 1"
    p.click("#start")
    p.click("#go")
    assert p.locator("#buy").is_hidden()
    p.select_option("#tf", "M")
    p.fill("#jump", "2010-01-08")
    p.locator("#jump").blur()
    assert p.evaluate("s.day") == "2010-01-08"
    assert not errors, errors
    browser.close()
    print("Offline browser passed")
