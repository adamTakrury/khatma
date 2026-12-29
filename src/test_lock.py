"""After finishing: lock, countdown to midnight, automatic opening of the new day. python src/test_lock.py <base-url>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
S=Path(__file__).resolve().parents[1]/"raw/shots"; base=sys.argv[1]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    def new(w,h,t):
        for o in b.contexts: o.close()
        g=b.new_context(viewport={"width":w,"height":h},is_mobile=True,has_touch=True,timezone_id="Asia/Jerusalem").new_page(); g.on("pageerror",lambda e:errs.append(str(e))); g.clock.set_fixed_time(t); g.goto(base); g.wait_for_timeout(900); return g
    cd=lambda g,q:[x.strip() for x in g.locator(q+" .cd i").all_inner_texts()]
    # 20:30:15 in Israel, 3:29:45 to midnight
    g=new(360,780,"2026-12-30T18:30:15Z"); assert g.locator("#start .lock").count()==0 and not g.locator(".lock").is_visible()
    o=g.evaluate("[...document.querySelector('#day').options].map(o=>o.disabled)"); assert o==[False]+[True]*39
    g.tap("#go"); g.wait_for_timeout(400); g.evaluate("finish()"); g.wait_for_timeout(400)
    assert cd(g,"#fin")==["03","29","45"],cd(g,"#fin"); assert "أَدْوَمُهَا وَإِنْ قَلَّ" in g.inner_text("#fin"); g.screenshot(path=S/"lock.png")
    g.clock.set_fixed_time("2026-12-30T21:59:58Z"); g.wait_for_timeout(1300); assert cd(g,"#fin")==["00","00","02"]
    g.clock.set_fixed_time("2026-12-30T22:00:00Z"); g.wait_for_timeout(1500); assert not g.locator("#fin").is_visible() and "اليوم 2 من 40" in g.inner_text("#what")
    assert g.evaluate("[...document.querySelector('#day').options].filter(o=>!o.disabled).length")==2
    # finishing yesterday late: no lock, today is waiting; then back on the start screen after finishing today
    g.evaluate("setDay(1);finish()"); assert not g.locator("#fin .lock").is_visible() and "ضايل ورد اليوم" in g.inner_text("#fin"); g.tap("#fin .big"); g.evaluate("finish()"); g.tap("#fin .big")
    g.clock.set_fixed_time("2026-12-31T10:00:00Z"); g.goto(base); g.wait_for_timeout(900); assert not g.locator(".lock").is_visible(),"never on the start screen"
    # last day: nothing left to unlock. before day 1 has begun: no countdown
    g=new(360,780,"2027-02-07T10:00:00Z"); g.evaluate("finish()"); assert not g.locator("#fin .lock").is_visible()
    g=new(320,568,"2026-12-29T18:00:00Z"); g.tap("#go"); g.evaluate("finish()"); g.wait_for_timeout(300); assert not g.locator("#fin .lock").is_visible()
    # the real way there: turn every page, the lock appears only after pressing the finish button
    g=new(320,568,"2026-12-30T06:00:00Z"); g.tap("#go"); g.wait_for_timeout(400)
    for _ in range(15): assert not g.locator(".lock").is_visible(); g.tap("#next"); g.wait_for_timeout(500)
    assert not g.locator(".lock").is_visible(); g.tap(".end .big"); g.wait_for_timeout(500); assert cd(g,"#fin")==["16","00","00"],cd(g,"#fin"); g.screenshot(path=S/"lock3.png")
    assert g.evaluate("(()=>{const r=document.querySelector('#fin .big').getBoundingClientRect(),t=document.querySelector('#fin h2').getBoundingClientRect();return r.bottom<=innerHeight&&t.top>=0})()"),"small screen"
    assert not errs,errs; print("lock ok")
