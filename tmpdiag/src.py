"""Temporary: do OpenAIRE and HAL know free copies of papers we have not found? No AI."""
import json, random, re, time, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pipeline import process, texts
from pipeline.store import Paths
p=Paths.default(); have=texts.known(p)
M=[c for k,c in texts.one_per_paper(process.without_text(p)).items() if c.get("doi") and k in have and not str(c["doi"]).startswith(("10.2139","10.5281"))]
random.seed(1); M=random.sample(M,300); print("sample",len(M),flush=True)
def get(u):
    r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (compatible; paper-lookup)","Accept":"application/json"})
    with urllib.request.urlopen(r,timeout=60) as f: return f.read(),dict(f.headers)
links={}; who=Counter()
def add(c,us,src):
    us=[u for u in dict.fromkeys(us) if u and texts.allowed(u)]
    if us: links.setdefault(texts.paper_key(c),[]).extend((u,src) for u in us)
by={str(c["doi"]).lower():c for c in M}; D=list(by)
for i in range(0,len(D),10):
    q=urllib.parse.urlencode({"pid":",".join(D[i:i+10]),"pageSize":100})
    try:
        b,h=get("https://api.openaire.eu/graph/v2/researchProducts?"+q); j=json.loads(b); rs=j.get("results") or []
        if i==0: print({k:v for k,v in h.items() if "ratelimit" in k.lower() or "limit" in k.lower()}, j.get("header"), json.dumps(rs[:1])[:1500],flush=True)
        for r in rs:
            dois={str(x.get("value")).lower() for x in (r.get("pids") or [])}|{str(a.get("value")).lower() for n in r.get("instances") or [] for a in (n.get("pids") or [])+(n.get("alternateIdentifiers") or [])}
            for d in dois&set(by): add(by[d],[u for n in r.get("instances") or [] for u in n.get("urls") or []],"openaire")
        who["openaire records"]+=len(rs)
    except Exception as e:
        print("openaire",type(e).__name__,str(e)[:200], getattr(e,"read",lambda:b"")()[:300],flush=True)
        if i>=50 and not who["openaire records"]: break
    time.sleep(2)
def hal(c):
    t=re.sub(r'[^\w ]',' ',c["title"]); 
    try:
        b,_=get("https://api.archives-ouvertes.fr/search/?"+urllib.parse.urlencode({"q":f'title_t:"{t}"',"fq":"submitType_s:file","fl":"title_s,fileMain_s,authFullName_s","rows":5}))
        return c,[d["fileMain_s"] for d in json.loads(b)["response"]["docs"] if d.get("fileMain_s") and texts.same_paper((d.get("title_s") or [""])[0],d.get("authFullName_s") or [],c)]
    except Exception as e: who["hal "+type(e).__name__]+=1; return c,[]
with ThreadPoolExecutor(4) as ex:  # HAL: 1 of 300, done
    for c,us in ex.map(hal,[]):
        if us: add(c,us,"hal"); who["hal hits"]+=1
print(who,"papers with links",len(links),flush=True)
dl=texts.Downloader(texts._polite); C={texts.paper_key(c):c for c in M}; t0=time.time(); why=Counter(); ok=Counter()
def one(k):
    src=dict(links[k]); tried={}
    if time.time()-t0>900: return k,None,src,{"time":"out of time"}
    return k,texts.try_links(C[k],list(src),dl,tried),src,tried
with ThreadPoolExecutor(12) as ex:
    for k,hit,src,tried in ex.map(one,list(links)):
        why.update(tried.values())
        if hit: ok[src.get(hit[0],"followed")]+=1; print("FOUND",json.dumps({"key":k,"url":hit[0],"chars":len(hit[1])}),flush=True)
print("found",sum(ok.values()),ok,"not",why.most_common(10))
