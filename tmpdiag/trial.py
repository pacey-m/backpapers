"""Temporary: does a step still read a paper as well when the paper comes first and is shared? Two papers known to be exact copies."""
import json
from datetime import date
from pipeline import audit, extract, settings, texts
from pipeline.fulltext import shorten
from pipeline.llm import ClaudeCLI
from pipeline.store import Paths, read_jsonl
p = Paths.default(); known = texts.known(p); C = {x["key"]: x for x in read_jsonl(p.candidates)}
llm = ClaudeCLI(model=settings.EXTRACT_MODEL, effort=settings.EXTRACT_EFFORT)
def say(d):
    u = (d or {}).get("usage") or {}
    print("   tokens", {k: u.get(k) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}, (d or {}).get("total_cost_usd"), flush=True)
llm.on_call = say
for key, sid in (("doi:10.1086/658309", "carry-g10-berge-2011"), ("doi:10.5281/zenodo.25795904", "golden-cross-g10-brosenbauer-2026")):
    cand = C[key]
    hit = texts.try_links(cand, [known[key]["url"]], texts.Downloader(texts._polite), {})
    if not hit: print(sid, "no text"); continue
    text, src = shorten(hit[1], "pdf"); print("==", sid, len(hit[1]), src, flush=True)
    old = json.load(open(f"strategies/{sid}/meta.json"))
    ex = extract.run(cand, llm, text, src, date.today(), set(), lambda t: [], check_llm=llm)
    print(ex.decision, ex.attempts, ex.reason, ex.problems, "mistakes", ex.mistakes)
    if ex.meta:
        m = ex.meta; print("confidence", m["replication"]["confidence"], m["instruments"]); print("\n".join(f"  NEW {r}" for r in m["rules"])); print("\n".join(f"  OLD {r}" for r in old["rules"]))
        print("grade of the new one:", audit.run(cand, m, text[:settings.MAX_PAPER_CHARS], llm))
