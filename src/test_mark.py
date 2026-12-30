"""Saved mark, resume after reopening, and day / night under a phone's forced dark mode. python src/test_mark.py <base-url>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
S=Path(__file__).resolve().parents[1]/"raw/shots"; base=sys.argv[1]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    c=b.new_context(viewport={"width":360,"height":700},is_mobile=True,has_touch=True,timezone_id="Asia/Jerusalem"); g=c.new_page(); g.on("pageerror",lambda e:errs.append(str(e)))
    def open_(t): g.clock.set_fixed_time(t); g.goto(base); g.wait_for_timeout(800)
    cnt=lambda:g.inner_text("#count")
    def nxt(n):
        for _ in range(n): g.tap("#next"); g.wait_for_timeout(700)
    open_("2026-12-30T05:00:00Z"); g.tap("#go"); g.wait_for_timeout(600); nxt(5); assert "صفحة 6" in cnt()
    for v in ((360,560),(700,360),(360,780)): g.set_viewport_size({"width":v[0],"height":v[1]}); g.wait_for_timeout(600); assert "صفحة 6" in cnt(),("turning lost the page",v,cnt())
    open_("2026-12-30T09:00:00Z"); assert "صفحة 6" in g.inner_text("#go"); g.tap("#go"); g.wait_for_timeout(600); assert "صفحة 6" in cnt()
    g.tap("#save"); assert "صفحة 6" in g.inner_text("#toast"); g.wait_for_timeout(200); g.screenshot(path=S/"mark.png"); assert not g.locator("#tomark").is_visible(); nxt(3)
    # the go-to-mark button: other page, scroll view, large text, other day, hidden with the bars; the mark can still be moved
    assert "صفحة 6" in g.inner_text("#tomark"); g.screenshot(path=S/"tomark.png"); r=g.evaluate("[m.querySelector('[data-i=\"8\"] img').getBoundingClientRect().bottom,m.getBoundingClientRect().bottom]"); assert r[0]<=r[1]+1,("page cut",r)
    def back(): g.tap("#tomark"); g.wait_for_timeout(900); assert "صفحة 6" in cnt(),cnt(); assert not g.locator("#tomark").is_visible() and g.locator("#save.on").count()==1
    back(); nxt(2); g.tap("#view"); g.wait_for_timeout(600); back(); g.tap("#view"); g.wait_for_timeout(500); nxt(1); g.tap("#plus"); g.wait_for_timeout(900); back(); g.tap("#page"); g.wait_for_timeout(500)
    g.evaluate("setDay(3)"); g.wait_for_timeout(600); back(); nxt(1); g.touchscreen.tap(180,300); g.wait_for_timeout(300); assert not g.locator("#tomark").is_visible(); g.touchscreen.tap(180,300); g.wait_for_timeout(300)
    g.tap("#save"); assert not g.locator("#tomark").is_visible(); g.tap("#prev"); g.wait_for_timeout(700); assert "صفحة 7" in g.inner_text("#tomark"); g.tap("#save"); assert "صفحة 6" in g.inner_text("#toast"); nxt(3)
    open_("2026-12-31T05:00:00Z"); g.screenshot(path=S/"mark2.png"); assert "علامتك، صفحة 6" in g.inner_text("#go") and "ورد اليوم" in g.inner_text("#now")
    g.tap("#go"); g.wait_for_timeout(700); assert "صفحة 6" in cnt() and g.locator("#save.on").count()==1
    open_("2026-12-31T06:00:00Z"); g.tap("#now"); g.wait_for_timeout(600); assert "صفحة 16" in cnt()
    g.evaluate("setDay(1);finish()"); open_("2026-12-31T07:00:00Z"); assert "علامتك" not in g.inner_text("#go")
    assert not errs,errs
    g.tap("#go"); g.wait_for_timeout(500)
    for w in (320,360): 
        g.set_viewport_size({"width":w,"height":640}); g.wait_for_timeout(500)
        assert g.evaluate("[...document.querySelectorAll('#nav button')].every(e=>e.scrollWidth<=e.clientWidth+1)"),("button text cut",w)
        g.evaluate("setDay(todayN())"); q=g.evaluate("[...document.querySelectorAll('header>*')].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect()).map(r=>[r.left,r.right]).sort((a,b)=>a[0]-b[0])"); assert q[0][0]>=0 and q[-1][1]<=w and all(a[1]<=b[0] for a,b in zip(q,q[1:])),("header crowded",w,q); assert g.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.querySelector('#pdf'))"),("pdf text cut",w); g.wait_for_timeout(300); g.screenshot(path=S/f"head{w}.png")
    with g.expect_download() as dl: g.tap("#pdf")
    assert dl.value.suggested_filename.startswith("khatma-day-")
    b.close()
    # forced dark, also as a browser that ignores the page's own colour-scheme declaration
    for ignore in ("","color-scheme:only light","color-scheme"):  # nothing ignored / only the light declaration (Samsung) / all of them
        b=p.chromium.launch(channel="chrome",args=["--blink-settings=forceDarkModeEnabled=true"]); c=b.new_context(viewport={"width":360,"height":700},is_mobile=True,has_touch=True,color_scheme="dark",service_workers="block"); g=c.new_page()
        if ignore: g.route(lambda u:u.rstrip("/")==base.rstrip("/"),lambda r:(lambda x:r.fulfill(response=x,body=x.text().replace(ignore,"x-scheme").replace('content="light dark"','content="normal"')))(r.fetch()))
        g.goto(base); g.wait_for_timeout(800); g.tap("#go"); g.wait_for_timeout(1200); mean=[]; bars=[]
        for k in range(2):
            f=S/f"force{len(ignore)}{k}.png"; g.screenshot(path=f); h=Image.open(f).convert("L").crop((20,120,340,500)); lo,hi=h.getextrema(); assert hi-lo>200,("unreadable",ignore,k,lo,hi)
            w=Image.open(f).convert('L'); edge=[w.getpixel(q) for q in ((180,4),(20,100),(180,640))]; bars.append(edge); mean.append(sum(h.getdata())/(320*380)); g.tap("#mode"); g.wait_for_timeout(400)
        print("ignore scheme",ignore,"brightness",[round(x) for x in mean]); day,dark=(0,1) if mean[0]>mean[1] else (1,0); assert mean[day]-mean[dark]>100 and min(bars[day])>200 and max(bars[dark])<60,("bars or page margin wrong",ignore,bars)
        b.close()
print("mark ok")
