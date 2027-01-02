"""Pipeline settings (Milestone 2). Engine settings stay in engine/config.py.

Environment variables override a few of these so CI and local runs can differ
without code changes:

* ``BACKPAPERS_MODEL``    model for the code step, ``claude --model`` (default below)
* ``BACKPAPERS_EXTRACT_MODEL``  model for reading the paper (extract step; default below)
* ``BACKPAPERS_SCREEN_MODEL``   model for the first look at title and abstract (default below)
* ``BACKPAPERS_CLAUDE``   path or name of the Claude Code CLI (default ``claude``)
* ``OPENALEX_API_KEY``    optional free OpenAlex key (https://openalex.org/settings/api).
  Without it, OpenAlex shares one small daily budget per IP address.
"""
from __future__ import annotations

import os

from engine import config

ROOT = config.ROOT
PIPELINE_DIR = ROOT / "pipeline"
QUEUE_DIR = PIPELINE_DIR / "queue"          # candidates.jsonl, seen.jsonl, runs.jsonl, human_reviews.jsonl
REVIEW_DIR = PIPELINE_DIR / "review"        # <id>.md notes for human review; failed/<id>/ kept for review
STAGING_DIR = PIPELINE_DIR / "staging"      # work folders while a candidate is processed (gitignored)
PROMPTS_DIR = PIPELINE_DIR / "prompts"

# --------------------------------------------------------------------------- #
# Claude (headless Claude Code CLI, uses the Pro subscription)
# --------------------------------------------------------------------------- #
# One model and effort per step (owner, 2026-12-24: nothing above Sonnet, medium or high effort,
# Haiku for the simple part). The screen only has to spot papers that plainly hold no trading rule;
# reading a paper into meta.json is medium work; strategy.py must be exactly right: high effort.
SCREEN_MODEL = os.environ.get("BACKPAPERS_SCREEN_MODEL", "claude-haiku-5-5")
SCREEN_EFFORT = "medium"   # caught 31% of rejects against 25% on low (250 known papers, 2026-12-24)
SCREEN_MIN_ABSTRACT_CHARS = 300  # a shorter abstract says too little to reject on
EXTRACT_MODEL = os.environ.get("BACKPAPERS_EXTRACT_MODEL", "claude-sonnet-5-6")
EXTRACT_EFFORT = "high"     # also the second reading and the audit: most mistakes were in the rules, not in the code
MODEL = os.environ.get("BACKPAPERS_MODEL", "claude-sonnet-5-6")                       # code step
CODE_EFFORT = "high"
CLAUDE_BIN = os.environ.get("BACKPAPERS_CLAUDE", "claude")
CLAUDE_TIMEOUT_S = 1200          # one call (a long paper can take several minutes)

# --------------------------------------------------------------------------- #
# processing budget
# --------------------------------------------------------------------------- #
# Candidates sent to Claude per `python -m pipeline process` run (`--limit` overrides). The
# scheduled `cycle` on the owner's computer has no limit: it takes every new paper. Volume
# matters (few strategies survive out of sample), and a run stops cleanly when the subscription's
# usage limit is hit: the paper in progress stays queued for the next run.
# It is also the cycle's batch size: it commits and pushes after every batch, so an interrupted
# run loses at most this many papers.
DAILY_LIMIT = 10
# New papers only: by default `process` and `cycle` take only NEW papers: those published at most
# NEW_PAPERS_DAYS days before discovery first found them (plus papers queued by hand with
# `python -m pipeline add`). "New" is fixed when a paper is found, so a new paper stays new until it
# is processed: a computer that was off or a usage limit delays it but never drops it. The window
# is a month because OpenAlex lists many journal papers 1-4 weeks after their publication date
# (measured 2026-12-06: half of them more than 7 days late). Papers from the one-off backfill (most
# cited since 2010) are old, i.e. the backlog, processed only on request (`cycle --backlog`,
# `process --backlog`, or the "backlog" box when running the GitHub workflow by hand).
NEW_PAPERS_DAYS = 30
# A failed paper (the code never passed validation, or an engine limitation) is tried once more,
# this many days after its failure, so engine fixes made in between can let it through.
FAILED_RETRY_DAYS = 7
MAX_FAILED_ATTEMPTS = 2
# `process` stops starting new papers after this many minutes (`--max-minutes` overrides), so a
# long run ends cleanly before GitHub's 6-hour job timeout. `cycle` (on a computer) has no budget.
MAX_RUN_MINUTES = 270
META_REPAIR_ROUNDS = 2           # extra extract calls when the meta.json draft is invalid
CODE_REPAIR_ROUNDS = 3           # extra code calls after a failed validation (pipeline/README.md)
MAX_ERRORS_PER_CANDIDATE = 3     # a candidate that errors this often is marked failed
# A paper whose data download failed (not the paper's fault; 2026-12-09/11 two papers were lost
# this way) is retried this many days later, at most MAX_DATA_ERRORS times in all.
DATA_RETRY_DAYS = 2
MAX_DATA_ERRORS = 6
# A paper whose minute history the data vault lacks waits (outcome "deferred") while the vault's
# nightly run collects it. If it is still not there after this many days, no free source has it and
# the paper is rejected.
DATA_WAIT_DAYS = 30
# Which discover tags are queued and processed. likely_not_free papers (CRSP stocks, intraday...)
# are queued too, because Claude can often test their idea with ETF proxies (country, sector or
# factor ETFs) at low confidence; their lower priority puts them after the free-data papers.
PROCESS_REPLICABILITY = ("likely_free", "unknown", "likely_not_free")
QUEUE_NOT_FREE = True

# A paper that tests several distinct strategies (different signals, not parameter tweaks) gets
# up to this many extra queue entries, one per strategy, each turned into its own library entry.
MAX_VARIANTS_PER_PAPER = 3

# A strategy is written from the whole paper, never from its abstract alone (owner, 2026-12-28: "the
# edge is in the details and we need to trust real researchers as opposed to AI"). Free copies are
# looked for in pipeline/texts.py; a paper without one waits, at no cost in Claude usage, and is looked
# up again after this many days. `process --key K --allow-abstract` overrides it for one paper.
TEXT_RETRY_DAYS = 30
# Papers the catalogues know no copy of are searched for on the web by Claude (texts.look_web), once
# every WEB_RETRY_DAYS. Measured 2027-01-01 on 40 such papers: links for 21, 2 cents each at API prices.
WEB_MODEL = os.environ.get("BACKPAPERS_WEB_MODEL", "claude-haiku-5-5")
WEB_EFFORT = "low"
WEB_TIMEOUT_S = 180
WEB_PER_RUN = 1000
WEB_RETRY_DAYS = 180
MIN_TEXT_CHARS = 10_000         # less than this is a preview or a cover page, not a paper
TEXT_TIMEOUT_S = 60

# Paper text sent to Claude. Longer texts are cut at this many characters and the
# review note says so (references and appendices are usually what gets cut).
MAX_PAPER_CHARS = 400_000       # about 100,000 tokens: all but books and the longest theses fit whole

# Reported paper statistics proposed by the AI go to the review note, not meta.json,
# because the site treats meta.paper.reported as checked (CLAUDE.md rule 6). Set True
# only if you accept AI-extracted figures (they are then labelled as AI-extracted).
ALLOW_AI_REPORTED_STATS = False

# Instruments priced from this date give a backtest from OOS_START (warm-up before it, with
# room for a lookback of about one year); the extract prompt asks for these first.
TICKER_HISTORY_FROM = "2016-06-01"
# Crypto pairs: Yahoo's history of most older coins starts on this date (BTC-USD and LTC-USD go
# back to 2014), which leaves ~50 days of warm-up before OOS_START on the 24/7 calendar.
CRYPTO_TICKER_HISTORY_FROM = "2017-11-09"
# A younger instrument is allowed when no older one fits: the strategy's backtest then starts
# late (engine/backtest.py report_start). It must be priced at least config.MIN_BACKTEST_YEARS
# plus this many years (room for the warm-up) before today. Checked right after extraction.
LATE_START_WARMUP_YEARS = 1

# --------------------------------------------------------------------------- #
# subprocess limits (generated code runs in a child process with a timeout)
# --------------------------------------------------------------------------- #
VALIDATE_TIMEOUT_S = 900
# A new strategy's whole backtest must finish in half the time the daily run allows it (pipeline/check_code.py).
MAX_BACKTEST_S = config.STRATEGY_TIMEOUT_S / 2
GATE_TIMEOUT_S = 1800
# Never passed to child processes that run generated code.
SECRET_ENV_VARS = ("GITHUB_TOKEN", "GH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY",
                   "ANTHROPIC_AUTH_TOKEN", "OPENALEX_API_KEY", "ACTIONS_RUNTIME_TOKEN",
                   "ACTIONS_ID_TOKEN_REQUEST_TOKEN", "CLOUDFLARE_API_TOKEN",
                   "APCA_API_KEY_ID", "APCA_API_SECRET_KEY", "VAULT_TOKEN", "VAULT_SSH_KEY",
                   "DATABENTO_API_KEY")

# --------------------------------------------------------------------------- #
# discovery (no AI)
# --------------------------------------------------------------------------- #
HTTP_TIMEOUT_S = 60
USER_AGENT = "backpapers-pipeline/1.0 (personal research library)"
ARXIV_API = "https://export.arxiv.org/api/query"
# q-fin.RM (risk management) was tried on 2026-12-06: mostly insurance, credit and VaR papers.
ARXIV_CATEGORIES = ["q-fin.PM", "q-fin.TR", "q-fin.ST", "q-fin.CP", "q-fin.GN"]
ARXIV_MAX_RESULTS = 200          # papers per arXiv API call (one page)
# Each run pages back until it reaches papers submitted DISCOVER_DAYS ago (or this many pages),
# so a computer that was off for weeks misses nothing.
ARXIV_MAX_PAGES = 8
DISCOVER_DAYS = 35               # how far back each discovery run looks (arXiv and OpenAlex)

OPENALEX_API = "https://api.openalex.org/works"
OPENALEX_API_KEY = os.environ.get("OPENALEX_API_KEY") or None
OPENALEX_SUBFIELD = "2003"       # OpenAlex subfield "Finance"
OPENALEX_TYPES = "article|preprint"
OPENALEX_PER_PAGE = 100
OPENALEX_DAILY_PAGES = 5         # daily run: pages per query (each query has < 100 works a month)
# Each query is one OpenAlex request per page (title-and-abstract search, all words). Taking every
# finance work instead (~110 a day) was measured on 2026-12-06: the cheap filter would keep ~34 a
# day, mostly papers with no trading rule, so the queries cover the strategy families instead.
OPENALEX_QUERIES = [
    "trading strategy", "anomaly", "momentum", "asset allocation", "market timing",
    "return predictability", "carry trade", "trend following", "volatility timing",
    "factor investing", "seasonality returns", "tactical allocation",
    "pairs trading", "mean reversion", "statistical arbitrage", "technical analysis", "trading rules",
    "reversal returns", "calendar anomaly", "day of the week effect", "volatility risk premium",
    "cryptocurrency returns", "exchange rate predictability", "stock return predictability",
    "overnight returns", "sentiment returns", "excess returns portfolio", "backtest",
]
# SSRN, through Crossref (SSRN registers every paper's DOI, title and abstract there: ~270 papers a
# day across all subjects, of which OpenAlex lists ~10%). Metadata only; SSRN itself is never
# scraped and its PDFs are never downloaded (CLAUDE.md rule 5), so SSRN papers go to Claude as
# abstracts. SSRN has no subject data, so a paper needs at least SSRN_MIN_STRONG_TERMS of
# discover.STRONG_TERMS (measured 2026-12-06: ~6 papers a day, nearly all finance).
CROSSREF_SSRN_API = "https://api.crossref.org/prefixes/10.2139/works"
CROSSREF_ROWS = 1000
SSRN_MIN_STRONG_TERMS = 2
# Ranked up (order only, never a filter): papers from these journals, SSRN and arXiv come before
# papers from smaller journals when the Claude usage limit means not everything is done at once.
TOP_JOURNALS = [
    "journal of finance", "journal of financial economics", "review of financial studies",
    "journal of financial and quantitative analysis", "review of finance", "management science",
    "financial analysts journal", "journal of portfolio management", "journal of empirical finance",
    "journal of banking", "journal of financial markets", "critical finance review",
    "review of asset pricing studies", "journal of financial econometrics", "quantitative finance",
    "journal of futures markets", "journal of international money and finance", "journal of econometrics",
    "american economic review", "journal of political economy", "quarterly journal of economics",
    "national bureau of economic research", "journal of alternative investments",
]
# The archive: papers from before the pipeline existed, read only if they look exactly copyable
# (discover.is_copyable). Measured 2027-01-02 on 2,749 judged papers: of those that name a market the engine
# trades and a tested rule, half of what was built was a faithful copy and 1 paper in 20 an exact one; of the
# others a quarter, and 1 in 200. Every part below is searched once (queue/archive.jsonl); a new line in the
# list is searched by the next run.
ARCHIVE_FIRST_YEAR = 2008        # arXiv's q-fin categories begin here; each year is one part
ARCHIVE_PAGES = 5                # pages of 100 per OpenAlex question, most-cited first, free full text only
ARCHIVE_QUERIES = [
    "ETF trading strategy", "exchange-traded funds momentum", "ETF pairs trading", "ETF mean reversion",
    "leveraged ETF rebalancing", "country ETF", "sector ETF strategy", "bond ETF timing",
    "futures trading strategy", "commodity futures momentum", "commodity futures carry", "trend following futures",
    "time series momentum", "futures term structure strategy", "crude oil trading strategy", "gold trading strategy",
    "currency trading strategy", "currency momentum", "currency value", "foreign exchange technical trading rules",
    "bitcoin trading strategy", "cryptocurrency momentum", "cryptocurrency pairs trading", "bitcoin technical analysis",
    "S&P 500 trading rule", "moving average trading rule", "S&P 500 market timing", "turn of the month S&P 500",
    "overnight intraday returns ETF", "holiday effect strategy", "Treasury bond trading strategy",
    "VIX futures trading strategy", "intermarket stock bond strategy", "industry momentum strategy",
]
BACKFILL_FROM = "2010-01-01"
BACKFILL_PAGES = 2               # pages per query, most-cited first
