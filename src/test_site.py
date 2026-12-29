"""Click through all five versions at phone size. python src/test_site.py [base-url]"""
import sys, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; S=R/"raw/shots"; S.mkdir(exist_ok=True)
base=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8791/"
srv=None if len(sys.argv)>1 else subprocess.Popen([sys.executable,"-m","http.server","8791","-b","127.0.0.1","-d",str(R)],stderr=subprocess.DEVNULL)
time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); errs=[]
    def enter(g):
        if g.locator("#go").is_visible(): g.click("#go"); g.wait_for_timeout(500)
    def page(url,**k):
        c=b.new_context(viewport={"width":390,"height":780},device_scale_factor=2,has_touch=True,is_mobile=True,**k); g=c.new_page()
        g.on("pageerror",lambda e:errs.append((url,str(e)))); g.on("response",lambda r:r.status>=400 and "favicon" not in r.url and errs.append((r.url,r.status)))
        g.goto(base+url); g.wait_for_load_state("networkidle"); enter(g); return g
    cnt=lambda g:g.inner_text("#count")
    g=page("?d=1&v=1"); g.screenshot(path=S/"v1.png"); [(g.evaluate("m.scrollBy({left:-m.clientWidth,behavior:'instant'})"),g.wait_for_timeout(250)) for _ in range(3)]; print("v1",cnt(g)); assert "4 من 15" in cnt(g)
    g.reload(); g.wait_for_timeout(600); enter(g); assert "4 من 15" in cnt(g),"resume"; g.click("#mode"); g.wait_for_timeout(400); g.screenshot(path=S/"v1b.png")
    g=page("?d=1")
    for _ in range(2): g.tap("#next"); g.wait_for_timeout(900)
    g.tap("#prev"); g.wait_for_timeout(900); assert "2 من 15" in cnt(g),cnt(g)
    g.tap("#view"); g.wait_for_timeout(600); assert "2 من 15" in cnt(g) and g.locator("main.flow").count()==1; g.tap("#next"); g.wait_for_timeout(1200); assert "3 من 15" in cnt(g),cnt(g)
    g.goto(base+"?d=2"); g.wait_for_timeout(600); enter(g); assert g.locator("main.flow").count()==1,"remembers"; g.tap("#view"); g.wait_for_timeout(500); assert g.locator("main.swipe").count()==1
    g=page("?d=1&v=2"); g.evaluate("m.querySelector('[data-i=\"6\"]').scrollIntoView()"); g.wait_for_timeout(500); assert "7 من 15" in cnt(g); g.screenshot(path=S/"v2.png")
    g=page("?d=1&v=3"); g.wait_for_selector(".sura"); g.wait_for_timeout(400); g.evaluate("m.querySelector('[data-i=\"1\"]').scrollIntoView()"); g.wait_for_timeout(300); g.click("#size button"); g.wait_for_timeout(300); assert "2 من 15" in cnt(g); g.screenshot(path=S/"v3.png")
    g=page("?d=1&v=4"); g.screenshot(path=S/"v4.png")
    for _ in range(15): g.click(".tap[style*=left]",position={"x":40,"y":300})
    g.click(".end .big"); g.wait_for_timeout(700); assert g.locator("#fin").is_visible(); g.screenshot(path=S/"fin.png")
    g=page("?d=1&v=5"); g.screenshot(path=S/"v5.png")
    for k in range(5):
        g.click(f'[data-k="{k}"]'); g.wait_for_timeout(250); assert g.locator(".pg").count()==3
        g.click(".end .big")
        if k==1: g.screenshot(path=S/"v5b.png")
    assert g.locator("#fin").is_visible() and "15 صفحة" in g.inner_text("#fin p")
    g=page("?d=40&v=1"); assert g.locator(".pg").count()==19 and "604" in g.locator(".pg .num").last.inner_text()
    g=page("?v=99"); assert g.locator(".pray").count()==5
    g=page("?d=1"); g.wait_for_selector("[data-offline=ready]",timeout=60000); g.context.set_offline(True); n=len(errs)
    g.goto(base+"?d=2"); g.wait_for_timeout(800); assert g.locator(".pg").count()==15 and g.evaluate("m.querySelector('img').naturalWidth")==1260,"offline"; g.screenshot(path=S/"offline.png"); del errs[n:]
    g=page("pick.html"); g.screenshot(path=S/"pick.png")
    o=b.new_page(viewport={"width":1200,"height":630}); o.goto((R/"src/og.html").as_uri()); o.wait_for_load_state("networkidle"); o.screenshot(path=R/"og.png")
    assert not errs,errs; print("all ok")
finally:
  if srv: srv.kill()
