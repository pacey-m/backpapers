"""Classic papers published before 2010: ``python -m pipeline classics``.

Discovery finds new papers and the one-off backfill went back to 2010, so the famous older
papers (value, size, momentum, accruals, calendar effects, technical rules, carry...) never
reached the queue. pipeline/classics.csv lists them (owner's request, 2026-12-13):

* the 2010-and-earlier papers behind the cross-sectional stock signals of Open Source Asset
  Pricing (Chen and Zimmermann, openassetpricing.com, SignalDoc.csv; only their bibliographic
  references are used), and
* classics for other asset classes and timing rules, chosen by hand,

resolved to DOIs once with Crossref. This command queues each one that is not yet a candidate
or in the library, with its abstract from OpenAlex. Classics are processed LAST, after every
new paper and the whole 2010-2025 backlog (owner's decision, 2026-12-13; process.pending).
"""
from __future__ import annotations

import csv
import json
import urllib.parse
from datetime import date
from pathlib import Path
from typing import Callable

from pipeline import discover, settings
from pipeline.store import (HttpError, Paths, append_jsonl, candidate_key, http_get, library_identities,
                            norm_doi, read_jsonl, record_identities)

CLASSICS_CSV = Path(__file__).resolve().parent / "classics.csv"


def read_list(path: Path = CLASSICS_CSV) -> list[dict]:
    """Rows of classics.csv: doi, title, year, first_author, journal, note."""
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def lookup(row: dict, fetch: Callable[[str], bytes] = http_get) -> dict:
    """A paper record for ``row``: OpenAlex by DOI (abstract, open PDF, citations), else the row itself."""
    doi = norm_doi(row["doi"])
    url = f"{settings.OPENALEX_API}/doi:{urllib.parse.quote(doi, safe='/')}"
    if settings.OPENALEX_API_KEY:
        url += f"?api_key={settings.OPENALEX_API_KEY}"
    try:
        recs = discover.parse_openalex({"results": [json.loads(fetch(url))]})
    except (HttpError, ValueError, OSError):
        recs = []
    rec = recs[0] if recs and recs[0].get("title") else {
        "source": "classics", "title": row["title"], "authors": [row["first_author"]], "year": int(row["year"]),
        "published": None, "abstract": "", "doi": doi, "arxiv_id": None, "openalex_id": None,
        "url": f"https://doi.org/{doi}", "pdf_url": None, "journal": row.get("journal"), "cited_by_count": None,
        "categories": [], "primary_category": None}
    rec["doi"] = doi
    rec["year"] = int(row["year"])         # the publication year of the classic, not a later reprint
    return rec


def queue(paths: Paths | None = None, fetch: Callable[[str], bytes] = http_get, today: date | None = None,
          log: Callable[[str], None] = print, rows: list[dict] | None = None) -> int:
    """Queue every classic not yet a candidate or in the library. Returns how many were added."""
    paths = paths or Paths.default()
    today_s = (today or date.today()).isoformat()
    known = library_identities(paths.strategies)
    for c in read_jsonl(paths.candidates):
        known |= record_identities(c)
    added = []
    for row in rows if rows is not None else read_list():
        if record_identities({"doi": row["doi"], "title": row["title"]}) & known:
            continue
        rec = lookup(row, fetch)
        a = discover.assess(rec.get("title", ""), rec.get("abstract", ""))
        cand = dict(rec, key=candidate_key(rec), discovered=today_s, classic=True,
                    classic_note=row.get("note") or None,
                    **{k: a[k] for k in ("keep_hits", "free_hits", "not_free_hits", "hard_hits", "title_hits",
                                         "replicability")})
        if cand["replicability"] not in settings.PROCESS_REPLICABILITY:
            cand["replicability"] = "unknown"   # a classic is queued whatever the keyword filter says
        cand["priority"] = discover.priority(cand)
        known |= record_identities(cand)
        added.append(cand)
        log(f"  queued {cand['key']}: {cand['title'][:90]} ({rec['year']})")
    if added:
        append_jsonl(paths.seen, [{"key": c["key"], "doi": c.get("doi"), "arxiv_id": c.get("arxiv_id"),
                                   "title": c.get("title"), "source": "classics", "kept": True,
                                   "reason": "classic paper (pipeline/classics.csv)",
                                   "replicability": c["replicability"], "date": today_s} for c in added])
        append_jsonl(paths.candidates, added)
    log(f"classics queued: {len(added)} (processed after the new papers and the backlog)")
    return len(added)
