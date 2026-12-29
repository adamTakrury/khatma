"""Click through all five versions at phone size. python src/test_site.py [base-url] [a|b]  (a: versions, b: offline and days)"""
import sys, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; S=R/"raw/shots"; S.mkdir(exist_ok=True)
base=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8791/"
part=sys.argv[2] if len(sys.argv)>2 else ""
srv=None if len(sys.argv)>1 else subprocess.Popen([sys.executable,"-m","http.server","8791","-b","127.0.0.1","-d",str(R)],stderr=subprocess.DEVNULL)
time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); errs=[]
    def enter(g):
        if g.locator("#go").is_visible(): g.click("#go"); g.wait_for_timeout(500)
    def page(url,**k):
        for old in b.contexts: old.close()  # one open page at a time, like a phone
        c=b.new_context(viewport={"width":390,"height":780},device_scale_factor=2,has_touch=True,is_mobile=True,**k); g=c.new_page()
        g.on("pageerror",lambda e:errs.append((url,str(e)))); g.on("response",lambda r:r.status>=400 and "favicon" not in r.url and errs.append((r.url,r.status)))
        g.goto(base+url); g.wait_for_load_state("networkidle"); enter(g); return g
    cnt=lambda g:g.inner_text("#count")
    if part!="b":
      g=page("?d=1&v=1"); g.screenshot(path=S/"v1.png"); [(g.evaluate("m.scrollBy({left:-m.clientWidth,behavior:'instant'})"),g.wait_for_timeout(250)) for _ in range(3)]; print("v1",cnt(g)); assert "4 من 15" in cnt(g)
      g.reload(); g.wait_for_timeout(600); enter(g); assert "4 من 15" in cnt(g),"resume"; g.click("#mode"); g.wait_for_timeout(400); g.screenshot(path=S/"v1b.png")
      g=page("?d=1")
      for _ in range(2): g.tap("#next"); g.wait_for_timeout(900)
      g.tap("#prev"); g.wait_for_timeout(900); assert "2 من 15" in cnt(g),cnt(g)
      g.tap("#view"); g.wait_for_timeout(600); assert "2 من 15" in cnt(g) and g.locator("main.flow").count()==1; g.tap("#next"); g.wait_for_timeout(1200); assert "3 من 15" in cnt(g),cnt(g)
      g.goto(base+"?d=2"); g.wait_for_timeout(600); enter(g); assert g.locator("main.flow").count()==1,"remembers"; g.tap("#view"); g.wait_for_timeout(500); assert g.locator("main.swipe").count()==1
      # completion bar and the + button, on the mushaf
      g=page("?d=1"); g.evaluate("setDay(1)")
      for _ in range(7): g.tap("#next"); g.wait_for_timeout(700)
      assert g.locator("#bar i.on").count()==8 and g.locator("#bar i").count()==15 and "8 من 15 · ضايل 7 صفحات" in g.locator(".pg .num").nth(7).inner_text(); g.screenshot(path=S/"bar.png")
      g.tap("#plus"); g.wait_for_selector("main.text .pg"); g.wait_for_timeout(700); assert "صفحة 8" in cnt(g),cnt(g); g.tap("#plus"); g.tap("#plus"); g.wait_for_timeout(400); assert "صفحة 8" in cnt(g); g.screenshot(path=S/"plus.png")
      f=lambda:g.evaluate("parseFloat(getComputedStyle(m.querySelector('.pg')).fontSize)"); assert f()==42; g.tap("#next"); g.wait_for_timeout(1500); assert "صفحة 9" in cnt(g),cnt(g)
      g.goto(base+"?d=2"); g.wait_for_timeout(900); enter(g); assert g.locator("main.text .pg").count()==15 and f()==42,"remembers size"
      g.tap("#view"); assert f()==36; g.tap("#page"); g.wait_for_timeout(600); assert g.locator("main.swipe").count()==1; g.tap("#plus"); g.wait_for_timeout(500); g.tap("#view"); g.wait_for_timeout(600); assert g.locator("main.swipe").count()==1
      g=page("?d=1&v=2"); g.evaluate("m.querySelector('[data-i=\"6\"]').scrollIntoView()"); g.wait_for_timeout(500); assert "7 من 15" in cnt(g); g.screenshot(path=S/"v2.png")
      g=page("?d=1&v=3"); g.wait_for_selector(".sura"); g.wait_for_timeout(400); g.evaluate("m.querySelector('[data-i=\"1\"]').scrollIntoView()"); g.wait_for_timeout(300); g.click("#plus"); g.wait_for_timeout(300); assert "2 من 15" in cnt(g); g.screenshot(path=S/"v3.png")
      g=page("?d=1&v=4"); g.screenshot(path=S/"v4.png")
      for _ in range(15): g.click(".tap[style*=left]",position={"x":40,"y":300})
      g.click(".end .big"); g.wait_for_timeout(700); assert g.locator("#fin").is_visible(); g.screenshot(path=S/"fin.png")
      g=page("?d=1&v=5"); g.screenshot(path=S/"v5.png")
      for k in range(5):
          g.click(f'[data-k="{k}"]'); g.wait_for_timeout(250); assert g.locator(".pg").count()==3
          g.click(".end .big")
          if k==1: g.screenshot(path=S/"v5b.png")
      assert g.locator("#fin").is_visible() and "15 صفحة" in g.inner_text("#fin p")
      g=page("?d=40&v=1"); assert g.locator(".pg").count()==19 and "604" in g.locator(".pg img").last.get_attribute("alt") and "آخر صفحة" in g.locator(".pg .num").last.inner_text()
      g=page("?v=99"); assert g.locator(".pray").count()==5
    if part!="a":
      g=page("?d=1"); g.wait_for_selector("[data-offline=ready]",timeout=60000); g.context.set_offline(True); n=len(errs)
      g.goto(base+"?d=2"); g.wait_for_timeout(800); assert g.locator(".pg").count()==15 and g.evaluate("m.querySelector('img').naturalWidth")>1000,"offline"; g.screenshot(path=S/"offline.png"); del errs[n:]
      # the one fixed link: day by date, resume, yesterday, overnight
      c=b.new_context(viewport={"width":360,"height":780},is_mobile=True,has_touch=True,timezone_id="Asia/Jerusalem"); g=c.new_page(); g.on("pageerror",lambda e:errs.append(("days",str(e))))
      at_time=lambda t:(g.clock.set_fixed_time(t),g.goto(base),g.wait_for_timeout(700))
      at_time("2026-12-29T19:00:00Z"); assert "اليوم 1 من 40" in g.inner_text("#what") and not g.locator("#yest").is_visible()
      at_time("2026-12-30T05:00:00Z"); g.tap("#go"); g.wait_for_timeout(500)
      for _ in range(4): g.tap("#next"); g.wait_for_timeout(800)
      assert "صفحة 5" in cnt(g),cnt(g)
      at_time("2026-12-31T05:00:00Z"); print(g.inner_text("#start")); assert "صفحة 16 إلى 30" in g.inner_text("#what") and "من صفحة 5" in g.inner_text("#yest"); g.screenshot(path=S/"day2.png")
      g.tap("#yest"); g.wait_for_timeout(700); assert "صفحة 5" in cnt(g) and g.locator("#back").is_visible(); g.screenshot(path=S/"yest.png")
      g.evaluate("finish()"); g.wait_for_timeout(300); g.tap("#fin .big"); g.wait_for_timeout(500); assert "صفحة 16" in cnt(g) and not g.locator("#back").is_visible() and "d=" not in g.url
      g.select_option("#day","1"); g.wait_for_timeout(500); assert "صفحة 5" in cnt(g); g.tap("#back"); g.wait_for_timeout(500); assert "صفحة 16" in cnt(g)
      g.clock.set_fixed_time("2026-12-31T22:30:00Z"); g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); g.wait_for_timeout(300); assert "اليوم 3 من 40" in g.inner_text("#what"),"after local midnight"
      at_time("2027-02-20T05:00:00Z"); assert "اليوم 40 من 40" in g.inner_text("#what")
      g=page("pick.html"); g.screenshot(path=S/"pick.png")
      o=b.new_page(viewport={"width":1200,"height":630}); o.goto((R/"src/og.html").as_uri()); o.wait_for_load_state("networkidle"); o.screenshot(path=R/"og.png")
    assert not errs,errs; print("all ok",part)
finally:
  if srv: srv.kill()
