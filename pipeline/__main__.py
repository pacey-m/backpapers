"""Command line for the AI paper-ingestion pipeline (Milestone 2).

From the repo root::

    python -m pipeline discover [--backfill] [--dry-run]   # find papers (no AI)
    python -m pipeline add <arXiv id | DOI>                # queue one specific paper
    python -m pipeline classics                            # queue the pre-2010 classics (processed last)
    python -m pipeline process [--limit N] [--key KEY] [--commit] [--model M]
    python -m pipeline cycle [--backlog N] [--limit N] [--max-minutes M]   # the scheduled run: pull, discover, all new papers, push
    python -m pipeline texts                               # look for free full texts (no AI)
    python -m pipeline status                              # funnel metrics and queue size
    python -m pipeline doctor [--live]                     # check the setup (--live: one tiny Claude call)
    python -m pipeline setup-token                         # make the CLAUDE_CODE_OAUTH_TOKEN for GitHub
    python -m pipeline review <id> --match yes|no [--note TEXT]   # record a human check

See pipeline/README.md.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import urllib.parse
from datetime import date

from pipeline import discover, metrics, process, settings
from pipeline.store import (HttpError, Paths, append_jsonl, candidate_key, http_get, norm_arxiv, norm_doi,
                            read_jsonl)


def cmd_add(paths: Paths, ident: str) -> int:
    """Queue one paper by arXiv id or DOI, bypassing the keyword filter."""
    is_doi = ident.strip().lower().startswith(("10.", "doi:", "https://doi.org/", "http://doi.org/"))
    doi = norm_doi(ident) if is_doi else None
    try:
        if doi:
            url = f"{settings.OPENALEX_API}/doi:{urllib.parse.quote(doi, safe='/')}"
            if settings.OPENALEX_API_KEY:
                url += f"?api_key={settings.OPENALEX_API_KEY}"
            recs = discover.parse_openalex({"results": [json.loads(http_get(url))]})
        else:
            aid = norm_arxiv(ident)
            url = f"{settings.ARXIV_API}?{urllib.parse.urlencode({'id_list': aid, 'max_results': 1})}"
            recs = discover.parse_arxiv(http_get(url))
    except (HttpError, ValueError) as exc:
        print(f"could not fetch {ident}: {exc}")
        return 1
    if not recs or not recs[0].get("title"):
        print(f"no paper found for {ident}")
        return 1
    rec = recs[0]
    key = candidate_key(rec)
    known = {c["key"] for c in read_jsonl(paths.candidates)}
    if key in known:
        print(f"{key} is already queued; process it with: python -m pipeline process --key {key}")
        return 0
    a = discover.assess(rec["title"], rec.get("abstract", ""))
    cand = dict(rec, key=key, discovered=date.today().isoformat(), added_by_hand=True, priority=100.0,
                **{k: a[k] for k in ("keep_hits", "free_hits", "not_free_hits", "hard_hits", "title_hits",
                                     "replicability")})
    append_jsonl(paths.seen, [{"key": key, "doi": rec.get("doi"), "arxiv_id": rec.get("arxiv_id"),
                               "title": rec["title"], "source": rec["source"], "kept": True,
                               "reason": "added by hand", "replicability": a["replicability"],
                               "date": cand["discovered"]}])
    append_jsonl(paths.candidates, [cand])
    print(f"queued {key}: {rec['title']} ({a['replicability']})")
    print(f"process it now with: python -m pipeline process --key {key}")
    return 0


def cmd_review(paths: Paths, sid: str, match: str, note: str) -> int:
    """Append a human verdict to pipeline/queue/human_reviews.jsonl."""
    if not (paths.strategies / sid / "meta.json").exists():
        print(f"no strategy {sid!r} in strategies/")
        return 1
    ok = match == "yes"
    append_jsonl(paths.human_reviews, [{"id": sid, "date": date.today().isoformat(), "matches_paper": ok,
                                        "note": note}])
    print(f"recorded: {sid} {'matches' if ok else 'does NOT match'} the paper")
    if ok:
        print(f"if you have not already: set \"verified\": true in strategies/{sid}/meta.json")
    else:
        print(f"fix strategies/{sid}/strategy.py and meta.json (or set status 'retired' with a status_reason); "
              "track.py starts a new ledger version for changed code")
    return 0


def cmd_doctor(paths: Paths, live: bool, model: str | None) -> int:
    """Check the setup. With --live, one tiny Claude call checks the login (uses a little quota)."""
    import subprocess

    from pipeline.llm import ClaudeCLI, LLMError, find_claude

    ok = True
    exe = find_claude(settings.CLAUDE_BIN)
    if exe:
        try:
            ver = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
        except (OSError, subprocess.TimeoutExpired) as exc:
            ver = f"(could not run: {exc})"
        print(f"[ OK ] Claude Code CLI: {exe} {ver}")
    else:
        ok = False
        print("[FAIL] Claude Code CLI not found. Install it (https://code.claude.com/docs/en/setup) or the "
              "Claude Code extension for VS Code, then run `claude` once and log in.")
    try:
        import pypdf  # noqa: F401
        print("[ OK ] pypdf installed (arXiv/open-access PDFs can be read)")
    except ImportError:
        print("[WARN] pypdf missing: pip install -r requirements.txt (only arXiv HTML and abstracts will be used)")
    from engine import alpaca
    print(f"[{' OK ' if alpaca.api_keys() else 'WARN'}] Alpaca keys "
          + ("set (intraday and S&P 500 strategies can be processed)" if alpaca.api_keys() else
             "not set: intraday and S&P 500 papers wait as 'deferred' (README, 'Alpaca data')"))
    from engine import futures
    print(f"[{' OK ' if futures.available() else 'WARN'}] futures data "
          + (f"found in {futures.data_dir()} (Claude may use futures)" if futures.available() else
             f"not found in {futures.data_dir()}: futures papers get ETF proxies (README, 'Futures')"))
    print(f"[ OK ] queue: {len(read_jsonl(paths.candidates))} candidates, {len(process.pending(paths))} waiting; "
          f"model {model or 'CLI default'}; OpenAlex key {'set' if settings.OPENALEX_API_KEY else 'not set (optional)'}")
    if live and exe:
        try:
            answer = ClaudeCLI(model=model)("Reply with exactly the word OK.", "Say OK.")
            print(f"[ OK ] live call answered: {answer.strip()[:40]!r}")
        except LLMError as exc:
            ok = False
            print(f"[FAIL] live call: {exc}")
    elif exe:
        print("[ -- ] login not tested (add --live to send one tiny test message to Claude)")
    return 0 if ok else 1


def cmd_setup_token() -> int:
    """Run ``claude setup-token`` (interactive) with whichever claude program find_claude picks."""
    import subprocess

    from pipeline.llm import INSTALL_HINT, find_claude

    exe = find_claude(settings.CLAUDE_BIN)
    if not exe:
        print(f"Claude Code CLI not found. {INSTALL_HINT}")
        return 1
    print(f"running: {exe} setup-token")
    print("Copy the token it prints into the GitHub secret CLAUDE_CODE_OAUTH_TOKEN. Treat it like a password.\n")
    return subprocess.run([exe, "setup-token"]).returncode


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(prog="python -m pipeline", description="Backpapers AI paper ingestion")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="find new papers on arXiv and OpenAlex (no AI)")
    d.add_argument("--backfill", action="store_true", help="most-cited OpenAlex works since 2010 (run once)")
    d.add_argument("--dry-run", action="store_true", help="fetch and filter, write nothing")
    d.add_argument("--source", choices=["arxiv", "openalex", "ssrn"], action="append", help="limit to one source")
    d.add_argument("--requeue-skipped", action="store_true",
                   help="queue papers held back earlier for needing non-free data (fetches them again)")
    a = sub.add_parser("add", help="queue one paper by arXiv id or DOI")
    a.add_argument("ident")
    sub.add_parser("classics", help="queue the classic pre-2010 papers in pipeline/classics.csv "
                                    "(processed after the backlog)")
    p = sub.add_parser("process", help="extract, code, validate and publish queued papers (uses Claude)")
    p.add_argument("--limit", type=int, default=settings.DAILY_LIMIT)
    p.add_argument("--key", action="append", help="process this candidate key (repeatable)")
    p.add_argument("--commit", action="store_true", help="git-commit the outputs (CI)")
    p.add_argument("--model", default=settings.MODEL, help=f"model for claude --model (default {settings.MODEL})")
    p.add_argument("--allow-abstract", action="store_true",
                   help="also send papers without open full text to Claude (abstract only)")
    p.add_argument("--backlog", action="store_true",
                   help=f"also process old papers: published more than {settings.NEW_PAPERS_DAYS} days before "
                        "they were found (bulk scan)")
    p.add_argument("--max-minutes", type=float, default=settings.MAX_RUN_MINUTES,
                   help="start no new paper after this many minutes")
    c = sub.add_parser("cycle", help="the scheduled run: pull, discover, every new paper, then the backlog, "
                                     "commit and push (pipeline/README.md)")
    c.add_argument("--limit", type=int, default=None, help="at most this many new papers (default: all of them)")
    c.add_argument("--backlog", type=int, default=0, metavar="N",
                   help="then up to N older papers from the backlog (default 0)")
    c.add_argument("--no-push", action="store_true", help="no git pull or push (commits stay in this folder)")
    c.add_argument("--max-minutes", type=float, default=None,
                   help="start no paper after this many minutes (default: no limit)")
    c.add_argument("--model", default=settings.MODEL, help=f"model for claude --model (default {settings.MODEL})")
    c.add_argument("--shard", metavar="K/N", help="only this machine's share of the papers (pipeline.yml)")
    c.add_argument("--anywhere", action="store_true",
                   help="run even if pipeline/host.txt names the other host (GitHub vs this computer)")
    h = sub.add_parser("host", help="show or switch where the scheduled work runs: github or pc (pipeline/host.py)")
    h.add_argument("target", nargs="?", choices=["github", "pc"])
    dl = sub.add_parser("daily", help="the PC's daily run (track.py, commit, publish); used when the host is pc")
    dl.add_argument("--force", action="store_true", help="run even if the host is github")
    tx = sub.add_parser("texts", help="look for free full texts of the papers that lack one (no AI)")
    tx.add_argument("--max-minutes", type=float, default=None)
    tx.add_argument("--limit", type=int, default=None, help="at most this many papers")
    tx.add_argument("--push", action="store_true",
                    help="the scheduled run (texts.yml): also search the web with Claude, and push what was found")
    sub.add_parser("status", help="funnel metrics")
    tk = sub.add_parser("tokens", help="Claude tokens used, per step and model")
    tk.add_argument("--since", default="", help="only calls on or after this day (YYYY-MM-DD)")
    dr = sub.add_parser("doctor", help="check the setup (Claude CLI, pypdf, data, queue)")
    dr.add_argument("--live", action="store_true", help="also send one tiny test message to Claude")
    dr.add_argument("--model", default=settings.MODEL)
    sub.add_parser("setup-token", help="make the CLAUDE_CODE_OAUTH_TOKEN for GitHub Actions (claude setup-token)")
    r = sub.add_parser("review", help="record a human check of an AI-generated strategy")
    r.add_argument("id")
    r.add_argument("--match", choices=["yes", "no"], required=True, help="does the code match the paper?")
    r.add_argument("--note", default="")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    paths = Paths.default()

    if args.cmd == "discover":
        if args.requeue_skipped:
            discover.requeue_skipped(paths)
            return 0
        sources = tuple(args.source) if args.source else ("arxiv", "openalex", "ssrn")
        discover.run(paths, backfill=args.backfill, sources=sources, dry_run=args.dry_run)
        return 0
    if args.cmd == "add":
        return cmd_add(paths, args.ident)
    if args.cmd == "classics":
        from pipeline import classics
        classics.queue(paths)
        return 0
    if args.cmd == "process":
        recs = process.run_batch(paths, limit=args.limit, keys=args.key, commit=args.commit, model=args.model or None,
                                 allow_abstract=args.allow_abstract, backlog=args.backlog,
                                 max_minutes=args.max_minutes)
        print()
        print(metrics.report(paths))
        return 1 if any(r.get("stage") in ("llm", "crash") for r in recs) else 0
    if args.cmd == "cycle":
        from pipeline import cycle
        return cycle.main(limit=args.limit, backlog=args.backlog, do_push=not args.no_push,
                          model=args.model or None, max_minutes=args.max_minutes, anywhere=args.anywhere,
                          shard=tuple(int(x) for x in args.shard.split("/")) if args.shard else None)
    if args.cmd == "host":
        from pipeline import host
        if args.target is None:
            print(f"scheduled work runs on: {host.current()}  (switch: python -m pipeline host github|pc)")
            return 0
        return host.switch(args.target)
    if args.cmd == "daily":
        from pipeline import host
        return host.daily(force=args.force)
    if args.cmd == "texts":
        from pipeline import cycle, texts
        if args.push:
            return cycle.find_texts(paths, max_minutes=args.max_minutes or 300)
        texts.look(paths, process.without_text(paths)[:args.limit], max_minutes=args.max_minutes)
        print(texts.report(paths))
        return 0
    if args.cmd == "tokens":
        from pipeline import tokens
        print(tokens.report(Paths.default(), args.since))
        return 0
    if args.cmd == "status":
        print(metrics.report(paths))
        return 0
    if args.cmd == "doctor":
        return cmd_doctor(paths, args.live, args.model or None)
    if args.cmd == "setup-token":
        return cmd_setup_token()
    if args.cmd == "review":
        return cmd_review(paths, args.id, args.match, args.note)
    return 2


if __name__ == "__main__":
    sys.exit(main())
