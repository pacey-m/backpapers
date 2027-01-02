"""Temporary: retry the links that failed for reasons repaired since (scans, gibberish, redirects, viewers, timeouts)."""
import collections, json
from concurrent.futures import ThreadPoolExecutor
from pipeline import process, texts
from pipeline.store import Paths, http_get
paths = Paths.default(); have = texts.known(paths)
P = texts.one_per_paper(process.without_text(paths))
get = texts.Downloader(lambda u: http_get(u, timeout=60, retries=0, allowed=texts.allowed))
def one(k):
    old = have.get(k, {}).get("tried") or {}
    links = [u for u, w in old.items() if w in ("too short or unreadable", "HTTP 302", "timed out", "RemoteDisconnected", "failed", "page") or "HTTP 50" in w or "429" in w]
    if not links: return None
    tried = {}
    try: hit = texts.try_links(P[k], links, get, tried)
    except Exception as e: return k, None, {"crash": repr(e)[:90]}
    if hit: print("FOUND", json.dumps({"key": k, "url": hit[0], "chars": len(hit[1])}), flush=True)
    return k, hit, tried
todo = [k for k in P if not texts.has_text(have.get(k))]
with ThreadPoolExecutor(8) as pool: res = [r for r in pool.map(one, todo) if r]
print("retried", len(res), "found", sum(bool(r[1]) for r in res))
print("still", collections.Counter(w for _, h, t in res if not h for w in t.values()).most_common(20))
