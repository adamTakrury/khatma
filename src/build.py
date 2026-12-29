"""Build page images, per-day text and per-day PDFs. raw/ = 604 mushaf page PNGs."""
import io, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pymupdf
R=Path(__file__).resolve().parents[1]; DAYS=40; PER=15
def span(d): return (d-1)*PER+1, 604 if d==DAYS else d*PER
def bbox(p): return Image.open(R/f"raw/{p:03}.png").convert("RGBA").getchannel("A").getbbox()
def page(p):
    i=Image.open(R/f"raw/{p:03}.png").convert("RGBA")
    i.save(R/f"p/{p:03}.webp","WEBP",lossless=True,method=4)
def pdf(d):
    a,b=span(d); doc=pymupdf.open(); f=ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf",34)
    for p in range(a,b+1):
        src=Image.open(R/f"raw/{p:03}.png").convert("RGBA")
        s=Image.new("RGBA",(1330,2240),"white"); s.alpha_composite(src,(35,60))
        ImageDraw.Draw(s).text((665,2170),f"{p}   ·   {p-a+1}/{b-a+1}",fill="#7a6a3a",font=f,anchor="mm")
        o=io.BytesIO(); s.convert("L").quantize(16).save(o,"PNG",optimize=True)
        doc.new_page(width=399,height=672).insert_image(pymupdf.Rect(0,0,399,672),stream=o.getvalue())
    doc.set_metadata({"title":f"ختمة حتى رمضان - اليوم {d}"})
    doc.save(R/f"pdf/khatma-day-{d:02}.pdf",deflate=True)
if __name__=="__main__":
    for x in("p","pdf","t"): (R/x).mkdir(exist_ok=True)
    assert [p for d in range(1,DAYS+1) for p in range(span(d)[0],span(d)[1]+1)]==list(range(1,605))
    q=json.load(open(R/"src/quran.json",encoding="utf-8"))
    for d in range(1,DAYS+1):
        a,b=span(d); vs=[v for v in q["verses"] if a<=v[2]<=b]
        json.dump({"names":{v[0]:q["names"][v[0]-1] for v in vs},"verses":vs},open(R/f"t/{d}.json","w",encoding="utf-8"),ensure_ascii=False)
    with ProcessPoolExecutor(6) as ex:
        bs=list(ex.map(bbox,range(1,605),chunksize=20)); print("ink x",min(b[0] for b in bs),max(b[2] for b in bs))
        assert min(b[0] for b in bs)>0 and max(b[2] for b in bs)<1260
        list(ex.map(page,range(1,605),chunksize=20)); list(ex.map(pdf,range(1,DAYS+1)))
