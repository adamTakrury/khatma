"""Build page images, per-day text and per-day PDFs. raw/ = 604 mushaf page PNGs."""
import io, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pymupdf
R=Path(__file__).resolve().parents[1]; DAYS=40; PER=15
def span(d): return (d-1)*PER+1, 604 if d==DAYS else d*PER
PAD=12
def load(p): return Image.open(R/f"raw/{p:03}.png").convert("RGBA")
def flat(p):
    """Opaque page with the empty margins cut off: a phone's forced dark mode cannot separate ink from paper."""
    i=load(p); l,t,r,b=i.getchannel("A").getbbox()
    w=Image.new("RGBA",i.size,"white"); w.alpha_composite(i); w=w.convert("L")
    if p>2: return w.crop((max(0,l-PAD),0,min(1260,r+PAD),2038))
    # al-Fatiha and the first page of al-Baqara are small in the print: enlarge the text under the title frame
    box=i.crop((0,170,1260,2038)).getchannel("A").getbbox(); body=w.crop((box[0]-PAD,170+box[1],box[2]+PAD,170+box[3]))
    W=r-l+2*PAD; body=body.resize((W,round(body.height*W/body.width)),Image.LANCZOS)
    o=Image.new("L",(W,170+body.height+PAD),255); o.paste(w.crop((l-PAD,0,r+PAD,160)),(0,0)); o.paste(body,(0,170)); return o
def page(p):
    o=flat(p); o.quantize(16).convert("RGB").save(R/f"m/{p:03}.webp","WEBP",lossless=True,method=4); return o.size
def pdf(d):
    a,b=span(d); doc=pymupdf.open(); f=ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf",34)
    for p in range(a,b+1):
        src=flat(p); s=Image.new("L",(1250,2130),255); s.paste(src,((1250-src.width)//2,max(20,(2060-src.height)//2)))
        ImageDraw.Draw(s).text((625,2085),f"{p}   ·   {p-a+1}/{b-a+1}",fill=90,font=f,anchor="mm")
        o=io.BytesIO(); s.quantize(16).save(o,"PNG",optimize=True)
        doc.new_page(width=375,height=639).insert_image(pymupdf.Rect(0,0,375,639),stream=o.getvalue())
    doc.set_metadata({"title":f"ختمة حتى رمضان - اليوم {d}"})
    doc.save(R/f"pdf/khatma-day-{d:02}.pdf",deflate=True)
if __name__=="__main__":
    for x in("m","pdf","t"): (R/x).mkdir(exist_ok=True)
    assert [p for d in range(1,DAYS+1) for p in range(span(d)[0],span(d)[1]+1)]==list(range(1,605))
    q=json.load(open(R/"src/quran.json",encoding="utf-8"))
    for d in range(1,DAYS+1):
        a,b=span(d); vs=[v for v in q["verses"] if a<=v[2]<=b]
        json.dump({"names":{v[0]:q["names"][v[0]-1] for v in vs},"verses":vs},open(R/f"t/{d}.json","w",encoding="utf-8"),ensure_ascii=False)
    with ProcessPoolExecutor(6) as ex:
        sizes=list(ex.map(page,range(1,605),chunksize=20)); print(sizes[:3],"widths",min(x for x,_ in sizes[2:]),max(x for x,_ in sizes))
        list(ex.map(pdf,range(1,DAYS+1)))
