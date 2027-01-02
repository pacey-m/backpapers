"""Stages 2-4 for the next few queued papers: extract, code, validate, publish.

Usage (from the repo root)::

    python -m pipeline process                 # the next DAILY_LIMIT new papers
    python -m pipeline cycle                   # the scheduled run: pull, discover, every new paper, push
    python -m pipeline process --limit 1       # just one
    python -m pipeline process --backlog       # also older papers (the one-off bulk scan)
    python -m pipeline process --key arxiv:2401.01234
    python -m pipeline process --commit        # also git-commit the outcome

Per candidate:

1. Fetch the open full text in memory (fulltext.py).
2. extract.run: meta.json draft (decision replicate / not_replicable / reject).
3. replicate: load the market data it needs (engine/data.py: prefetch), then coder.run writes
   strategy.py in pipeline/staging/<id>/ and validates it (up to CODE_REPAIR_ROUNDS repairs).
   not_replicable: no code. Minute history the data vault lacks is never downloaded here: the paper
   is "deferred" with its draft and the tickers it ``needs``, the vault collects them at night
   (engine/collect.py), and the paper then goes on from its draft (:func:`waiting`).
4. Gate: the folder is copied to strategies/<id>/, then ``run.py --only <id>`` (dry run,
   exit 0) and the meta/strategy tests must pass. A failure moves the folder to
   pipeline/review/failed/<id>/ with status "failed" and the reason, so failed code never
   sits in strategies/.
5. Every outcome is appended to pipeline/queue/runs.jsonl; a review note for the human
   check goes to pipeline/review/<id>.md.

The pipeline only adds strategies. The live record (ledger/) and the results on the website are
made by the daily run (track.py), which picks new strategies up by itself.
"""
from __future__ import annotations

import csv
import io
import json
import shutil
import subprocess
import sys
import time
import traceback
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from typing import Callable

from engine import alpaca, data
from engine import calendar as cal
from engine import universe as uni
from engine.library import shard_of
from pipeline import audit, coder, discover, extract, screen, settings, texts, tokens
from pipeline.coder import safe_env
from pipeline.llm import LLM, ClaudeCLI, LLMError
from pipeline.store import (Paths, append_jsonl, library_papers, read_jsonl, record_identities,
                            write_json, write_text)

#: A decision on the paper. "loose": the paper allows no faithful copy, so its library entry stays as it is, graded
#: low ("retired" until 2026-12-31).
TERMINAL = {"published", "not_replicable", "rejected", "failed", "retired", "loose"}
#: The standard a decision was made by, kept in each record. 2 = only copies of what the authors tested, on their
#: kind of market (owner, 2027-01-01). Library entries judged by an older one are graded again (to_audit).
STANDARD = 2
Gate = Callable[[Paths, str, bool], tuple[bool, str]]
Log = Callable[[str], None]


# --------------------------------------------------------------------------- #
# queue
# --------------------------------------------------------------------------- #
def is_new(cand: dict) -> bool:
    """A new paper: published at most settings.NEW_PAPERS_DAYS days before discovery found it,
    or queued by hand (``pipeline add``).

    Decided by the discovery date, not today, so a new paper stays new until it is processed.
    A candidate without a full publication or discovery date counts as old.
    """
    if cand.get("added_by_hand"):
        return True
    pub, found = str(cand.get("published") or "")[:10], str(cand.get("discovered") or "")[:10]
    try:
        return date.fromisoformat(pub) >= date.fromisoformat(found) - timedelta(days=settings.NEW_PAPERS_DAYS)
    except ValueError:
        return False


def finished_keys(runs: list[dict], today: date) -> set[str]:
    """Keys that are done: a final outcome, except a failure that is due its one retry
    (settings.FAILED_RETRY_DAYS after it, at most settings.MAX_FAILED_ATTEMPTS failures)."""
    done, failures, last_fail = set(), {}, {}
    for r in runs:
        if r.get("outcome") == "failed":
            failures[r["key"]] = failures.get(r["key"], 0) + 1
            last_fail[r["key"]] = str(r.get("date") or "")
        elif r.get("outcome") in TERMINAL:
            done.add(r["key"])
    retry_before = (today - timedelta(days=settings.FAILED_RETRY_DAYS)).isoformat()
    for k, n in failures.items():
        if n >= settings.MAX_FAILED_ATTEMPTS or last_fail[k] > retry_before:
            done.add(k)
    # A data download that failed (Yahoo, Alpaca, FRED) is not the paper's fault: it
    # waits DATA_RETRY_DAYS and is tried again, up to MAX_DATA_ERRORS times (each try costs a
    # Claude call, so a ticker that truly has no data is given up on eventually).
    data_errors, last_data = {}, {}
    for r in runs:
        if r.get("outcome") == "error" and r.get("stage") == "data":
            data_errors[r["key"]] = data_errors.get(r["key"], 0) + 1
            last_data[r["key"]] = str(r.get("date") or "")
    data_before = (today - timedelta(days=settings.DATA_RETRY_DAYS)).isoformat()
    for k, n in data_errors.items():
        if n >= settings.MAX_DATA_ERRORS or last_data[k] > data_before:
            done.add(k)
    return done


def waiting(runs: list[dict]) -> dict[str, dict]:
    """{key: record} of the papers that are "deferred" until some data is there. An error after it
    (Claude's usage limit) changes nothing: the draft is still good."""
    latest = {r["key"]: r for r in runs if r.get("outcome") != "error"}
    return {k: r for k, r in latest.items() if r.get("outcome") == "deferred"}


def gave_up(rec: dict, today: date) -> bool:
    """Has a deferred paper waited settings.DATA_WAIT_DAYS for its data?"""
    return date.fromisoformat(rec.get("since") or rec["date"]) <= today - timedelta(days=settings.DATA_WAIT_DAYS)


def counts_as_error(rec: dict) -> bool:
    """True for an error that is the paper's own fault and counts toward
    settings.MAX_ERRORS_PER_CANDIDATE: a pipeline crash, or Claude timing out on it.

    Other Claude errors (usage limit, login, CLI missing) hit whichever paper is first in the
    queue; counting them would drop a paper after a few runs during one usage-limit window.
    Data download errors have their own, slower retry (finished_keys: DATA_RETRY_DAYS).
    """
    if rec.get("outcome") != "error" or rec.get("stage") == "data":
        return False
    return rec.get("stage") != "llm" or "did not answer within" in str(rec.get("reason") or "")


def from_abstract(runs: list[dict]) -> dict[str, dict]:
    """{key: record} of the papers whose latest decision was made from the abstract alone (every one
    before 2026-12-28 without a free copy at hand). They are read again once their text is found."""
    latest = {r["key"]: r for r in runs if r.get("outcome") in TERMINAL}
    return {k: r for k, r in latest.items() if str(r.get("text_source") or "").startswith("abstract only")}


def reopened(paths: Paths, runs: list[dict]) -> dict[str, str | None]:
    """{key: its library entry or None} of the papers in queue/reopen.jsonl (``key``, ``date``, ``why``) not
    judged since: what they were turned away or failed for (a kind of data, a limit of the engine) is there now.
    ``runs``, if given, is how often the paper had been judged by then (for one judged the same day)."""
    judged: dict[str, list[dict]] = {}
    for r in runs:
        if r.get("outcome") in TERMINAL:
            judged.setdefault(r["key"], []).append(r)
    out = {}
    for r in read_jsonl(paths.reopen):
        rs = judged.get(r["key"])
        if rs and (len(rs) <= r["runs"] if "runs" in r else str(rs[-1].get("date")) < r["date"]):
            out[r["key"]] = rs[-1].get("entry") if rs[-1]["outcome"] == "failed" else rs[-1].get("id")
    return out


def to_reread(runs: list[dict], known: dict[str, dict], today: date) -> dict[str, str | None]:
    """{key: the library entry to rewrite, if there is one} of the papers judged from their abstract whose
    whole text has been found since (``known``: texts.known). A rewrite that failed is tried once more
    after settings.FAILED_RETRY_DAYS; until one succeeds, the entry stays as it is."""
    out = {k: r.get("id") if r["outcome"] in ("published", "not_replicable") else None
           for k, r in from_abstract(runs).items() if texts.has_text(known.get(k.split("#")[0]))}
    failures: dict[str, list[dict]] = {}
    for r in runs:
        if r.get("entry") and r.get("outcome") == "failed":
            failures.setdefault(r["key"], []).append(r)
        elif r.get("entry") and r.get("outcome") in TERMINAL:
            failures.pop(r["key"], None)
    retry_before = (today - timedelta(days=settings.FAILED_RETRY_DAYS)).isoformat()
    return out | {k: rs[-1]["entry"] for k, rs in failures.items()
                  if len(rs) < settings.MAX_FAILED_ATTEMPTS and str(rs[-1].get("date")) <= retry_before}


def to_audit(runs: list[dict], strategies: Path) -> dict[str, str]:
    """{key: entry} of the active entries written from the whole paper by an older standard: they are compared with
    the paper once more (audit.py), and written again only if a better copy is possible."""
    latest = {r["key"]: r for r in runs if r.get("outcome") in TERMINAL}
    out = {}
    for k, r in latest.items():
        path = strategies / str(r.get("id")) / "meta.json"
        if (r["outcome"] == "published" and r.get("standard", 1) < STANDARD and path.exists()
                and not str(r.get("text_source") or "abstract").startswith("abstract")
                and json.loads(path.read_text(encoding="utf-8")).get("status") == "active"):
            out[k] = r["id"]
    return out


def makers(runs: list[dict]) -> dict[str, str]:
    """{library entry: the candidate whose strategy it was first made for}."""
    out: dict[str, str] = {}
    for r in runs:
        if r.get("id") and not r.get("entry") and r.get("outcome") in ("published", "loose", "not_replicable"):
            out.setdefault(r["id"], r["key"])
    return out


def may_rewrite(key: str, entry: str | None, made_by: dict[str, str]) -> bool:
    """A paper's other strategy (its key has a "#") rewrites and grades only the entry made for it, never the
    main strategy's: it is built as an entry of its own instead."""
    return not entry or "#" not in key or made_by.get(entry, key) == key


def _own(cand: dict) -> dict:
    """The candidate without a library entry it may carry: whose entry it rewrites is read from the runs, never from
    the candidate. Until 2027-01-02 a paper's other strategies inherited the main one's and overwrote it."""
    return {k: v for k, v in cand.items() if k not in ("entry", "audit")}


def _with_entry(cand: dict, again: dict[str, str | None], grade: dict[str, str]) -> dict:
    """The candidate, with the library entry it is to rewrite (``entry``) or to grade first (``audit``)."""
    k, cand = cand["key"], _own(cand)
    if k in grade:
        return dict(cand, entry=grade[k], audit=True)
    return dict(cand, entry=again[k]) if again.get(k) else cand


def without_text(paths: Paths, today: date | None = None) -> list[dict]:
    """The papers whose full text is to be looked for (texts.look): reopened ones and those behind a
    published strategy first, then those still to be read, then the others judged from their abstract."""
    runs, cands = read_jsonl(paths.runs), read_jsonl(paths.candidates)
    guessed = from_abstract(runs)
    again = reopened(paths, runs)
    first = [c for c in cands if guessed.get(c["key"], {}).get("outcome") == "published" and c["key"] not in again]
    return [c for c in cands if c["key"] in again] + first + pending(paths, today=today) + [c for c in cands if c["key"] in guessed]


def pending(paths: Paths, keys: list[str] | None = None, backlog: bool = True,
            today: date | None = None) -> list[dict]:
    """Candidates still to process, best first (or exactly ``keys``, in that order).

    ``backlog=False`` keeps only new papers (:func:`is_new`). A failed paper comes back once
    (:func:`finished_keys`, judged on ``today``).
    """
    runs = read_jsonl(paths.runs)
    today = today or date.today()
    known = texts.known(paths)
    grade = to_audit(runs, paths.strategies)
    again = reopened(paths, runs) | to_reread(runs, known, today)
    made_by = makers(runs)
    grade = {k: e for k, e in grade.items() if may_rewrite(k, e, made_by)}
    again = {k: e if may_rewrite(k, e, made_by) else None for k, e in again.items()} | grade
    done = finished_keys(runs, today) - set(again)
    # Papers waiting for data: minute history the vault is to collect, or the Alpaca keys.
    for k, r in waiting(runs).items():
        if (data.missing_minutes(r["needs"]) and not gave_up(r, today)) if r.get("needs") else alpaca.api_keys() is None:
            done.add(k)
    errors: dict[str, int] = {}
    since = {r["key"]: r["date"] for r in read_jsonl(paths.reopen)}    # crashes before a repair no longer count
    for r in runs:
        if counts_as_error(r) and str(r.get("date")) >= since.get(r["key"], ""):
            errors[r["key"]] = errors.get(r["key"], 0) + 1
    cands = read_jsonl(paths.candidates)
    if keys:
        by_key = {c["key"]: c for c in cands}
        return [_with_entry(by_key[k], again, grade) for k in keys if k in by_key]
    lib = library_papers(paths.strategies)
    holders: dict[str, set[str]] = {}            # {identity: strategies whose paper has it}
    for sid, ids in lib.items():
        for i in ids:
            holders.setdefault(i, set()).add(sid)
    parent = {c["key"]: c.get("parent_key") for c in cands if c.get("variant")}
    from_variants: dict[str, set[str]] = {}      # {paper: strategies that came from its variants}
    for r in runs:
        if parent.get(r["key"]) and r.get("id"):
            from_variants.setdefault(parent[r["key"]], set()).add(r["id"])

    def in_library(c: dict) -> bool:
        """Is the paper's main strategy there? One from its own variants does not count: a paper
        whose main strategy failed, or waits for data, would otherwise never be tried again."""
        found = set().union(*(holders.get(i, set()) for i in record_identities(c)))
        return bool(found - from_variants.get(c["key"], set()))

    out = [_with_entry(c, again, grade) for c in cands
           if c["key"] not in done
           and not texts.is_missing(known.get(texts.paper_key(c)), today)     # no free full text: it waits
           and errors.get(c["key"], 0) < settings.MAX_ERRORS_PER_CANDIDATE
           and c.get("replicability") in settings.PROCESS_REPLICABILITY
           and not discover.is_junk(c)
           # a variant shares its paper's identity with the parent entry already in the library
           and (c.get("variant") or c["key"] in again or not in_library(c))
           # allocation and volatility-dial papers never count as new: they wait until everything else is done
           and (backlog or (is_new(c) and not _last(c)))]
    # Ranked with the current discover.priority, so ranking changes apply to the existing queue.
    # Papers that promise an exact copy come first of all (owner, 2027-01-02: the share of strategies with an edge).
    # Then library strategies written from an abstract: they are rewritten from the whole paper.
    # Classic pre-2010 papers (pipeline/classics.py) come after the whole backlog, and
    # allocation papers, then volatility-dial papers, after everything, classics included (_last).
    return sorted(out, key=lambda c: (_last(c) or not discover.is_copyable(c), not c.get("entry"), _last(c),
                                      bool(c.get("classic")), -discover.priority(c), c.get("discovered") or ""))


def _same_paper_first(paths: Paths, cand: dict, queue: list[dict]) -> list[dict]:
    """``queue`` with the other strategies of ``cand``'s paper next, those just found in it included: its text is
    still in Claude's cache (llm.paper_first), so reading it again costs a tenth. Kinds of papers that go
    last (:func:`_last`) keep their place."""
    paper, waiting_keys = texts.paper_key(cand), {c["key"] for c in queue}
    done = {r["key"] for r in read_jsonl(paths.runs)}
    found = [c for c in read_jsonl(paths.candidates) if c.get("parent_key") == cand["key"]
             and c["key"] not in waiting_keys | done and c.get("replicability") in settings.PROCESS_REPLICABILITY]
    near = [c for c in [*queue, *found] if texts.paper_key(c) == paper and _last(c) <= _last(cand)]
    keys = {c["key"] for c in near}
    return near + [c for c in queue if c["key"] not in keys]


def _last(cand: dict) -> int:
    """How far back a paper goes, after every other paper (new ones and classics included):
    1 = allocation / portfolio / rotation (discover.is_allocation; owner, 2026-12-21),
    2 = volatility dial (discover.is_vol_dial; owner, 2026-12-17), 0 = normal place.
    Papers queued by hand keep their place."""
    if cand.get("added_by_hand"):
        return 0
    if discover.is_vol_dial(cand):
        return 2
    return 1 if discover.is_allocation(cand) else 0


def queue_variants(paths: Paths, cand: dict, variants: list[dict], today: date) -> int:
    """Queue the paper's other distinct strategies as their own candidates. Returns how many were added."""
    known = {c["key"] for c in read_jsonl(paths.candidates)}
    new: list[dict] = []
    for v in variants:
        key = f"{cand['key']}#{extract.slug(v['name'])[:60] or len(new) + 1}"
        if key in known:
            continue
        known.add(key)
        new.append(dict(_own(cand), key=key, parent_key=cand["key"], discovered=today.isoformat(),
                        variant=f"{v['name']}: {v['description']}"))
    append_jsonl(paths.candidates, new)
    return len(new)


def siblings(paths: Paths, cand: dict) -> list[str]:
    """The paper's other strategies, in the library or still to be built ("name: summary"), so that a rewrite repeats
    none of them."""
    ids = {r["id"] for r in read_jsonl(paths.runs) if r.get("id") and r["key"] != cand["key"]
           and r["key"].split("#")[0] == texts.paper_key(cand)}
    out = []
    for sid in sorted(ids - {cand.get("entry")}):
        path = paths.strategies / sid / "meta.json"
        if path.exists():
            meta = json.loads(path.read_text(encoding="utf-8"))
            if meta.get("status") == "active":
                out.append(f"{meta['name']}: {meta['summary']}")
    if not cand.get("variant"):         # those still waiting in the queue: a second reading must not queue them twice
        judged = {r["key"] for r in read_jsonl(paths.runs) if r.get("outcome") in TERMINAL}
        out += [c["variant"] for c in read_jsonl(paths.candidates)
                if c.get("parent_key") == cand["key"] and c.get("variant") and c["key"] not in judged]
    return out


def same_market(old: dict, new: dict) -> bool:
    """Can the live record go on with the new rules? Only on the same calendar and kind of data (daily or
    intraday, index universe or not): what the old version holds must have a price in the new one's market."""
    def kind(meta: dict) -> tuple:
        ins = meta.get("instruments") or []
        return cal.calendar_of(ins), meta.get("rebalance") == "I", {t for t in ins if uni.is_universe(t)}
    return kind(old) == kind(new)


def retire(paths: Paths, sid: str, reason: str) -> None:
    """Stop tracking a library entry. It stays listed with its code, results and live record."""
    path = paths.strategies / sid / "meta.json"
    write_json(path, dict(json.loads(path.read_text(encoding="utf-8")), status="retired", status_reason=reason[:1000]))


def grade_entry(paths: Paths, sid: str, confidence: str, today: date, why: str = "") -> None:
    """Record how faithful a library entry is, compared with the whole paper today. Nothing else changes."""
    path = paths.strategies / sid / "meta.json"
    meta = json.loads(path.read_text(encoding="utf-8"))
    rep = meta["replication"]
    rep.update(confidence=confidence, compared=today.isoformat())
    if why and confidence == "low":
        rep["deviations"] = [*rep["deviations"], f"Not a faithful copy of the paper: {why}"]
    write_json(path, meta)


def taken_ids(paths: Paths) -> set[str]:
    """Ids already used in strategies/ (a retried paper may reuse the id of its failed attempt)."""
    return {p.name for p in paths.strategies.iterdir() if p.is_dir()} if paths.strategies.exists() else set()


# --------------------------------------------------------------------------- #
# gate (child processes, no secrets)
# --------------------------------------------------------------------------- #
def _tail(text: str, n: int = 900) -> str:
    return text.strip()[-n:]


def default_gate(paths: Paths, sid: str, has_code: bool) -> tuple[bool, str]:
    """``run.py --only <id>`` must exit 0, then the meta tests and this strategy's tests must pass.

    Only the new strategy's synthetic-data tests run (BACKPAPERS_TEST_ONLY): the whole
    library's would take longer with every strategy published.
    """
    py = sys.executable
    steps = [[py, "run.py", "--only", sid],
             [py, "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", "tests/test_meta.py"]
             + (["tests/test_strategies.py"] if has_code else [])]
    env = safe_env() | {"BACKPAPERS_TEST_ONLY": sid}
    for cmd in steps:
        try:
            proc = subprocess.run(cmd, cwd=str(paths.root), capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=settings.GATE_TIMEOUT_S, env=env)
        except subprocess.TimeoutExpired:
            return False, f"{' '.join(cmd[1:])} did not finish within {settings.GATE_TIMEOUT_S} s"
        if proc.returncode != 0:
            return False, f"{' '.join(cmd[1:3])} exited {proc.returncode}: {_tail(proc.stdout + proc.stderr)}"
    return True, "run.py --only passed and the tests pass"


# --------------------------------------------------------------------------- #
# review files
# --------------------------------------------------------------------------- #
def review_note(meta: dict, cand: dict, rec: dict, ex: extract.ExtractResult, cr: coder.CodeResult | None) -> str:
    """Markdown note for the person who checks an AI-generated strategy (CLAUDE.md rule 4)."""
    paper = meta.get("paper") or {}
    rep = ex.reported or {}
    lines = [
        f"# {meta.get('name', meta['id'])} (`{meta['id']}`)", "",
        f"- Outcome: **{rec['outcome']}** on {rec['date']} (AI-generated, unverified)",
        f"- Paper: {paper.get('title')} ({', '.join(paper.get('authors') or [])}, {paper.get('year')}). {paper.get('url')}",
        f"- Found by: {cand.get('source')} (`{cand['key']}`); text used: {rec.get('text_source')}",
        *([f"- One of several strategies in this paper: {cand['variant']}"] if cand.get("variant") else []),
        f"- Model: {rec.get('model') or 'default'}",
        f"- Decision: {ex.decision}. {ex.reason}", "",
        "## Figures the AI says the paper reports",
        "Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.", "",
        f"- Sharpe: {rep.get('sharpe')}, annual return: {rep.get('annual_return')}, annual vol: {rep.get('annual_vol')}",
        f"- Where: {rep.get('source_note') or 'not given'}", "",
    ]
    if ex.evidence:
        lines += ["## Where each rule comes from", "Checked: a rule marked as found has a passage in the paper's text.", ""]
        lines += [f"- Rule {i}: {e}" for i, e in enumerate(ex.evidence, 1)] + [""]
    if ex.mistakes:
        lines += ["## What a second reading of the paper found", "Sent back for correction before the code was written.", ""]
        lines += [f"- {m}" for m in ex.mistakes] + [""]
    if ex.notes_for_coder:
        lines += ["## Notes from extraction to coding", ex.notes_for_coder, ""]
    if cr is not None:
        lines += ["## Validation", f"- Code attempts: {cr.attempts} (passed on the first try: {'yes' if cr.first_try_passed else 'no'})"]
        for i, probs in enumerate(cr.history, 1):
            lines.append(f"- Attempt {i} failed: " + " | ".join(probs)[:600])
        lines.append("")
    lines += [
        "## Human review checklist", "",
        "- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`",
        "- [ ] strategy.py does exactly what `rules` say",
        "- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`",
        "- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`",
        "- [ ] then set `verified: true` and record the verdict:",
        f"      `python -m pipeline review {meta['id']} --match yes` (or `--match no --note \"...\"`)", "",
    ]
    return "\n".join(lines)


def keep_failed(paths: Paths, work: Path, meta: dict, reason: str, report: dict | None, note: str) -> Path:
    """Move a failed attempt to pipeline/review/failed/<id>/ with status 'failed'."""
    dest = paths.review / "failed" / meta["id"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if work.exists():
        shutil.move(str(work), str(dest))
    dest.mkdir(parents=True, exist_ok=True)
    write_json(dest / "meta.json", dict(meta, status="failed", status_reason=reason[:1000]))
    if report is not None:
        write_json(dest / "validation.json", report)
    write_text(dest / "REVIEW.md", note)
    return dest


# --------------------------------------------------------------------------- #
# one candidate
# --------------------------------------------------------------------------- #
def process_one(cand: dict, llm: LLM, paths: Paths, today: date, *, model: str | None = None,
                fetch: Callable[[dict], tuple[str | None, str]] | None = None,
                tickers: extract.TickerCheck = extract.check_tickers,
                validator: coder.Validator = coder.validate_subprocess,
                gate: Gate = default_gate, log: Log = print, allow_abstract: bool = False,
                code_llm: LLM | None = None, screen_llm: LLM | None = None,
                check_llm: LLM | None = None) -> dict:
    """Run stages 2-4 for one candidate and return its runs.jsonl record (LLMError propagates).

    ``llm`` reads the paper (extract); ``code_llm`` (default: the same) writes strategy.py;
    ``screen_llm`` (default: no screen) may reject the paper from its abstract first; ``check_llm``
    (default: no check) compares the rules with the paper before they are coded.
    Without a free full text the candidate is recorded as ``no_text`` before any Claude call,
    unless ``allow_abstract``. ``fetch`` (default: texts.read) gives the text and where it came from.

    With ``cand["entry"]`` (:func:`pending`) the paper is read again to rewrite that library entry,
    which stays untouched until the new version has passed the gate. With ``cand["audit"]`` the entry is
    graded first and stays as it is if it is a faithful copy. If the paper allows no copy at all the entry
    stays too, graded low. A loose copy is built like any other and listed as loose (owner, 2027-01-02).
    """
    fetch = fetch or (lambda c: texts.read(c, paths, today))
    entry = cand.get("entry")
    rec = {"key": cand["key"], "date": today.isoformat(), "title": cand.get("title"), "model": model,
           "outcome": "error", "stage": "fetch", "id": None, "reason": "", "text_source": None,
           "extract_attempts": 0, "code_attempts": 0, "first_try_pass": None, "standard": STANDARD}
    if entry:
        rec["entry"] = entry
    old = json.loads((paths.strategies / entry / "meta.json").read_text(encoding="utf-8")) if entry else {}
    waited = waiting(read_jsonl(paths.runs)).get(cand["key"], {})
    if screen_llm and screen.applies(cand) and not waited and not entry:
        rec["stage"] = "screen"
        if reason := screen.run(cand, screen_llm):
            rec.update(outcome="rejected", reason=reason)
            return rec
        rec["stage"] = "fetch"
    if waited.get("draft"):               # read already; it was waiting for its minute data
        ex = extract.ExtractResult(**waited["draft"])
        ex.meta["id"] = extract.unique_id(ex.meta["id"], taken_ids(paths) - {entry})
        rec["text_source"] = waited.get("text_source")
        log("  goes on from the draft made before its minute data was collected")
    else:
        text, rec["text_source"] = fetch(cand)
        if text and len(text) > settings.MAX_PAPER_CHARS:
            rec["text_source"] += f", cut to the first {settings.MAX_PAPER_CHARS:,} of {len(text):,} characters"
        log(f"  text: {rec['text_source']}")
        if text is None and not allow_abstract:
            rec.update(outcome="no_text", reason=f"no free full text: looked up again after {settings.TEXT_RETRY_DAYS} days")
            return rec
        if cand.get("audit") and text and old.get("status") == "active":
            rec["stage"] = "audit"
            grade, why = audit.run(cand, old, text[:settings.MAX_PAPER_CHARS], check_llm or llm)
            log(f"  compared with the paper: {grade}. {why}")
            if grade in audit.CONFIDENCE:
                grade_entry(paths, entry, audit.CONFIDENCE[grade], today, why)
                rec.update(outcome="loose" if grade == "loose" else "published", id=entry, reason=f"{grade} copy: {why}")
                return rec
        rec["stage"] = "extract"
        ex = extract.run(cand, llm, text, rec["text_source"], today, taken_ids(paths), tickers,
                         siblings=siblings(paths, cand),
                         current=f"{old['name']}: {old['summary']}" if old else None, check_llm=check_llm)
    rec["extract_attempts"] = ex.attempts
    if ex.decision is None:
        rec.update(outcome="failed", reason=f"{ex.reason}: " + " | ".join(ex.problems)[:800])
        return rec
    if old.get("status") == "active" and ex.decision != "replicate":
        grade_entry(paths, entry, "low", today, ex.reason)
        rec.update(outcome="loose", stage="done", id=entry, reason=ex.reason)
        return rec
    if ex.decision == "reject":
        rec.update(outcome="rejected", reason=ex.reason)
        return rec

    meta = ex.meta
    if ex.decision == "replicate" and not str(rec["text_source"] or "").startswith("abstract"):
        meta["replication"]["compared"] = today.isoformat()
    if old.get("status") == "not_replicable" or old and same_market(old, meta):
        meta.update(id=entry, added=old["added"])     # the same entry, rewritten
    sid = rec["id"] = meta["id"]
    if ex.variants:
        rec["variants_queued"] = queue_variants(paths, cand, ex.variants, today)
        log(f"  queued {rec['variants_queued']} other strateg{'y' if rec['variants_queued'] == 1 else 'ies'} "
            "from this paper")
    if ex.decision == "replicate":
        # Loaded here, in the parent process (Alpaca needs the keys), so the generated code is
        # validated in child processes from the data on disk.
        instruments, intraday = list(meta.get("instruments") or []), meta.get("rebalance") == "I"
        if needs := data.missing_minutes(instruments) if intraday else []:
            since = waited.get("since") or today.isoformat()
            rec.update(stage="data", needs=needs, since=since)
            if gave_up(rec, today):
                rec.update(outcome="rejected", reason=f"no free minute data for {', '.join(needs)}: not collected "
                                                      f"within {settings.DATA_WAIT_DAYS} days")
            else:
                rec.update(outcome="deferred", draft=asdict(ex),
                           reason=f"waits until the data vault has collected the minute history of {', '.join(needs)}")
            return rec
        from_alpaca = [t for t in instruments
                       if uni.is_universe(t) or (intraday and cal.calendar_of_ticker(t) == cal.NYSE)]
        if from_alpaca and alpaca.api_keys() is None:
            rec.update(outcome="deferred", stage="data",
                       reason=f"{', '.join(from_alpaca[:5])}: waits until the Alpaca keys (APCA_API_KEY_ID / "
                              "APCA_API_SECRET_KEY) are set")
            return rec
        problems = data.prefetch(instruments, intraday)
        if problems:
            rec.update(outcome="error", stage="data", reason=f"data could not be loaded: {'; '.join(problems)}"[:1000])
            return rec
    work = paths.staging / sid
    if work.exists():
        shutil.rmtree(work)
    write_json(work / "meta.json", meta)

    cr = None
    if ex.decision == "replicate":
        rec["stage"] = "code"
        cr = coder.run(meta, ex.notes_for_coder, code_llm or llm, work, validator)
        rec.update(code_attempts=cr.attempts, first_try_pass=cr.first_try_passed)
        if not cr.passed:
            rec.update(outcome="failed", reason=cr.reason)
            keep_failed(paths, work, meta, cr.reason, cr.report, review_note(meta, cand, rec, ex, cr))
            return rec

    rec["stage"] = "gate"
    dest, before = paths.strategies / sid, paths.staging / f"{sid}.before"
    if dest.exists():
        if sid != entry:  # taken_ids() prevents this; never overwrite another entry
            rec.update(outcome="failed", reason=f"strategies/{sid} already exists")
            shutil.rmtree(work, ignore_errors=True)
            return rec
        shutil.move(str(dest), str(before))
    shutil.copytree(work, dest)
    ok = False
    try:
        ok, detail = gate(paths, sid, ex.decision == "replicate")
    finally:                          # an entry being rewritten comes back unless its new version passed
        if before.exists() and not ok:
            shutil.rmtree(dest, ignore_errors=True)
            shutil.move(str(before), str(dest))
    if not ok:
        if sid != entry:
            shutil.rmtree(dest, ignore_errors=True)
        reason = f"publish gate failed: {detail}"
        rec.update(outcome="failed", reason=reason[:1000])
        keep_failed(paths, work, meta, reason, cr.report if cr else None, review_note(meta, cand, rec, ex, cr))
        return rec
    shutil.rmtree(work, ignore_errors=True)
    shutil.rmtree(before, ignore_errors=True)
    if entry and sid != entry:
        retire(paths, entry, f"Replaced by {sid}, written from the whole paper, which trades another market.")
    rec.update(stage="done", outcome="published" if ex.decision == "replicate" else "not_replicable",
               reason=ex.reason)
    write_text(paths.review / f"{sid}.md", review_note(meta, cand, rec, ex, cr))
    return rec


# --------------------------------------------------------------------------- #
# after the batch
# --------------------------------------------------------------------------- #
def git_commit(paths: Paths, added: list[str], log: Log = print) -> bool:
    """Commit the pipeline's outputs (never ledger/). Returns True if a commit was made."""
    targets = ["strategies", "pipeline/queue", "pipeline/review"]
    subprocess.run(["git", "add", "-A", "--", *targets], cwd=str(paths.root), check=True)
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(paths.root))
    if staged.returncode == 0:
        log("nothing to commit")
        return False
    msg = f"pipeline: {', '.join(added)}" if added else "pipeline: queue update"
    subprocess.run(["git", "commit", "-m", msg], cwd=str(paths.root), check=True)
    log(f"committed: {msg}")
    return True


REGISTER_COLUMNS = ["processed", "outcome", "strategy_id", "title", "authors", "year", "venue", "link",
                    "variant", "key"]


def write_register(paths: Paths) -> int:
    """Rebuild pipeline/queue/papers.csv: one row per paper (or paper variant) processed or in the library.

    Built from runs.jsonl (latest attempt per key), candidates.jsonl (authors, venue, link) and
    strategies/*/meta.json (hand-written entries). UTF-8 with BOM so Excel shows accents. Returns the row count.
    """
    cands = {c["key"]: c for c in read_jsonl(paths.candidates)}
    latest: dict[str, dict] = {}
    for r in read_jsonl(paths.runs):
        if r.get("outcome") != "no_text":
            latest[r["key"]] = r
    rows, ids = [], set()
    for key, r in latest.items():
        c = cands.get(key, {})
        outcome = {"error": "error (retried later)",
                   "deferred": "waiting for data",
                   "retired": "retired (not in the full paper)",
                   "loose": "loose copy (the paper allows no faithful one)"}.get(r.get("outcome"), r.get("outcome"))
        ids.add(r.get("id"))
        rows.append({"processed": r.get("date"), "outcome": outcome, "strategy_id": r.get("id") or "",
                     "title": c.get("title") or r.get("title") or "", "authors": "; ".join(c.get("authors") or []),
                     "year": c.get("year") or "", "venue": c.get("journal") or c.get("source") or "",
                     "link": c.get("url") or (f"https://doi.org/{c['doi']}" if c.get("doi") else ""),
                     "variant": (c.get("variant") or "").split(":", 1)[0], "key": key})
    for p in sorted(paths.strategies.glob("*/meta.json")) if paths.strategies.exists() else []:
        try:
            meta = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if meta.get("id") in ids:
            continue
        paper = meta.get("paper") or {}
        rows.append({"processed": meta.get("added") or "", "outcome": f"in library ({meta.get('origin', '')})",
                     "strategy_id": meta.get("id", p.parent.name), "title": paper.get("title") or meta.get("name", ""),
                     "authors": "; ".join(paper.get("authors") or []), "year": paper.get("year") or "",
                     "venue": paper.get("journal") or "",
                     "link": paper.get("url") or (f"https://doi.org/{paper['doi']}" if paper.get("doi") else ""),
                     "variant": "", "key": ""})
    rows.sort(key=lambda r: (str(r["processed"]), r["title"]), reverse=True)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=REGISTER_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    paths.register.parent.mkdir(parents=True, exist_ok=True)
    paths.register.write_bytes(("﻿" + buf.getvalue()).encode("utf-8"))
    return len(rows)


def run_batch(paths: Paths | None = None, llm: LLM | None = None, limit: int | None = settings.DAILY_LIMIT,
              keys: list[str] | None = None, commit: bool = False,
              today: date | None = None, model: str | None = settings.MODEL, log: Log = print,
              allow_abstract: bool = False, backlog: bool = False,
              max_minutes: float | None = settings.MAX_RUN_MINUTES, shard: tuple[int, int] | None = None,
              **stage_overrides) -> list[dict]:
    """Process candidates until ``limit`` of them reached Claude. Returns their runs.jsonl records.

    Only new papers (:func:`is_new`) unless ``backlog`` is True or ``keys`` are given; the run
    never reaches back for older papers to fill ``limit``. ``limit=None`` takes every pending
    paper. ``shard`` = (k, n): only the k-th of n machines' share of the papers. No new paper is started after
    ``max_minutes``. Candidates skipped for lack of a free
    full text (``no_text``) do not count toward ``limit``. Each record carries ``seconds``, the time the paper took.
    """
    paths = paths or Paths.default()
    today = today or date.today()
    paper: dict = {}                  # the paper in progress, for the token log
    if llm is None:                   # one model per step (settings.EXTRACT_MODEL, MODEL)
        llm = ClaudeCLI(model=settings.EXTRACT_MODEL, effort=settings.EXTRACT_EFFORT)
        stage_overrides.setdefault("code_llm", ClaudeCLI(model=model, effort=settings.CODE_EFFORT))
        stage_overrides.setdefault("screen_llm", ClaudeCLI(model=settings.SCREEN_MODEL, effort=settings.SCREEN_EFFORT))
        stage_overrides.setdefault("check_llm", ClaudeCLI(model=settings.EXTRACT_MODEL, effort=settings.EXTRACT_EFFORT))
        for step, one in (("screen", stage_overrides["screen_llm"]), ("extract", llm),
                          ("check", stage_overrides["check_llm"]),
                          ("code", stage_overrides["code_llm"])):
            tokens.watch(one, paths, step, paper)
        model = f"screen {settings.SCREEN_MODEL}, extract {settings.EXTRACT_MODEL}, code {model}"
    queue = pending(paths, keys, backlog=backlog or bool(keys), today=today)
    if shard:
        queue = [c for c in queue if shard_of(texts.paper_key(c), shard[1]) == shard[0] - 1]
    if not queue:
        if backlog or keys:
            log("queue is empty: run `python -m pipeline discover` first")
        else:
            older = len(pending(paths, backlog=True, today=today))
            log(f"no new papers waiting; {older} older paper(s) in the backlog are processed only "
                f"with `--backlog`")
    records = []
    used = skipped = 0
    started = time.monotonic()
    while queue and (limit is None or used < limit):
        cand = queue.pop(0)
        if max_minutes is not None and (time.monotonic() - started) / 60 >= max_minutes:
            log(f"time budget of {max_minutes:g} minutes used: stopping; the rest stays queued")
            break
        total = used + 1 + len(queue) if limit is None else min(limit, used + 1 + len(queue))
        log(f"[{used + 1}/{total}] {cand['key']}: {cand.get('title', '')[:90]}")
        t0 = time.monotonic()
        paper["key"] = cand["key"]
        try:
            rec = process_one(cand, llm, paths, today, model=model, log=log, allow_abstract=allow_abstract,
                              **stage_overrides)
        except LLMError as exc:
            rec = {"key": cand["key"], "date": today.isoformat(), "title": cand.get("title"), "model": model,
                   "outcome": "error", "stage": "llm", "id": None, "reason": str(exc)[:800],
                   "seconds": round(time.monotonic() - t0)}
            append_jsonl(paths.runs, [rec])
            records.append(rec)
            log(f"  STOP: {exc}")
            break
        except Exception as exc:  # a pipeline bug must not lose the other candidates
            rec = {"key": cand["key"], "date": today.isoformat(), "title": cand.get("title"), "model": model,
                   "outcome": "error", "stage": "crash", "id": None,
                   "reason": f"{type(exc).__name__}: {exc} | {traceback.format_exc(limit=3)}"[:1500]}
        finally:
            shutil.rmtree(paths.staging, ignore_errors=True)
        rec["seconds"] = round(time.monotonic() - t0)
        append_jsonl(paths.runs, [rec])
        records.append(rec)
        if rec["outcome"] == "no_text":
            skipped += 1
        else:
            used += 1
        if not keys:
            queue = _same_paper_first(paths, cand, queue)
        log(f"  -> {rec['outcome']}{' ' + rec['id'] if rec.get('id') else ''}: {str(rec.get('reason', ''))[:200]}")
    if skipped:
        log(f"skipped {skipped} paper(s) without a free full text (no Claude calls)")
    write_register(paths)
    added = [r["id"] for r in records if r.get("outcome") in ("published", "not_replicable", "retired", "loose")]
    if commit:
        git_commit(paths, added, log)
    return records
