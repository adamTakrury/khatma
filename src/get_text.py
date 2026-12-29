"""Fetch the Uthmani text per ayah and cross-check its letters against a second source."""
import json, re, urllib.request, concurrent.futures as cf
def get(u):
    r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
    return json.load(urllib.request.urlopen(r,timeout=40))
def chap(c):
    out=[];p=1
    while p:
        d=get(f"https://api.quran.com/api/v4/verses/by_chapter/{c}?fields=text_qpc_hafs&per_page=50&page={p}")
        out+=[[c,v["verse_number"],v["page_number"],v["text_qpc_hafs"]] for v in d["verses"]]
        p=d["pagination"]["next_page"]
    return out
with cf.ThreadPoolExecutor(8) as ex: verses=[v for l in ex.map(chap,range(1,115)) for v in l]
names=[s["name_arabic"] for s in get("https://api.quran.com/api/v4/chapters?language=ar")["chapters"]]
other=[(s["number"],a["numberInSurah"],a["page"],a["text"]) for s in get("https://api.alquran.cloud/v1/quran/quran-uthmani")["data"]["surahs"] for a in s["ayahs"]]
assert len(verses)==len(other)==6236
sk=lambda t: re.sub(r"[^ء-غف-ي]","",re.sub("[ٱأإآ]","ا",t)).replace("ى","ي").replace("ء","")
bad=[];pg=0
for v,o in zip(verses,other):
    assert v[:2]==list(o[:2])
    t=o[3].lstrip("\ufeff")
    if o[1]==1 and o[0] not in(1,9): t=" ".join(t.split()[4:])
    if sk(v[3])!=sk(t): bad.append((v[0],v[1],sk(v[3]),sk(t)))
    pg+= v[2]!=o[2]
print("letter diffs",len(bad),"page diffs",pg)
for b in bad[:12]: print(b)
json.dump({"names":names,"verses":verses},open("src/quran.json","w",encoding="utf-8"),ensure_ascii=False)
