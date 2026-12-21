"""Stages 2-4 for the next few queued papers: extract, code, validate, publish.

Usage (from the repo root)::

    python -m pipeline process                 # next DAILY_LIMIT new papers, then rebuild results/
    python -m pipeline cycle                   # the scheduled run: pull, discover, every new paper, push
    python -m pipeline process --limit 1       # just one
    python -m pipeline process --backlog       # also older papers (the one-off bulk scan)
    python -m pipeline process --key arxiv:2401.01234
    python -m pipeline process --no-publish    # add strategies but do not rerun run.py / fixtures
    python -m pipeline process --commit        # also git-commit the outcome (CI uses this)

Per candidate:

1. Fetch the open full text in memory (fulltext.py).
2. extract.run: meta.json draft (decision replicate / not_replicable / reject).
3. replicate: coder.run writes strategy.py in pipeline/staging/<id>/ and validates it
   (up to CODE_REPAIR_ROUNDS repairs). not_replicable: no code.
4. Gate: the folder is copied to strategies/<id>/, then ``run.py --only <id>`` (dry run,
   exit 0) and the meta/strategy tests must pass. A failure moves the folder to
   pipeline/review/failed/<id>/ with status "failed" and the reason, so failed code never
   sits in strategies/ (the daily job runs the tests on everything there).
5. Every outcome is appended to pipeline/queue/runs.jsonl; a review note for the human
   check goes to pipeline/review/<id>.md.

After the batch, ``run.py`` rewrites results/ and ``npm run fixtures`` refreshes the site
fixtures. ledger/ is never touched: the next track.py run registers new strategies.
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
from datetime import date, timedelta
from pathlib import Path
from typing import Callable

from engine import alpaca, coinbase, dukascopy, forex
from engine import calendar as cal
from engine import universe as uni
from pipeline import coder, discover, extract, settings
from pipeline.coder import safe_env
from pipeline.fulltext import fetch_text
from pipeline.llm import LLM, ClaudeCLI, LLMError
from pipeline.store import (Paths, append_jsonl, library_identities, read_jsonl, record_identities,
                            write_json, write_text)

TERMINAL = {"published", "not_replicable", "rejected", "failed", "no_text"}
Gate = Callable[[Paths, str, bool], tuple[bool, str]]
Log = Callable[[str], None]

# time.monotonic() by which the whole cycle must be done (cycle.run sets it from --finish-minutes).
# run.py is cut short to fit, so a batch is still committed and pushed before GitHub ends the job.
FINISH_BY: float | None = None
FINISH_MARGIN_S = 300        # left after run.py for the fixtures, the commit and the push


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
    # "no_text" only counts as done while papers without open full text are being skipped.
    final = TERMINAL if settings.REQUIRE_FULL_TEXT else TERMINAL - {"no_text"}
    done, failures, last_fail = set(), {}, {}
    for r in runs:
        if r.get("outcome") == "failed":
            failures[r["key"]] = failures.get(r["key"], 0) + 1
            last_fail[r["key"]] = str(r.get("date") or "")
        elif r.get("outcome") in final:
            done.add(r["key"])
    retry_before = (today - timedelta(days=settings.FAILED_RETRY_DAYS)).isoformat()
    for k, n in failures.items():
        if n >= settings.MAX_FAILED_ATTEMPTS or last_fail[k] > retry_before:
            done.add(k)
    # A data download that failed (Alpaca, Coinbase, Dukascopy) is not the paper's fault: it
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


def pending(paths: Paths, keys: list[str] | None = None, backlog: bool = True,
            today: date | None = None) -> list[dict]:
    """Candidates still to process, best first (or exactly ``keys``, in that order).

    ``backlog=False`` keeps only new papers (:func:`is_new`). A failed paper comes back once
    (:func:`finished_keys`, judged on ``today``).
    """
    runs = read_jsonl(paths.runs)
    done = finished_keys(runs, today or date.today())
    # Intraday and index-universe papers wait (outcome "deferred") until the Alpaca keys are set.
    if alpaca.api_keys() is None:
        latest = {r["key"]: r.get("outcome") for r in runs}
        done |= {k for k, o in latest.items() if o == "deferred"}
    errors: dict[str, int] = {}
    for r in runs:
        if counts_as_error(r):
            errors[r["key"]] = errors.get(r["key"], 0) + 1
    cands = read_jsonl(paths.candidates)
    if keys:
        by_key = {c["key"]: c for c in cands}
        return [by_key[k] for k in keys if k in by_key]
    lib = library_identities(paths.strategies)
    out = [c for c in cands
           if c["key"] not in done
           and errors.get(c["key"], 0) < settings.MAX_ERRORS_PER_CANDIDATE
           and c.get("replicability") in settings.PROCESS_REPLICABILITY
           and not discover.is_junk(c)
           # a variant shares its paper's identity with the parent entry already in the library
           and (c.get("variant") or not (record_identities(c) & lib))
           # allocation and volatility-dial papers never count as new: they wait until everything else is done
           and (backlog or (is_new(c) and not _last(c)))]
    # Ranked with the current discover.priority, so ranking changes apply to the existing queue.
    # Classic pre-2010 papers (pipeline/classics.py) come after the whole backlog, and
    # allocation papers, then volatility-dial papers, after everything, classics included (_last).
    return sorted(out, key=lambda c: (_last(c), bool(c.get("classic")), -discover.priority(c),
                                      c.get("discovered") or ""))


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
    new = []
    for v in variants:
        key = f"{cand['key']}#{extract.slug(v['name'])[:60] or len(new) + 1}"
        if key in known:
            continue
        known.add(key)
        new.append(dict(cand, key=key, parent_key=cand["key"], discovered=today.isoformat(),
                        variant=f"{v['name']}: {v['description']}"))
    append_jsonl(paths.candidates, new)
    return len(new)


def taken_ids(paths: Paths) -> set[str]:
    """Ids already used in strategies/ (a retried paper may reuse the id of its failed attempt)."""
    return {p.name for p in paths.strategies.iterdir() if p.is_dir()} if paths.strategies.exists() else set()


# --------------------------------------------------------------------------- #
# gate (child processes, no secrets)
# --------------------------------------------------------------------------- #
def _tail(text: str, n: int = 1500) -> str:
    return text.strip()[-n:]


def default_gate(paths: Paths, sid: str, has_code: bool) -> tuple[bool, str]:
    """``run.py --only <id>`` must exit 0, then the meta tests and this strategy's tests must pass.

    Only the new strategy's synthetic-data tests run (BACKPAPERS_TEST_ONLY): the whole
    library's would take longer with every strategy published.
    """
    py = sys.executable
    steps = [[py, "run.py", "--only", sid],
             [py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_meta.py"]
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
        "Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.", "",
        f"- Sharpe: {rep.get('sharpe')}, annual return: {rep.get('annual_return')}, annual vol: {rep.get('annual_vol')}",
        f"- Where: {rep.get('source_note') or 'not given'}", "",
    ]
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
        "- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:",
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
                fetch: Callable[[dict], tuple[str | None, str]] = fetch_text,
                tickers: extract.TickerCheck = extract.check_tickers,
                validator: coder.Validator = coder.validate_subprocess,
                gate: Gate = default_gate, log: Log = print, allow_abstract: bool = False,
                code_llm: LLM | None = None) -> dict:
    """Run stages 2-4 for one candidate and return its runs.jsonl record (LLMError propagates).

    ``llm`` reads the paper (extract); ``code_llm`` (default: the same) writes strategy.py.
    Without open full text the candidate is recorded as ``no_text`` before any Claude call,
    unless ``allow_abstract`` or settings.REQUIRE_FULL_TEXT is off.
    """
    rec = {"key": cand["key"], "date": today.isoformat(), "title": cand.get("title"), "model": model,
           "outcome": "error", "stage": "fetch", "id": None, "reason": "", "text_source": None,
           "extract_attempts": 0, "code_attempts": 0, "first_try_pass": None}
    text, rec["text_source"] = fetch(cand)
    if text and len(text) > settings.MAX_PAPER_CHARS:
        rec["text_source"] += f", cut to the first {settings.MAX_PAPER_CHARS:,} of {len(text):,} characters"
    log(f"  text: {rec['text_source']}")
    if text is None and settings.REQUIRE_FULL_TEXT and not allow_abstract:
        rec.update(outcome="no_text", reason="no open full text; skipped before any Claude call "
                                              "(process --key <key> --allow-abstract to try from the abstract)")
        return rec

    rec["stage"] = "extract"
    ex = extract.run(cand, llm, text, rec["text_source"], today, taken_ids(paths), tickers)
    rec["extract_attempts"] = ex.attempts
    if ex.decision is None:
        rec.update(outcome="failed", reason=f"{ex.reason}: " + " | ".join(ex.problems)[:800])
        return rec
    if ex.decision == "reject":
        rec.update(outcome="rejected", reason=ex.reason)
        return rec

    meta, sid = ex.meta, ex.meta["id"]
    rec["id"] = sid
    if ex.variants:
        rec["variants_queued"] = queue_variants(paths, cand, ex.variants, today)
        log(f"  queued {rec['variants_queued']} other strateg{'y' if rec['variants_queued'] == 1 else 'ies'} "
            "from this paper")
    names = [t for t in meta.get("instruments") or [] if uni.is_universe(t)]
    if ex.decision == "replicate" and names:
        # Index universe (S&P 500): members' prices come from Alpaca (keys needed), downloaded
        # here in the parent process, so the generated code is validated from the cache.
        if alpaca.api_keys() is None:
            rec.update(outcome="deferred", stage="data",
                       reason=f"index universe {names[0]}: waits until the Alpaca keys (APCA_API_KEY_ID / "
                              "APCA_API_SECRET_KEY) are set")
            return rec
        failed = uni.prefetch(names)
        if failed:
            rec.update(outcome="error", stage="data", reason=f"index universe could not be loaded: {failed}")
            return rec
    instruments = list(meta.get("instruments") or [])
    if ex.decision == "replicate" and meta.get("rebalance") != "I" and instruments \
            and all(cal.is_forex(t) for t in instruments):
        # Daily forex: ECB and FRED data are downloaded here, once, in the parent process. A
        # download that hangs inside the validation child only shows up as a 15-minute timeout.
        why_not = forex.prefetch_daily()
        if why_not:
            rec.update(outcome="error", stage="data", reason=f"daily forex data could not be loaded: {why_not}")
            return rec
    if ex.decision == "replicate" and meta.get("rebalance") == "I":
        # Intraday: minute data is downloaded here, in the parent process (Alpaca needs the keys;
        # Coinbase crypto and Dukascopy forex need none, but a first download takes 10-40 minutes
        # per instrument), so the generated code is validated in child processes from the cache.
        instruments = list(meta.get("instruments") or [])
        if instruments and all(cal.is_crypto(t) for t in instruments):
            failed = coinbase.prefetch(instruments)
            if failed:
                rec.update(outcome="error", stage="data", reason=f"Coinbase minute data download failed for {failed}")
                return rec
        elif instruments and all(cal.is_forex(t) for t in instruments):
            failed = dukascopy.prefetch(instruments)
            if failed:
                rec.update(outcome="error", stage="data", reason=f"Dukascopy minute data download failed for {failed}")
                return rec
        else:
            if alpaca.api_keys() is None:
                rec.update(outcome="deferred", stage="data",
                           reason="intraday strategy: waits until the Alpaca keys (APCA_API_KEY_ID / "
                                  "APCA_API_SECRET_KEY) are set")
                return rec
            why: dict[str, str] = {}
            failed = alpaca.prefetch(instruments, errors=why)
            if failed:
                rec.update(outcome="error", stage="data",
                           reason=f"Alpaca minute data download failed for {failed}: {'; '.join(why.values())[:500]}")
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
    dest = paths.strategies / sid
    if dest.exists():  # taken_ids() prevents this; never overwrite a library folder
        rec.update(outcome="failed", reason=f"strategies/{sid} already exists")
        shutil.rmtree(work, ignore_errors=True)
        return rec
    shutil.copytree(work, dest)
    ok, detail = gate(paths, sid, ex.decision == "replicate")
    if not ok:
        shutil.rmtree(dest, ignore_errors=True)
        reason = f"publish gate failed: {detail}"
        rec.update(outcome="failed", reason=reason[:1000])
        keep_failed(paths, work, meta, reason, cr.report if cr else None, review_note(meta, cand, rec, ex, cr))
        return rec
    shutil.rmtree(work, ignore_errors=True)
    rec.update(stage="done", outcome="published" if ex.decision == "replicate" else "not_replicable",
               reason=ex.reason)
    write_text(paths.review / f"{sid}.md", review_note(meta, cand, rec, ex, cr))
    return rec


# --------------------------------------------------------------------------- #
# after the batch
# --------------------------------------------------------------------------- #
def prefetch_library(paths: Paths, log: Log = print) -> None:
    """Bring the minute-data and index-universe caches up to date (Alpaca needs the keys).

    run.py then runs without keys (child process) and reads the cache only.
    """
    from engine import loader, report

    entries = loader.discover(paths.strategies)
    tickers = report.required_intraday_tickers(entries)
    crypto = [t for t in tickers if cal.is_crypto(t)]
    fx = [t for t in tickers if cal.is_forex(t)]
    stocks = [t for t in tickers if not cal.is_crypto(t) and not cal.is_forex(t)]
    failed = coinbase.prefetch(crypto) if crypto else []
    failed += dukascopy.prefetch(fx) if fx else []
    if stocks and alpaca.api_keys() is not None:
        failed += alpaca.prefetch(stocks)
    names = sorted({t for t in report.required_tickers(entries) if uni.is_universe(t)})
    if names and alpaca.api_keys() is not None:
        failed += uni.prefetch(names)
    if failed:
        log(f"data download failed for {failed}; run.py uses the cached data")


def rebuild_results(paths: Paths, log: Log = print) -> bool:
    """``run.py`` (rewrites results/) and ``npm run fixtures`` (site/fixtures). Returns True if both ran.

    run.py reuses the backtests of unchanged strategies (engine/report.py: run_library), so
    after the first batch of a run only the new strategies are backtested. If it still takes
    longer than settings.RESULTS_TIMEOUT_S, results/ stays as it was and the next rebuild
    (next batch, or the daily run) brings it up to date. The fixtures are refreshed either way:
    they only copy strategies/*/meta.json, and CI fails if they lag behind the strategies.
    run.py also stops in time for the cycle to finish by FINISH_BY.
    """
    timeout = float(settings.RESULTS_TIMEOUT_S)
    if FINISH_BY is not None:
        timeout = min(timeout, FINISH_BY - time.monotonic() - FINISH_MARGIN_S)
    ran = False
    if timeout < 60:
        log("no time left for run.py before the cycle must finish; results/ is rebuilt next time")
    else:
        try:
            proc = subprocess.run([sys.executable, "run.py"], cwd=str(paths.root), capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=timeout, env=safe_env())
            ran = proc.returncode == 0
            log(f"run.py exited {proc.returncode}")
            if not ran:
                log(_tail(proc.stdout + proc.stderr, 800))
        except subprocess.TimeoutExpired:
            log(f"run.py did not finish within {timeout:.0f} s; results/ is rebuilt next time")
            subprocess.run(["git", "checkout", "--", "results"], cwd=str(paths.root), capture_output=True)
    npm = shutil.which("npm")
    if npm is None:
        log("npm not found: run `cd site; npm run fixtures` before committing (CI checks the fixtures)")
        return False
    fx = subprocess.run([npm, "run", "fixtures"], cwd=str(paths.root / "site"), capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=600, env=safe_env())
    log(f"npm run fixtures exited {fx.returncode}")
    return ran and fx.returncode == 0


def git_commit(paths: Paths, added: list[str], log: Log = print) -> bool:
    """Commit the pipeline's outputs (never ledger/). Returns True if a commit was made."""
    targets = ["strategies", "results", "site/fixtures", "pipeline/queue", "pipeline/review"]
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
                   "deferred": "waiting for Alpaca keys (intraday)"}.get(r.get("outcome"), r.get("outcome"))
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
              keys: list[str] | None = None, publish: bool = True, commit: bool = False,
              today: date | None = None, model: str | None = settings.MODEL, log: Log = print,
              allow_abstract: bool = False, backlog: bool = False,
              max_minutes: float | None = settings.MAX_RUN_MINUTES, **stage_overrides) -> list[dict]:
    """Process candidates until ``limit`` of them reached Claude. Returns their runs.jsonl records.

    Only new papers (:func:`is_new`) unless ``backlog`` is True or ``keys`` are given; the run
    never reaches back for older papers to fill ``limit``. ``limit=None`` takes every pending
    paper. No new paper is started after ``max_minutes``. Candidates skipped for lack of open
    full text (``no_text``) do not count toward ``limit``; at most settings.MAX_SKIPS_PER_RUN are
    skipped per run. Each record carries ``seconds``, the time the paper took.
    """
    paths = paths or Paths.default()
    today = today or date.today()
    if llm is None:                   # one model per step (settings.EXTRACT_MODEL, MODEL)
        llm = ClaudeCLI(model=settings.EXTRACT_MODEL)
        stage_overrides.setdefault("code_llm", ClaudeCLI(model=model))
        model = f"extract {settings.EXTRACT_MODEL}, code {model}"
    queue = pending(paths, keys, backlog=backlog or bool(keys), today=today)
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
    for cand in queue:
        if (limit is not None and used >= limit) or skipped >= settings.MAX_SKIPS_PER_RUN:
            break
        if max_minutes is not None and (time.monotonic() - started) / 60 >= max_minutes:
            log(f"time budget of {max_minutes:g} minutes used: stopping; the rest stays queued")
            break
        total = len(queue) if limit is None else min(limit, len(queue))
        log(f"[{used + 1}/{total}] {cand['key']}: {cand.get('title', '')[:90]}")
        t0 = time.monotonic()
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
        log(f"  -> {rec['outcome']}{' ' + rec['id'] if rec.get('id') else ''}: {str(rec.get('reason', ''))[:200]}")
    if skipped:
        log(f"skipped {skipped} paper(s) without open full text (no Claude calls)")
    write_register(paths)
    added = [r["id"] for r in records if r.get("outcome") in ("published", "not_replicable")]
    if added and publish:
        prefetch_library(paths, log)
        rebuild_results(paths, log)
    if commit:
        git_commit(paths, added, log)
    return records
