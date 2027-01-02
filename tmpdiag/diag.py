"""Temporary: retry the links that failed, with the repaired downloader."""
import collections, io, json, re, subprocess, sys, tempfile, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pipeline import process, texts
from pipeline.fulltext import html_to_text
from pipeline.store import Paths, http_get, read_jsonl, norm_title, HttpError
paths = Paths.default(); have = texts.known(paths)
P = texts.one_per_paper(process.without_text(paths))
g = process.from_abstract(read_jsonl(paths.runs))
miss = {k: c for k, c in P.items() if not texts.has_text(have.get(k))}
def polite(u): return http_get(u, timeout=60, retries=0, allowed=texts.allowed)
get = texts.Downloader(polite)
why = collections.Counter()
def probe(url):
    """Why is there still no text?"""
    try: d = polite(url)
    except Exception as e: return "error " + str(e)[-90:]
    if d.lstrip()[:5].startswith(b"%PDF"):
        from pypdf import PdfReader
        try:
            r = PdfReader(io.BytesIO(d)); n = len(r.pages); t = sum(len(p.extract_text() or "") for p in r.pages); a = f"pages {n} chars {t} enc {r.is_encrypted}"
        except Exception as e: a = "pypdf " + repr(e)[:80]
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(d); f.flush()
            o = subprocess.run(["pdftotext", f.name, "-"], capture_output=True).stdout
        return f"PDF {len(d)} {a} pdftotext {len(o)}"
    h = d.decode("utf-8", "replace"); t = re.search(r"<title[^>]*>(.*?)</title", h, re.S | re.I)
    gen = re.search(r'name="Generator" content="([^"]+)', h, re.I)
    return f"HTML {len(h)} text {len(html_to_text(h))} title {(t.group(1).strip()[:60] if t else None)!r} gen {gen.group(1) if gen else None} links {texts.pdf_links(h, url)[:2]}"
def one(k):
    old = have.get(k, {}).get("tried") or {}
    links = [u for u, w in old.items() if w in ("too short or unreadable", "HTTP 302", "timed out", "refuses", "CERTIFICATE", "RemoteDisconnected", "failed", "another paper") or "50" in w]
    if not links: return None
    tried = {}
    hit = texts.try_links(miss[k], links, get, tried)
    return k, hit and (hit[0], len(hit[1])), tried, old
with ThreadPoolExecutor(24) as pool: res = [r for r in pool.map(one, miss) if r]
print("retried", len(res), "found", sum(bool(r[1]) for r in res), "of which published", sum(bool(r[1]) and g.get(r[0], {}).get("outcome") == "published" for r in res))
for k, hit, tried, old in res:
    if hit: print("FOUND", json.dumps({"key": k, "url": hit[0], "chars": hit[1], "before": old.get(hit[0])}))
bad = [(k, u, w) for k, hit, tried, _ in res if not hit for u, w in tried.items() if w in ("too short or unreadable", "HTTP 302", "another paper")]
print("still", collections.Counter(w for _, hit, t, _ in res if not hit for w in t.values()).most_common(25))
def pr(x):
    time.sleep(1); return x, probe(x[1])
with ThreadPoolExecutor(12) as pool:
    for (k, u, w), why_ in pool.map(pr, bad[:260]): print("BAD", k, w, u[:140], "=>", why_)
# fatcat by title
def fat(k):
    c = miss[k]; t = norm_title(c.get("title")) or ""
    if len(t) < 12: return k, None, []
    q = urllib.parse.urlencode({"q": f'title:"{t}"', "size": 10})
    try: d = json.loads(polite("https://search.fatcat.wiki/fatcat_release/_search?" + q))
    except Exception as e: return k, str(e)[-80:], []
    return k, None, [(s.get("best_pdf_url"), s.get("doi")) for h in d["hits"]["hits"] if (s := h["_source"]).get("best_pdf_url") and texts.same_paper(s.get("title"), s.get("contrib_names") or [], c)]
pub = [k for k in miss if g.get(k, {}).get("outcome") == "published"]
with ThreadPoolExecutor(3) as pool: F = list(pool.map(fat, pub))
print("fatcat errors", collections.Counter(e for _, e, _ in F if e).most_common(4), "papers with a pdf", sum(bool(l) for *_, l in F), "of", len(pub))
n = 0
for k, _, l in F:
    if not l: continue
    hit = texts.try_links(miss[k], [u for u, _ in l], get, t := {})
    n += bool(hit); print("FATCAT", k, hit and (hit[0], len(hit[1])), t if not hit else "")
print("fatcat found", n)
