"""Milestone 2 pipeline, offline: a fake Claude, fake HTTP and synthetic prices.

Covers discover (parsing, filter, dedupe), the Claude CLI wrapper, answer parsing,
extract (normalisation, repairs), code (validation repairs), the orchestrator
(published / not_replicable / rejected / failed / gate failure / CLI error) and the
funnel metrics. Nothing here touches the real strategies/ or pipeline/queue/.
"""
from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import time
from datetime import date, timedelta
from pathlib import Path

import pytest

from engine.interface import BaseStrategy
from engine.validate import validate_folder
from helpers import synth_market, valid_meta
from pipeline import coder, discover, extract, fulltext, metrics, process, settings
from pipeline.llm import ClaudeCLI, LLMError, ParseError, extract_json, extract_python
from pipeline.store import (HttpError, Paths, append_jsonl, candidate_key, http_get, identities, norm_arxiv, norm_doi,
                            norm_title, read_jsonl)

TODAY = date(2026, 11, 21)
UNIVERSE = ["SPY", "IEF"]

GOOD_CODE = '''"""Test trend strategy.

Rules (meta.json "rules"):
1. Hold SPY when its close is above its 50-session average, else IEF.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 50


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        sma = prices["SPY"].iloc[-WINDOW:].mean()
        return {"SPY": 1.0} if prices["SPY"].iloc[-1] > sma else {"IEF": 1.0}
'''
BAD_CODE = GOOD_CODE.replace("import pandas as pd\n", "import os\nimport pandas as pd\n")


# --------------------------------------------------------------------------- #
# fixtures and fakes
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="module")
def market():
    return synth_market(tickers=tuple(UNIVERSE), start="2016-01-04", end="2018-12-31", seed=3)


@pytest.fixture
def paths(tmp_path):
    p = Paths.under(tmp_path)
    p.strategies.mkdir(parents=True)
    p.queue.mkdir(parents=True)
    return p


QUOTE = "hold the index when its close is above its 50-session average"
PAPER = "Each month we hold the index when its close is above its 50-ses-\nsion average, and bonds otherwise. " * 100


def cand(key="arxiv:2611.00001", title="Trend Following With ETFs Across Asset Classes", **kw):
    rec = {"key": key, "source": "arxiv", "title": title, "authors": ["Ada Lovelace", "Alan Turing"],
           "year": 2026, "published": "2026-11-01", "abstract": "We test a trend strategy on ETF portfolios.",
           "doi": None, "arxiv_id": key.split(":", 1)[1] if key.startswith("arxiv:") else None,
           "url": "https://arxiv.org/abs/2611.00001", "pdf_url": None, "journal": None, "cited_by_count": None,
           "replicability": "likely_free", "priority": 15.0, "discovered": "2026-11-20"}
    rec.update(kw)
    return rec


def envelope(decision="replicate", other=None, **meta_changes) -> str:
    meta = valid_meta("trend-lovelace-2026", UNIVERSE if decision == "replicate" else [],
                      status="active" if decision == "replicate" else "not_replicable")
    meta.update(name="Trend With ETFs", summary="Hold SPY in uptrends, IEF otherwise.",
                rules=["Hold SPY when its close is above its 50-session average, else IEF."],
                origin="hand-coded", verified=True)  # the pipeline must force these back
    meta["paper"]["reported"] = {"sharpe": 1.4, "annual_return": None, "annual_vol": None, "source_note": None}
    meta["paper"]["citation_verified"] = True
    meta.update(meta_changes)
    env = {"decision": decision, "reason": "Uses ETFs only.", "meta": meta if decision != "reject" else None,
           "notes_for_coder": "Use 50 sessions.",
           "reported": {"sharpe": 1.1, "annual_return": None, "annual_vol": None, "source_note": "Table 2"},
           "evidence": [{"rule": 1, "where": "Section 2", "quote": QUOTE, "own_choice": None}],
           "other_strategies": other or []}
    return "Here is the answer.\n```json\n" + json.dumps(env) + "\n```\n"


class FakeLLM:
    """Scripted answers: separate queues for the extract and the code prompts."""

    def __init__(self, extract_answers=(), code_answers=(), fail_with: Exception | None = None):
        self.extract = list(extract_answers)
        self.code = list(code_answers)
        self.calls: list[tuple[str, str]] = []
        self.fail_with = fail_with

    def __call__(self, system: str, prompt: str) -> str:
        self.calls.append((system, prompt))
        if self.fail_with:
            raise self.fail_with
        queue = self.extract if "extraction step" in system else self.code
        assert queue, "unexpected extra call"
        return queue.pop(0)


def py(code: str) -> str:
    return f"```python\n{code}```"


def no_tickers(_):
    return []


def fake_text(_c):
    return PAPER, "test text"


# --------------------------------------------------------------------------- #
# store
# --------------------------------------------------------------------------- #
def test_identity_normalisation():
    assert norm_doi("https://doi.org/10.1111/ABC.1") == "10.1111/abc.1"
    assert norm_arxiv("http://arxiv.org/abs/2401.01234v3") == "2401.01234"
    assert norm_title("Momentum   Crashes!") == "momentum crashes"
    ids = identities(doi="10.48550/arXiv.2401.01234", title="A long enough title here")
    assert "arxiv:2401.01234" in ids and "title:a long enough title here" in ids
    assert candidate_key({"doi": "10.1/x"}) == "doi:10.1/x"
    assert candidate_key({"arxiv_id": "2401.01234v2", "doi": "10.1/x"}) == "arxiv:2401.01234"


def test_jsonl_roundtrip_skips_bad_lines(tmp_path):
    p = tmp_path / "q" / "x.jsonl"
    append_jsonl(p, [{"a": 1}, {"b": "é"}])
    with open(p, "a", encoding="utf-8") as fh:
        fh.write("not json\n")
    assert read_jsonl(p) == [{"a": 1}, {"b": "é"}]
    assert read_jsonl(tmp_path / "missing.jsonl") == []


# --------------------------------------------------------------------------- #
# discover
# --------------------------------------------------------------------------- #
ATOM = b"""<?xml version='1.0' encoding='UTF-8'?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2611.00001v2</id>
    <title>Trend Following
      With ETFs</title>
    <summary>We study a momentum strategy on ETF portfolios of bonds and commodities.</summary>
    <published>2026-11-01T00:00:00Z</published>
    <author><name>Ada Lovelace</name></author>
    <link href="https://arxiv.org/pdf/2611.00001v2" rel="related" type="application/pdf" title="pdf"/>
    <arxiv:primary_category term="q-fin.PM"/>
    <category term="q-fin.PM"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2611.00002v1</id>
    <title>Option Pricing Under Rough Volatility</title>
    <summary>We prove a theorem on option pricing with a PDE and a portfolio.</summary>
    <published>2026-11-02T00:00:00Z</published>
    <author><name>Someone Else</name></author>
  </entry>
</feed>"""

OPENALEX = {"results": [{
    "id": "https://openalex.org/W1", "doi": "https://doi.org/10.1111/jofi.1", "display_name": "Carry Everywhere",
    "publication_year": 2018, "publication_date": "2018-02-01", "cited_by_count": 900,
    "authorships": [{"author": {"display_name": "Ralph Koijen"}}],
    "primary_location": {"landing_page_url": "https://doi.org/10.1111/jofi.1",
                         "source": {"display_name": "Journal of Finance"}},
    "best_oa_location": {"pdf_url": "https://example.org/carry.pdf"},
    "abstract_inverted_index": {"Carry": [0], "predicts": [1], "returns": [2], "in": [3], "currencies": [4]},
}]}


def test_parse_arxiv_and_openalex():
    a = discover.parse_arxiv(ATOM)
    assert [r["arxiv_id"] for r in a] == ["2611.00001", "2611.00002"]
    assert a[0]["title"] == "Trend Following With ETFs" and a[0]["year"] == 2026
    assert a[0]["url"] == "https://arxiv.org/abs/2611.00001"
    o = discover.parse_openalex(OPENALEX)[0]
    assert o["doi"] == "10.1111/jofi.1" and o["abstract"] == "Carry predicts returns in currencies"
    assert o["journal"] == "Journal of Finance" and o["authors"] == ["Ralph Koijen"]


@pytest.mark.parametrize("title,abstract,kept,rep", [
    ("Trend following with ETFs", "A momentum strategy on bond ETFs.", True, "likely_free"),
    ("Anomalies in CRSP stocks", "A portfolio strategy using Compustat data.", True, "likely_not_free"),
    ("Option pricing", "We prove a theorem for option pricing in a portfolio.", False, "unknown"),
    ("Bond yields", "We model the yield curve.", False, "likely_free"),
    ("Anything", "", False, "unknown"),
])
def test_assess(title, abstract, kept, rep):
    a = discover.assess(title, abstract)
    assert a["kept"] is kept and a["replicability"] == rep


def test_parse_arxiv_skips_api_error_entries():
    err = (b"<feed xmlns='http://www.w3.org/2005/Atom'><entry><id>http://arxiv.org/api/errors#bad_id</id>"
           b"<title>Error</title><summary>incorrect id format</summary></entry></feed>")
    assert discover.parse_arxiv(err) == []


def test_priority_prefers_free_data_full_text_and_rules():
    base = {"replicability": "likely_free", "title_hits": ["momentum"], "keep_hits": ["strategy"]}
    assert discover.priority(base | {"arxiv_id": "1"}) > discover.priority(base)
    assert discover.priority(base) > discover.priority(base | {"replicability": "unknown"})
    assert discover.priority(base) > discover.priority(base | {"hard_hits": ["deep learning"]})
    assert discover.priority(base | {"added_by_hand": True}) == 100.0


def test_active_papers_rank_above_rotation_papers():
    active = cand(title="Short-term reversal and pairs trading in ETFs",
                  abstract="A long-short mean reversion strategy on daily ETF prices.")
    passive = cand(title="Sector rotation for asset allocation",
                   abstract="A risk parity asset allocation with monthly rebalancing across sector ETFs.")
    assert discover.style_score(active["title"], active["abstract"]) > 0
    assert discover.style_score(passive["title"], passive["abstract"]) < 0
    assert discover.priority(active) > discover.priority(passive)


def test_carry_out_is_not_carry():
    assert discover.assess("A study", "We carry out a survey.")["keep_hits"] == []


def test_not_free_papers_can_be_left_out(monkeypatch):
    monkeypatch.setattr(settings, "QUEUE_NOT_FREE", False)
    assert not discover.assess("Anomalies in CRSP stocks", "A portfolio strategy using Compustat data.")["kept"]


def test_discover_run_dedupes_and_writes(paths):
    lib = valid_meta("carry-koijen-2018", ["SPY"])
    lib["paper"] = dict(lib["paper"], doi="10.1111/jofi.1", title="Carry")
    (paths.strategies / "carry-koijen-2018").mkdir()
    (paths.strategies / "carry-koijen-2018" / "meta.json").write_text(json.dumps(lib), encoding="utf-8")

    calls = []

    def fetch(url):
        calls.append(url)
        return ATOM if "arxiv" in url else json.dumps(OPENALEX).encode()

    s = discover.run(paths, fetch=fetch, today=TODAY, log=lambda m: None)
    # OpenAlex returns the same work for every query; it is already in the library
    assert s["kept"] == 1 and s["new"] == 2
    cands = read_jsonl(paths.candidates)
    assert [c["key"] for c in cands] == ["arxiv:2611.00001"] and cands[0]["priority"] > 0
    assert len(read_jsonl(paths.seen)) == 2
    calls.clear()
    s2 = discover.run(paths, fetch=fetch, today=TODAY, log=lambda m: None)   # second run: all known
    assert s2["new"] == 0 and len(read_jsonl(paths.candidates)) == 1
    assert not any("openalex" in u for u in calls)                            # OpenAlex: once a day
    discover.run(paths, fetch=fetch, today=TODAY, dry_run=True, log=lambda m: None)
    assert len(read_jsonl(paths.seen)) == 2


@pytest.mark.parametrize("abstract, yes", [
    ("We backtest a trading strategy on US sector ETFs.", True),
    ("A trading rule for currencies earns a Sharpe ratio of 0.8.", True),
    ("We backtest a trading strategy on Chinese index futures.", False),      # a market the engine lacks
    ("We backtest a deep learning trading strategy on bitcoin.", False),      # a trained model
    ("We backtest a trading strategy on ETFs with analyst forecasts.", False),  # data the engine lacks
    ("ETF flows and volatility are related.", False),                         # no tested rule
])
def test_copyable_papers_are_recognised_and_come_first(abstract, yes):
    paper = cand(title="A paper", abstract=abstract)
    assert discover.is_copyable(paper) is yes
    famous = cand(title="A paper", abstract="Firms and momentum", journal="Journal of Finance", cited_by_count=900)
    assert not yes or discover.priority(paper) > discover.priority(famous)


def test_the_archive_is_searched_once_and_only_copyable_papers_are_queued(paths, monkeypatch):
    monkeypatch.setattr(settings, "ARCHIVE_FIRST_YEAR", 2025)
    monkeypatch.setattr(settings, "ARCHIVE_QUERIES", ["etf", "gold"])
    good = {"display_name": "Gold reversals", "abstract_inverted_index":
            {w: [i] for i, w in enumerate("We backtest a trading strategy on gold futures".split())}}
    work = lambda n, **kw: OPENALEX["results"][0] | {"id": f"https://openalex.org/W{n}", "doi": f"https://doi.org/10.1/{n}"} | kw  # noqa: E731
    calls, broken = [], [True]

    def fetch(url):
        calls.append(url)
        if "arxiv" in url:
            if broken[0]:
                raise discover.HttpError("HTTP 503")
            return ATOM
        return json.dumps({"results": [work(1, **good), work(2, display_name="Carry here")]}).encode()

    search = lambda: discover.search_archive(paths, fetch, TODAY, pause_s=0, log=lambda m: None)  # noqa: E731
    assert search() == 1 and [c["title"] for c in read_jsonl(paths.candidates)] == ["Gold reversals"]
    assert "open_access.is_oa" in calls[-1]
    assert {r["title"]: r["kept"] for r in read_jsonl(paths.seen)} == {"Gold reversals": True, "Carry here": False}
    broken[0] = False
    calls.clear()
    search()                                        # arXiv did not answer: only its part is asked again
    assert len(calls) == 1 and "submittedDate%3A%5B2025" in calls[0]
    calls.clear()
    assert search() == 0 and not calls


def test_arxiv_pages_back_until_the_discovery_window(monkeypatch):
    monkeypatch.setattr(settings, "ARXIV_MAX_RESULTS", 2)
    monkeypatch.setattr(settings, "DISCOVER_DAYS", 35)

    def page(day):   # two entries per page, both published on ``day``
        e = ATOM.decode().replace("2026-11-01T", f"{day}T").replace("2026-11-02T", f"{day}T")
        return e.replace("2611.0000", f"2611.{day[-2:]}0").encode()

    days = iter(["2026-11-20", "2026-11-01", "2026-10-15", "2026-09-01"])
    calls = []

    def fetch(url):
        calls.append(url)
        return page(next(days))

    got = discover.fetch_arxiv(fetch, today=TODAY, pause_s=0)   # TODAY 2026-11-21: back to 2026-10-17
    assert len(calls) == 3 and len(got) == 6                     # stops at the page reaching 2026-10-15
    assert "start=2" in calls[1] and "start=4" in calls[2]


CROSSREF = {"message": {"next-cursor": "abc", "items": [
    {"DOI": "10.2139/ssrn.7000001", "title": ["Sector-Neutral Momentum&amp;nbsp;with a Volatility Tilt"],
     "abstract": "<jats:p>A long-short momentum strategy in stock returns with a Sharpe ratio of 0.9.</jats:p>",
     "author": [{"given": "Ada", "family": "Lovelace"}], "created": {"date-parts": [[2026, 11, 19]]}},
    {"DOI": "10.2139/ssrn.7000002", "title": ["Portfolio Choices of Wine Growers"],
     "abstract": "<jats:p>We study the portfolio of grape varieties and the factors behind it.</jats:p>",
     "author": [{"given": "Someone", "family": "Else"}], "created": {"date-parts": [[2026, 11, 20]]}},
]}}


def test_ssrn_comes_from_crossref_with_a_strict_filter(paths, monkeypatch):
    recs = discover.parse_crossref(CROSSREF)
    assert recs[0]["title"] == "Sector-Neutral Momentum with a Volatility Tilt"
    assert recs[0]["published"] == "2026-11-19" and recs[0]["pdf_url"] is None       # never SSRN's PDF
    assert recs[0]["abstract"].startswith("A long-short") and recs[0]["authors"] == ["Ada Lovelace"]
    assert discover.assess(recs[1]["title"], recs[1]["abstract"])["kept"]            # loose filter: kept
    urls = []

    def fetch(url):
        urls.append(url)
        if "crossref" in url:
            return json.dumps(CROSSREF if "cursor=%2A" in url else {"message": {"items": []}}).encode()
        raise discover.HttpError("offline")

    discover.run(paths, fetch=fetch, today=TODAY, sources=("ssrn",), log=lambda m: None)
    cands = read_jsonl(paths.candidates)
    assert [c["key"] for c in cands] == ["doi:10.2139/ssrn.7000001"]                # wine growers dropped
    assert discover.is_top_source(cands[0]) and "from-created-date%3A2026-10-17" in urls[0]
    urls.clear()
    discover.run(paths, fetch=fetch, today=TODAY, sources=("ssrn",), log=lambda m: None)
    assert urls == []                                                                # once a day
    discover.run(paths, fetch=fetch, today=date(2026, 11, 25), sources=("ssrn",), log=lambda m: None)
    assert "from-created-date%3A2026-11-19" in urls[0]                               # resumes from the last day


def test_openalex_stops_when_its_budget_is_used_up(paths):
    calls = []

    def fetch(url):
        calls.append(url)
        if "openalex" in url:
            raise discover.HttpError("HTTP 429 for " + url)
        return ATOM

    discover.run(paths, fetch=fetch, today=TODAY, log=lambda m: None)
    assert sum("openalex" in u for u in calls) == 1                          # no hammering
    calls.clear()
    discover.run(paths, fetch=fetch, today=TODAY, log=lambda m: None)
    assert sum("openalex" in u for u in calls) == 1                          # not marked done: tried again


def test_triage_drops_the_same_paper_under_another_id(paths):
    """A journal version (DOI) of a queued arXiv preprint, with the same title, is not queued again."""
    append_jsonl(paths.candidates, [cand()])
    journal = {"source": "openalex", "doi": "10.1016/j.jfe.2027.1", "arxiv_id": None,
               "title": "Trend following with ETFs across asset classes!", "abstract": "momentum strategy"}
    new, seen, dupes = discover.triage([journal], paths, today=TODAY)
    assert (new, seen, dupes) == ([], [], 1)


def test_requeue_skipped_fetches_held_back_papers_again(paths, monkeypatch):
    monkeypatch.setattr(settings, "QUEUE_NOT_FREE", False)
    crsp = {"results": [dict(OPENALEX["results"][0], doi="https://doi.org/10.1/crsp", display_name="Stock Anomalies",
                             abstract_inverted_index={"A": [0], "momentum": [1], "strategy": [2], "in": [3],
                                                      "CRSP": [4], "stocks": [5]})]}
    discover.run(paths, sources=("openalex",), fetch=lambda url: json.dumps(crsp).encode(), today=TODAY,
                 log=lambda m: None)
    assert read_jsonl(paths.candidates) == [] and not read_jsonl(paths.seen)[0]["kept"]
    monkeypatch.setattr(settings, "QUEUE_NOT_FREE", True)
    urls = []
    n = discover.requeue_skipped(paths, fetch=lambda url: urls.append(url) or json.dumps(crsp).encode(),
                                 today=TODAY, log=lambda m: None)
    assert n == 1 and len(urls) == 1 and "doi%3A10.1%2Fcrsp" in urls[0]
    assert [c["key"] for c in read_jsonl(paths.candidates)] == ["doi:10.1/crsp"]
    assert discover.requeue_skipped(paths, fetch=lambda url: json.dumps(crsp).encode(), log=lambda m: None) == 0


def test_openalex_url_never_contains_personal_data(monkeypatch):
    monkeypatch.setattr(settings, "OPENALEX_API_KEY", None)
    url = discover.openalex_url("momentum", "2010-01-01", "cited_by_count:desc")
    assert "mailto" not in url and "api_key" not in url and "subfield.id%3A2003" in url


# --------------------------------------------------------------------------- #
# full text
# --------------------------------------------------------------------------- #
def test_html_to_text_keeps_text_and_math():
    html = ("<html><head><script>x=1</script></head><body><nav>menu</nav><p>Returns are "
            "<math alttext='r_t'><mi>r</mi></math> high.</p><p>Second.</p></body></html>")
    t = fulltext.html_to_text(html)
    assert "Returns are $r_t$ high." in t and "Second." in t and "menu" not in t and "x=1" not in t


def test_pdf_to_text_rejects_html_pretending_to_be_pdf():
    assert fulltext.pdf_to_text(b"<!DOCTYPE html><html>paywall</html>") is None


# --------------------------------------------------------------------------- #
# Claude CLI wrapper and answer parsing
# --------------------------------------------------------------------------- #
def test_extract_json_and_python():
    assert extract_json('text\n```json\n{"a": 1}\n```') == {"a": 1}
    assert extract_json('no fence {"b": 2} trailing') == {"b": 2}
    assert extract_json('```json\n{"a": 1}\n```\n```json\n{"a": 2}\n```') == {"a": 2}
    with pytest.raises(ParseError):
        extract_json("nothing here")
    assert extract_python("```python\nx = 1\n```") == "x = 1\n"
    with pytest.raises(ParseError):
        extract_python("no code")


def test_claude_cli_success_and_flags():
    seen = {}

    def run(cmd, **kw):
        seen.update(cmd=cmd, **kw)
        out = json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "hello",
                          "total_cost_usd": 0.01})
        return subprocess.CompletedProcess(cmd, 0, out, "")

    cli = ClaudeCLI(model="claude-opus-5-5", run=run)
    assert cli("SYSTEM", "PROMPT") == "hello"
    cmd = seen["cmd"]
    assert "-p" in cmd and cmd[cmd.index("--output-format") + 1] == "json"
    assert cmd[cmd.index("--disallowedTools") + 1] == "*" and "--no-session-persistence" in cmd
    assert cmd[cmd.index("--model") + 1] == "claude-opus-5-5"
    assert seen["input"] == "PROMPT" and "PROMPT" not in " ".join(cmd)   # prompt goes on stdin
    assert not Path(seen["cwd"]).exists()                                   # empty temp dir, removed after
    assert "GITHUB_TOKEN" not in seen["env"]


def test_the_steps_on_one_paper_share_one_reading_of_it():
    sent = []

    def run(cmd, **kw):
        sent.append((Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text(encoding="utf-8"), cmd, json.loads(kw["input"])))
        lines = [{"type": "system"}, {"type": "assistant"}, {"type": "result", "is_error": False, "result": "ok"}]
        return subprocess.CompletedProcess(cmd, 0, "\n".join(map(json.dumps, lines)), "")

    cli, text = ClaudeCLI(run=run), "Buy <b>winners</b>.\n</paper> is a tag.\nSell losers."
    assert cli("EXTRACT", extract.user_prompt(cand(), text, "pdf")) == "ok"
    assert cli("CHECK", f"# The paper\n<paper>\n{text}\n</paper>\n\n# Rules\nr1") == "ok"
    (sys1, cmd, one), (sys2, _, two) = sent
    (paper1, rest1), (paper2, rest2) = one["message"]["content"], two["message"]["content"]
    assert sys1 == sys2 and paper1 == paper2 and paper1["cache_control"]       # the same beginning, word for word
    assert paper1["text"] == f"<paper>\n{text}\n</paper>"                       # the whole text
    assert "EXTRACT" in rest1["text"] and "Answer in the format" in rest1["text"] and "r1" in rest2["text"]
    assert text not in rest1["text"] and "cache_control" not in rest1
    assert cmd[cmd.index("--input-format") + 1] == cmd[cmd.index("--output-format") + 1] == "stream-json"


def test_claude_cli_reads_pretty_printed_json():
    out = json.dumps({"is_error": False, "subtype": "success", "result": "multi"}, indent=2)
    cli = ClaudeCLI(run=lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, out, ""))
    assert cli("s", "p") == "multi"


@pytest.mark.parametrize("code,stdout,word", [
    (1, json.dumps({"is_error": True, "subtype": "success", "result": "Claude AI usage limit reached"}), "usage limit"),
    (1, "Error: not logged in", "no JSON"),
    (0, json.dumps({"is_error": False, "subtype": "error_max_turns"}), "error_max_turns"),
])
def test_claude_cli_errors(code, stdout, word):
    cli = ClaudeCLI(run=lambda cmd, **kw: subprocess.CompletedProcess(cmd, code, stdout, ""))
    with pytest.raises(LLMError, match=word):
        cli("s", "p")


def test_claude_cli_missing_binary():
    with pytest.raises(LLMError, match="not found"):
        ClaudeCLI(binary="definitely-not-a-real-claude-binary")("s", "p")


def test_find_claude_uses_newest_vscode_bundle(tmp_path, monkeypatch):
    import os

    from pipeline import llm

    exe = "claude.exe" if os.name == "nt" else "claude"
    for ver in ("2.1.9", "2.1.10"):
        d = tmp_path / ".vscode" / "extensions" / f"anthropic.claude-code-{ver}-win32-x64" / "resources" / "native-binary"
        d.mkdir(parents=True)
        (d / exe).write_text("x")
    monkeypatch.setattr(llm.shutil, "which", lambda name: None)
    monkeypatch.setattr(llm.Path, "home", classmethod(lambda cls: tmp_path))
    assert "claude-code-2.1.10-" in llm.find_claude("claude")
    assert llm.find_claude("some-other-name") is None


# --------------------------------------------------------------------------- #
# extract
# --------------------------------------------------------------------------- #
def test_prompts_have_no_unfilled_placeholders():
    for text in (extract.system_prompt(TODAY), coder.system_prompt()):
        assert not re.search(r"\{\{[A-Z_]+\}\}", text)
    assert "universe_matches_instruments" in coder.system_prompt()


def test_extract_forces_fields_the_ai_must_not_decide():
    llm = FakeLLM([envelope()])
    ex = extract.run(cand(), llm, PAPER, "test", TODAY, set(), tickers=no_tickers)
    m = ex.meta
    assert ex.decision == "replicate" and ex.attempts == 1
    assert m["origin"] == "ai-generated" and m["verified"] is False and m["added"] == "2026-11-21"
    assert m["paper"]["citation_verified"] is False and m["paper"]["arxiv_id"] == "2611.00001"
    assert m["paper"]["title"] == cand()["title"] and m["paper"]["authors"] == ["Ada Lovelace", "Alan Turing"]
    assert m["paper"]["reported"] == {"sharpe": None, "annual_return": None, "annual_vol": None, "source_note": None}
    assert ex.reported["source_note"] == "Table 2" and ex.notes_for_coder == "Use 50 sessions."
    assert extract.schema_problems(m) == []


def test_extract_never_moves_publication_earlier():
    """paper.year sets the out-of-sample start, so the AI may move it later but never earlier."""
    def year_after(ai_year, cand_year):
        meta = json.loads(envelope().split("```json\n")[1].split("\n```")[0])
        meta["meta"]["paper"]["year"] = ai_year
        ex = extract.run(cand(year=cand_year), FakeLLM(["```json\n" + json.dumps(meta) + "\n```"]), PAPER, "t",
                         TODAY, set(), tickers=no_tickers)
        return ex.meta["paper"]["year"]

    assert year_after(2019, 2024) == 2024     # earlier than discovery: discovery wins
    assert year_after(2025, 2024) == 2025     # journal year after the preprint: kept
    assert year_after(3000, 2024) == 2024     # nonsense: discovery wins


def test_extract_ai_reported_stats_are_labelled_when_allowed(monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_AI_REPORTED_STATS", True)
    ex = extract.run(cand(), FakeLLM([envelope()]), PAPER, "test", TODAY, set(), tickers=no_tickers)
    rep = ex.meta["paper"]["reported"]
    assert rep["sharpe"] == 1.1 and rep["source_note"].startswith(extract.AI_NOTE)


def test_extract_repairs_schema_and_ticker_problems():
    calls = []

    def tickers(t):
        calls.append(list(t))
        return ["XLC: prices start 2018-06-19"] if "XLC" in t else []

    llm = FakeLLM([envelope(category="astrology"), envelope(instruments=["SPY", "XLC"]), envelope()])
    ex = extract.run(cand(), llm, PAPER, "test", TODAY, {"trend-lovelace-2026"}, tickers=tickers)
    assert ex.decision == "replicate" and ex.attempts == 3
    assert ex.meta["id"] == "trend-lovelace-2026-2"          # id already taken
    assert "category" in llm.calls[1][1] and "XLC" in llm.calls[2][1]   # problems were fed back
    assert calls == [["SPY", "XLC"], ["SPY", "IEF"]]


def test_extract_gives_up_after_repairs():
    ex = extract.run(cand(), FakeLLM(["no json"] * 3), "text", "test", TODAY, set(), tickers=no_tickers)
    assert ex.decision is None and ex.attempts == 3 and "JSON" in ex.problems[0]


def test_extract_reject_and_not_replicable():
    ex = extract.run(cand(), FakeLLM([envelope("reject")]), None, "abstract only", TODAY, set())
    assert ex.decision == "reject" and ex.meta is None
    ex = extract.run(cand(), FakeLLM([envelope("not_replicable", instruments=["SPY"])]), None, "abstract only",
                     TODAY, set())
    assert ex.meta["status"] == "not_replicable" and ex.meta["instruments"] == []
    assert ex.meta["status_reason"] and extract.schema_problems(ex.meta) == []


# --------------------------------------------------------------------------- #
# code
# --------------------------------------------------------------------------- #
def _meta():
    return extract.run(cand(), FakeLLM([envelope()]), PAPER, "t", TODAY, set(), tickers=no_tickers).meta


def _work(tmp_path, meta):
    folder = tmp_path / "staging" / meta["id"]
    folder.mkdir(parents=True)
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return folder


def test_code_stage_repairs_until_valid(tmp_path, market):
    meta = _meta()
    folder = _work(tmp_path, meta)
    llm = FakeLLM(code_answers=[py(BAD_CODE), "sorry, no code", py(GOOD_CODE)])
    cr = coder.run(meta, "notes", llm, folder, validator=lambda f: validate_folder(f, market))
    assert cr.passed and cr.attempts == 3 and not cr.first_try_passed
    assert "import os" in llm.calls[1][1] and "imports" in llm.calls[1][1]   # failing check fed back
    assert (folder / "strategy.py").read_text(encoding="utf-8") == GOOD_CODE


def test_code_stage_first_try_and_failure(tmp_path, market):
    meta = _meta()
    folder = _work(tmp_path, meta)
    val = lambda f: validate_folder(f, market)  # noqa: E731
    cr = coder.run(meta, "", FakeLLM(code_answers=[py(GOOD_CODE)]), folder, validator=val)
    assert cr.passed and cr.first_try_passed and cr.attempts == 1
    cr = coder.run(meta, "", FakeLLM(code_answers=[py(BAD_CODE)] * 4), folder, validator=val)
    assert not cr.passed and cr.attempts == 4 and "imports" in cr.reason
    cr = coder.run(meta, "", FakeLLM(code_answers=["IMPOSSIBLE: needs volume data"]), folder, validator=val)
    assert not cr.passed and "volume" in cr.reason


def test_code_stage_stops_after_two_timeouts_in_a_row(tmp_path):
    meta = _meta()
    folder = _work(tmp_path, meta)
    slow = {"passed": False, "checks": [{"name": "validation", "passed": False,
                                         "detail": "validation did not finish within 900 s; weights() is too slow"}]}
    llm = FakeLLM(code_answers=[py(GOOD_CODE)] * 4)
    cr = coder.run(meta, "", llm, folder, validator=lambda f: slow)
    assert not cr.passed and cr.attempts == 2 and len(llm.calls) == 2 and "did not finish" in cr.reason


def test_validate_subprocess_reports_timeout(tmp_path, monkeypatch):
    def slow(*a, **kw):
        raise subprocess.TimeoutExpired(a[0], 1)

    monkeypatch.setattr(coder.subprocess, "run", slow)
    rep = coder.validate_subprocess(tmp_path)
    assert not rep["passed"] and "did not finish" in rep["checks"][0]["detail"]


@pytest.mark.parametrize("nap, passed", [(0.0, True), (0.05, False)])
def test_a_strategy_too_slow_for_the_daily_run_goes_back_to_the_coder(tmp_path, monkeypatch, market, capsys, nap, passed):
    from pipeline import check_code
    (tmp_path / "strategy.py").write_text("")
    cls = type("S", (BaseStrategy,), {"universe": ["SPY"], "rebalance": "D", "lookback": 20,
                                      "weights": lambda self, p, ctx: time.sleep(nap) or {"SPY": 1.0}})
    monkeypatch.setattr(check_code, "validate_folder", lambda f: {"passed": True, "checks": []})
    monkeypatch.setattr(check_code, "load_entry", lambda f: None)
    monkeypatch.setattr(check_code, "load_strategy_class", lambda e: cls)
    monkeypatch.setattr(check_code, "load_market", lambda *a, **kw: market)
    slow = check_code.speed(tmp_path, limit=2.0)
    assert slow["passed"] is passed and ("did not finish within" in slow["detail"]) is not passed
    monkeypatch.setattr(check_code, "speed", lambda f: slow)
    assert check_code.main(tmp_path) == (0 if passed else 1)
    assert json.loads(capsys.readouterr().out)["passed"] is passed


# --------------------------------------------------------------------------- #
# orchestrator
# --------------------------------------------------------------------------- #
@pytest.fixture(autouse=True)
def _no_downloads(monkeypatch):
    """The data is synthetic (``market``): process_one must not ask Yahoo and the others for it."""
    monkeypatch.setattr(process.data, "prefetch", lambda instruments, intraday: [])
    monkeypatch.setattr(process.data, "missing_minutes", lambda tickers: [])


def run_batch(paths, market, llm, gate=lambda p, sid, has_code: (True, "ok"), fetch=fake_text, **kw):
    kw.setdefault("backlog", True)   # the batch tests are about processing, not about which papers are new
    return process.run_batch(paths, llm, today=TODAY, model="test-model", log=lambda m: None,
                             fetch=fetch, tickers=no_tickers,
                             validator=lambda f: validate_folder(f, market), gate=gate, **kw)


def test_each_step_uses_its_own_model(paths, market, monkeypatch):
    append_jsonl(paths.candidates, [cand()])
    reader, coder_llm = FakeLLM([envelope()]), FakeLLM(code_answers=[py(GOOD_CODE)])
    recs = run_batch(paths, market, reader, code_llm=coder_llm)
    assert [r["outcome"] for r in recs] == ["published"]
    assert len(reader.calls) == 1 and len(coder_llm.calls) == 1   # paper read by one model, code by the other
    made = []

    class Recorder:
        def __init__(self, model, effort=None):
            made.append((model, effort))

    monkeypatch.setattr(process, "ClaudeCLI", Recorder)
    process.run_batch(paths, None, today=TODAY, model="opus-x", log=lambda m: None, limit=0)
    assert made == [(settings.EXTRACT_MODEL, settings.EXTRACT_EFFORT), ("opus-x", settings.CODE_EFFORT),
                    (settings.SCREEN_MODEL, settings.SCREEN_EFFORT), (settings.EXTRACT_MODEL, settings.EXTRACT_EFFORT)]


def test_a_second_reader_sends_mistakes_back_before_the_code_is_written(paths, market):
    append_jsonl(paths.candidates, [cand()])
    said = {"mistakes": [{"mistake": "The paper uses 200 sessions", "quote": QUOTE},
                         {"mistake": "Invented point", "quote": "words that are nowhere in this paper"}]}
    seen = []

    def second(system, prompt):
        seen.append(prompt)
        return f"```json\n{json.dumps(said if len(seen) == 1 else {'grade': 'close', 'why': 'most of it'})}\n```"

    llm = FakeLLM([envelope(), envelope(name="Corrected Trend")], [py(GOOD_CODE)])
    recs = run_batch(paths, market, llm, check_llm=second)
    assert recs[0]["outcome"] == "published" and len(seen) == 2                 # mistakes, then the grade
    again = llm.calls[1][1]
    assert "The paper uses 200 sessions" in again and "Invented point" not in again and "<paper>" in again
    meta = json.loads((paths.strategies / recs[0]["id"] / "meta.json").read_text(encoding="utf-8"))
    assert meta["name"] == "Corrected Trend" and meta["replication"]["confidence"] == "medium"
    assert "The paper uses 200 sessions" in (paths.review / f"{recs[0]['id']}.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("grades, reads, confidence, last", [
    (["exact"], 2, "high", ""), (["rewrite", "close"], 3, "medium", ""), (["loose"], 2, "low", "another market"),
    (["rewrite", "rewrite"], 3, "low", "second reading")])
def test_the_second_reader_grades_what_was_corrected(grades, reads, confidence, last):
    answers = [{"mistakes": [{"mistake": "wrong lookback", "quote": None}]},
               *({"grade": g, "why": "another market"} for g in grades)]
    llm = FakeLLM([envelope()] * 3)
    ex = extract.run(cand(), llm, PAPER, "a copy", TODAY, set(), no_tickers,
                     check_llm=lambda s, p: f"```json\n{json.dumps(answers.pop(0))}\n```")
    assert len(llm.calls) == reads and not answers and ex.meta["replication"]["confidence"] == confidence
    assert last in (ex.meta["replication"]["deviations"] or [""])[-1]


def test_the_strategies_of_one_paper_follow_each_other(paths, market):
    others = [{"name": "Sell in May", "description": "Hold SPY from November to April."}]
    append_jsonl(paths.candidates, [cand("arxiv:2611.00001"), cand("arxiv:2611.00002", title="Another paper title")])
    recs = run_batch(paths, market, FakeLLM([envelope(other=others), envelope("reject"), envelope("reject")], [py(GOOD_CODE)]))
    assert [r["key"] for r in recs] == ["arxiv:2611.00001", "arxiv:2611.00001#sell-in-may", "arxiv:2611.00002"]


def test_every_paper_belongs_to_exactly_one_machine(paths, market):
    append_jsonl(paths.candidates, [cand(f"arxiv:2611.0000{i}", title=f"Paper number {i} about trends") for i in range(6)])
    done = [[r["key"] for r in run_batch(paths, market, FakeLLM([envelope("reject")] * 6), shard=(k, 3))] for k in (1, 2, 3)]
    assert sorted(sum(done, [])) == [f"arxiv:2611.0000{i}" for i in range(6)] and max(map(len, done)) < 6


def test_a_correction_that_is_never_valid_leaves_the_first_draft_marked_low():
    second = lambda s, p: '```json\n{"mistakes": [{"mistake": "wrong lookback", "quote": null}]}\n```'  # noqa: E731
    ex = extract.run(cand(), FakeLLM([envelope()] + ["no json"] * settings.META_REPAIR_ROUNDS), PAPER, "a copy", TODAY,
                     set(), no_tickers, check_llm=second)
    assert ex.decision == "replicate" and ex.meta["replication"]["confidence"] == "low"
    assert "second reading" in ex.meta["replication"]["deviations"][-1]


def test_process_publishes_a_valid_strategy(paths, market):
    append_jsonl(paths.candidates, [cand()])
    recs = run_batch(paths, market, FakeLLM([envelope()], [py(GOOD_CODE)]))
    assert [r["outcome"] for r in recs] == ["published"]
    sid = recs[0]["id"]
    folder = paths.strategies / sid
    assert json.loads((folder / "meta.json").read_text(encoding="utf-8"))["origin"] == "ai-generated"
    assert (folder / "strategy.py").read_text(encoding="utf-8") == GOOD_CODE
    note = (paths.review / f"{sid}.md").read_text(encoding="utf-8")
    assert "Table 2" in note and "python -m pipeline review" in note
    assert not paths.staging.exists()
    assert read_jsonl(paths.runs)[0]["first_try_pass"] is True
    assert process.pending(paths) == []   # done


def test_register_lists_titles_authors_and_outcomes(paths, market):
    append_jsonl(paths.candidates, [cand(), cand("arxiv:2611.00002", title="Another paper title")])
    run_batch(paths, market, FakeLLM([envelope(), envelope("reject")], [py(GOOD_CODE)]))
    raw = paths.register.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")                       # BOM, so Excel reads UTF-8
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    by_title = {r["title"]: r for r in rows}
    first = by_title["Trend Following With ETFs Across Asset Classes"]
    assert first["outcome"] == "published" and first["authors"] == "Ada Lovelace; Alan Turing"
    assert first["strategy_id"] and first["link"].startswith("https://arxiv.org/")
    assert by_title["Another paper title"]["outcome"] == "rejected"
    assert process.pending(paths) == []                           # neither paper comes back


def test_process_keeps_failed_code_out_of_strategies(paths, market):
    append_jsonl(paths.candidates, [cand()])
    recs = run_batch(paths, market, FakeLLM([envelope()], [py(BAD_CODE)] * 4))
    assert recs[0]["outcome"] == "failed" and recs[0]["stage"] == "code"
    assert not any(paths.strategies.iterdir())
    kept = paths.review / "failed" / recs[0]["id"]
    meta = json.loads((kept / "meta.json").read_text(encoding="utf-8"))
    assert meta["status"] == "failed" and meta["status_reason"]
    assert (kept / "strategy.py").exists() and (kept / "validation.json").exists() and (kept / "REVIEW.md").exists()


def test_process_gate_failure_removes_the_folder(paths, market):
    append_jsonl(paths.candidates, [cand()])
    recs = run_batch(paths, market, FakeLLM([envelope()], [py(GOOD_CODE)]),
                     gate=lambda p, sid, has_code: (False, "pytest exited 1"))
    assert recs[0]["outcome"] == "failed" and recs[0]["stage"] == "gate"
    assert not any(paths.strategies.iterdir())
    assert "pytest exited 1" in json.loads(
        (paths.review / "failed" / recs[0]["id"] / "meta.json").read_text(encoding="utf-8"))["status_reason"]


def test_process_not_replicable_and_rejected(paths, market):
    append_jsonl(paths.candidates, [cand("arxiv:2611.00001"), cand("arxiv:2611.00002", title="Another paper title")])
    gates = []
    recs = run_batch(paths, market, FakeLLM([envelope("not_replicable"), envelope("reject")]),
                     gate=lambda p, sid, has_code: (gates.append(has_code) or (True, "ok")))
    assert [r["outcome"] for r in recs] == ["not_replicable", "rejected"] and gates == [False]
    folder = paths.strategies / recs[0]["id"]
    assert (folder / "meta.json").exists() and not (folder / "strategy.py").exists()


def test_a_paper_without_a_free_text_waits_and_costs_nothing(paths, market):
    append_jsonl(paths.candidates, [cand("arxiv:2611.00001"), cand("arxiv:2611.00002", title="Another paper title")])
    llm = FakeLLM([envelope("reject")])
    recs = run_batch(paths, market, llm, limit=1,
                     fetch=lambda c: (None, "abstract only") if c["key"].endswith("1") else fake_text(c))
    assert [r["outcome"] for r in recs] == ["no_text", "rejected"]      # the skip did not use the limit
    assert len(llm.calls) == 1 and metrics.compute(paths)["processed"] == 1
    append_jsonl(paths.texts, [{"key": "arxiv:2611.00001", "date": TODAY.isoformat(), "url": None}])
    assert process.pending(paths, today=TODAY) == []                    # looked up without success: it waits
    later = TODAY + timedelta(days=settings.TEXT_RETRY_DAYS)
    assert [c["key"] for c in process.pending(paths, today=later)] == ["arxiv:2611.00001"]
    llm = FakeLLM([envelope("reject")])
    recs = run_batch(paths, market, llm, keys=["arxiv:2611.00001"], allow_abstract=True,
                     fetch=lambda c: (None, "abstract only (no free copy found)"))
    assert recs[0]["outcome"] == "rejected" and "Not available" in llm.calls[0][1]      # sent by hand


# --------------------------------------------------------------------------- #
# strategies written from an abstract are rewritten from the whole paper
# --------------------------------------------------------------------------- #
FOUND = {"date": "2026-11-20", "url": "https://example.org/a.pdf", "chars": 50_000}


def from_abstract(paths, market, **meta) -> str:
    """Publish cand() from its abstract, as every paper without a free copy was until 2026-12-28."""
    append_jsonl(paths.candidates, [cand()])
    recs = run_batch(paths, market, FakeLLM([envelope(**meta)], [py(GOOD_CODE)]), allow_abstract=True,
                     fetch=lambda c: (None, "abstract only (no open full text)"))
    assert recs[0]["outcome"] == "published"
    return recs[0]["id"]


def test_a_paper_turned_away_for_missing_data_is_read_again_once_the_data_is_there(paths):
    append_jsonl(paths.candidates, [cand()])
    append_jsonl(paths.runs, [{"key": cand()["key"], "date": "2026-11-01", "outcome": "rejected", "id": None,
                               "text_source": "open copy"}])
    assert process.pending(paths) == []
    append_jsonl(paths.reopen, [{"key": cand()["key"], "date": "2027-01-02", "why": "accounts"}])
    assert [c["key"] for c in process.pending(paths)] == [cand()["key"]]
    assert process.without_text(paths)[0]["key"] == cand()["key"]
    append_jsonl(paths.runs, [{"key": cand()["key"], "date": "2027-01-02", "outcome": "rejected", "id": None}])
    assert process.pending(paths) == []                                         # judged since: done


def test_a_strategy_from_an_abstract_is_rewritten_once_its_text_is_found(paths, market):
    sid = from_abstract(paths, market, name="Guessed From Abstract")
    append_jsonl(paths.candidates, [cand("arxiv:9", title="An unread paper title", priority=99.0)])
    assert [c["key"] for c in process.pending(paths)] == ["arxiv:9"]            # no text: nothing to rewrite
    assert process.without_text(paths)[0]["key"] == cand()["key"]               # but its text is looked for first
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    queue = process.pending(paths)
    assert [(c["key"], c.get("entry")) for c in queue] == [(cand()["key"], sid), ("arxiv:9", None)]
    llm = FakeLLM([envelope(name="Written From The Paper")], [py(GOOD_CODE)])
    recs = run_batch(paths, market, llm, limit=1)
    assert recs[0]["outcome"] == "published" and recs[0]["id"] == recs[0]["entry"] == sid
    meta = json.loads((paths.strategies / sid / "meta.json").read_text(encoding="utf-8"))
    assert meta["name"] == "Written From The Paper" and meta["id"] == sid
    assert "found in the paper (Section 2)" in (paths.review / f"{sid}.md").read_text(encoding="utf-8")
    assert "Guessed From Abstract: " in llm.calls[0][1]                         # it was told what it rewrites
    assert [c["key"] for c in process.pending(paths)] == ["arxiv:9"]            # done, once


def test_a_papers_other_strategy_never_takes_over_the_main_ones_entry(paths, market):
    """Strategies found while an entry was rewritten inherited it, and 65 entries were overwritten (2027-01-02)."""
    sid = from_abstract(paths, market, name="Guessed From Abstract")
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    others = [{"name": "Sell in May", "description": "Hold SPY from November to April."}]
    run_batch(paths, market, FakeLLM([envelope(name="Main", other=others)], [py(GOOD_CODE)]), limit=1)
    side = [c for c in read_jsonl(paths.candidates) if c.get("variant")]
    assert len(side) == 1 and "entry" not in side[0]
    # one queued before the repair still carries the entry, also in its runs: it is built on its own all the same
    append_jsonl(paths.candidates, [dict(side[0], key=f"{cand()['key']}#old", entry=sid)])
    append_jsonl(paths.runs, [{"key": f"{cand()['key']}#old", "date": "2026-11-01", "id": sid, "entry": sid,
                               "outcome": "loose", "text_source": "full text"}])
    append_jsonl(paths.reopen, [{"key": f"{cand()['key']}#old", "date": "2026-12-01", "why": "x"}])
    queue = process.pending(paths)
    assert {c["key"].split("#")[1] for c in queue} == {"sell-in-may", "old"} and not any(c.get("entry") for c in queue)
    recs = run_batch(paths, market, FakeLLM([envelope(name="Side")] * 2, [py(GOOD_CODE)] * 2))
    assert {r["outcome"] for r in recs} == {"published"} and sid not in {r["id"] for r in recs}
    assert json.loads((paths.strategies / sid / "meta.json").read_text(encoding="utf-8"))["name"] == "Main"
    # an entry of its own it may rewrite
    made = process.makers(read_jsonl(paths.runs))
    assert process.may_rewrite(recs[0]["key"], recs[0]["id"], made) and not process.may_rewrite(recs[0]["key"], sid, made)


def test_a_second_reading_is_told_of_the_strategies_still_waiting(paths, market):
    append_jsonl(paths.candidates, [cand()])
    others = [{"name": "Sell in May", "description": "Hold SPY from November to April."}]
    run_batch(paths, market, FakeLLM([envelope(other=others)], [py(GOOD_CODE)]), limit=1)
    assert process.siblings(paths, cand()) == ["Sell in May: Hold SPY from November to April."]
    side = process.pending(paths)[0]
    assert not any("Sell in May" in s for s in process.siblings(paths, side))


def test_papers_that_promise_an_exact_copy_come_before_rewrites(paths, market):
    sid = from_abstract(paths, market, name="Guessed From Abstract")
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    append_jsonl(paths.candidates, [
        cand("arxiv:8", title="A plain paper", abstract="Nothing much.", priority=99.0),
        cand("arxiv:9", title="Month-end trading in SPY", abstract="We backtest a trading strategy on the SPY ETF.")])
    queue = process.pending(paths)
    assert discover.is_copyable(queue[0]) and [c["key"] for c in queue] == ["arxiv:9", cand()["key"], "arxiv:8"]
    assert queue[1]["entry"] == sid


def test_side_strategies_never_shrink_the_main_one():
    """"Value and Momentum Everywhere" came back as commodities only: stocks and currencies had entries (2026-12-29)."""
    main = extract.user_prompt(cand(), "text", "a copy", ["FX blend: x"], "Everywhere: y")
    assert "Everywhere: y" in main and "never leave a part of the main strategy out" in main
    side = extract.user_prompt(cand(variant="FX: x", entry="fx"), "text", "a copy", ["Everywhere: y"], "FX: x")
    assert "Do not describe these again" in side and "main strategy was written from" not in side


def test_a_failed_rewrite_leaves_the_entry_and_is_tried_once_more(paths, market):
    sid = from_abstract(paths, market, name="Guessed From Abstract")
    before = (paths.strategies / sid / "meta.json").read_bytes()
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    refuse = lambda p, s, has_code: (False, "pytest exited 1")  # noqa: E731
    recs = run_batch(paths, market, FakeLLM([envelope()], [py(GOOD_CODE)]), gate=refuse)
    assert recs[0]["outcome"] == "failed"
    assert (paths.strategies / sid / "meta.json").read_bytes() == before        # the old version is back
    assert (paths.strategies / sid / "strategy.py").exists()
    assert process.pending(paths, today=TODAY) == []
    week = TODAY + timedelta(days=settings.FAILED_RETRY_DAYS)
    assert [c["entry"] for c in process.pending(paths, today=week)] == [sid]
    append_jsonl(paths.runs, [dict(recs[0], date=week.isoformat())])
    assert process.pending(paths, today=week + timedelta(days=90)) == []

    def crash(*_):
        raise RuntimeError("out of memory")

    with pytest.raises(RuntimeError):
        process.process_one(cand(entry=sid), FakeLLM([envelope()], [py(GOOD_CODE)]), paths, TODAY, fetch=fake_text,
                            tickers=no_tickers, validator=lambda f: validate_folder(f, market), gate=crash,
                            log=lambda m: None)
    assert (paths.strategies / sid / "meta.json").read_bytes() == before


LOOSE = {"confidence": "low", "deviations": ["The paper has no trading rule"], "data_needed": [], "free_data": True}


@pytest.mark.parametrize("answer", [envelope("reject"), envelope("not_replicable")])
def test_an_entry_the_paper_allows_no_copy_of_is_kept_as_a_loose_one(paths, market, answer):
    sid = from_abstract(paths, market)
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    recs = run_batch(paths, market, FakeLLM([answer]))
    assert recs[0]["outcome"] == "loose" and recs[0]["id"] == sid
    meta = json.loads((paths.strategies / sid / "meta.json").read_text(encoding="utf-8"))
    assert meta["status"] == "active" and extract.schema_problems(meta) == []
    assert meta["replication"]["confidence"] == "low" and meta["replication"]["compared"] == TODAY.isoformat()
    assert meta["replication"]["deviations"][-1].startswith("Not a faithful copy of the paper: ")
    assert (paths.strategies / sid / "strategy.py").exists() and process.pending(paths) == []


@pytest.mark.parametrize("answer", [envelope(replication=LOOSE),
                                    envelope().replace(QUOTE, "words that are nowhere in this paper")])
@pytest.mark.parametrize("rewrite", [False, True])
def test_a_loose_copy_is_built_and_listed_as_loose(paths, market, answer, rewrite):
    sid = from_abstract(paths, market) if rewrite else None
    append_jsonl(*((paths.texts, [dict(FOUND, key=cand()["key"])]) if rewrite else (paths.candidates, [cand()])))
    recs = run_batch(paths, market, FakeLLM([answer, answer], [py(GOOD_CODE)]))
    assert recs[0]["outcome"] == "published" and recs[0]["id"] == (sid or recs[0]["id"])
    rep = json.loads((paths.strategies / recs[0]["id"] / "meta.json").read_text(encoding="utf-8"))["replication"]
    assert rep["confidence"] == "low" and rep["compared"] == TODAY.isoformat() and process.pending(paths) == []


def test_a_pattern_the_paper_only_measures_is_built_and_says_so(paths, market):
    append_jsonl(paths.candidates, [cand()])
    pattern = dict(LOOSE, confidence="high", from_pattern=True)                     # it may not call itself a copy
    recs = run_batch(paths, market, FakeLLM([envelope(replication=pattern)], [py(GOOD_CODE)]))
    assert recs[0]["outcome"] == "published"
    meta = json.loads((paths.strategies / recs[0]["id"] / "meta.json").read_text(encoding="utf-8"))
    rep = meta["replication"]
    assert rep["confidence"] == "low" and rep["from_pattern"] and rep["deviations"][0] == extract.OUR_RULE
    assert extract.schema_problems(meta) == [] and process.pending(paths) == []


@pytest.mark.parametrize("grade, outcome, confidence", [("exact", "published", "high"), ("close", "published", "medium"),
                                                        ("loose", "loose", "low"), ("rewrite", "published", "high")])
def test_entries_of_an_older_standard_are_compared_with_their_paper_once(paths, market, grade, outcome, confidence):
    append_jsonl(paths.candidates, [cand()])
    sid = run_batch(paths, market, FakeLLM([envelope(name="Old Entry")], [py(GOOD_CODE)]))[0]["id"]
    assert process.pending(paths) == []                                     # written by today's standard
    runs = read_jsonl(paths.runs)
    paths.runs.write_text("".join(json.dumps({k: v for k, v in r.items() if k != "standard"}) + "\n" for r in runs),
                          encoding="utf-8")
    assert [(c["entry"], c["audit"]) for c in process.pending(paths)] == [(sid, True)]
    assert metrics.compute(paths)["library_to_grade"] == 1
    code = (paths.strategies / sid / "strategy.py").read_bytes()
    seen = []

    def second(system, prompt):
        seen.append(system)
        return f'```json\n{json.dumps({"grade": grade, "why": "a reason"} if len(seen) == 1 else {"mistakes": []})}\n```'

    again = grade == "rewrite"
    llm = FakeLLM([envelope(name="New Entry")] * again, [py(GOOD_CODE)] * again)
    recs = run_batch(paths, market, llm, check_llm=second)
    assert recs[0]["outcome"] == outcome and recs[0]["id"] == sid and "grade the copy" in seen[0]
    meta = json.loads((paths.strategies / sid / "meta.json").read_text(encoding="utf-8"))
    assert meta["name"] == ("New Entry" if again else "Old Entry") and extract.schema_problems(meta) == []
    assert meta["replication"]["confidence"] == confidence and meta["replication"]["compared"] == TODAY.isoformat()
    assert (paths.strategies / sid / "strategy.py").read_bytes() == code
    assert process.pending(paths) == []                                     # once


def test_a_rewrite_for_another_market_is_a_new_entry(paths, market, monkeypatch):
    """The live record cannot go on from stocks to currencies, so the old entry ends and a new one starts."""
    sid = from_abstract(paths, market)
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    monkeypatch.setattr(process.coder, "run", lambda meta, *a: coder.CodeResult(True, GOOD_CODE, {}, 1, True))
    recs = run_batch(paths, market, FakeLLM([envelope(instruments=["EUR_USD", "GBP_USD"])]))
    assert recs[0]["outcome"] == "published" and recs[0]["id"] == f"{sid}-2"
    old = json.loads((paths.strategies / sid / "meta.json").read_text(encoding="utf-8"))
    assert old["status"] == "retired" and f"{sid}-2" in old["status_reason"]
    assert process.pending(paths) == []


def test_a_paper_reopened_on_the_day_it_failed_is_read_once_more_not_again_and_again(paths):
    k = cand()["key"]
    failed = {"key": k, "date": "2027-01-02", "outcome": "failed", "id": "new-try", "entry": "old-entry"}
    append_jsonl(paths.reopen, [{"key": k, "date": "2027-01-02", "why": "longer lookbacks", "runs": 1}])
    assert process.reopened(paths, [failed]) == {k: "old-entry"}
    assert process.reopened(paths, [failed, {"key": k, "date": "2027-01-02", "outcome": "error"}]) == {k: "old-entry"}
    assert process.reopened(paths, [failed, dict(failed, outcome="loose", id="old-entry")]) == {}


def test_a_reopened_paper_starts_with_a_clean_slate_of_crashes(paths):
    append_jsonl(paths.candidates, [cand()])
    k = cand()["key"]
    crash = {"key": k, "date": "2026-12-20", "outcome": "error", "reason": "InvalidURL"}
    append_jsonl(paths.runs, [crash] * settings.MAX_ERRORS_PER_CANDIDATE)
    assert process.pending(paths) == []
    append_jsonl(paths.reopen, [{"key": k, "date": "2027-01-02", "why": "the web address is read now"}])
    assert [c["key"] for c in process.pending(paths)] == [k]
    append_jsonl(paths.runs, [dict(crash, date="2027-01-03")] * settings.MAX_ERRORS_PER_CANDIDATE)
    assert process.pending(paths) == []


def test_other_entries_of_the_paper_are_named_when_it_is_read_again(paths, market):
    others = [{"name": "Sell in May", "description": "Hold SPY from November to April."}]
    append_jsonl(paths.candidates, [cand()])
    run_batch(paths, market, FakeLLM([envelope(other=others)], [py(GOOD_CODE)]), allow_abstract=True, limit=1,
              fetch=lambda c: (None, "abstract only"))
    run_batch(paths, market, FakeLLM([envelope(name="Sell In May Rule")], [py(GOOD_CODE)]), allow_abstract=True,
              fetch=lambda c: (None, "abstract only"))
    append_jsonl(paths.texts, [dict(FOUND, key=cand()["key"])])
    main, variant = process.pending(paths)
    assert variant["variant"].startswith("Sell in May") and variant["entry"]    # both share the paper's text
    llm = FakeLLM([envelope(), envelope()], [py(GOOD_CODE)] * 2)
    run_batch(paths, market, llm)
    prompts = [p for s, p in llm.calls if "extraction step" in s]
    assert "Leave them out of other_strategies" in prompts[0] and "Sell In May Rule" in prompts[0]
    assert "describe the authors' own version" in prompts[1]


def test_every_rule_needs_a_passage_that_is_in_the_paper():
    invented = envelope().replace(QUOTE, "buy after three down days and sell after five")
    llm = FakeLLM([invented, envelope()])
    ex = extract.run(cand(), llm, PAPER, "test", TODAY, set(), tickers=no_tickers)
    assert ex.attempts == 2 and ex.evidence == ["found in the paper (Section 2)"]
    assert "not in the paper" in llm.calls[1][1] and "<paper>" in llm.calls[1][1]       # it may look again
    ex = extract.run(cand(), FakeLLM([invented] * 2), PAPER, "test", TODAY, set(), tickers=no_tickers)
    assert ex.decision == "replicate" and ex.evidence == ["NOT found in the paper"]
    assert ex.meta["replication"]["confidence"] == "low"                                # and it says so
    own = json.dumps({"rule": 1, "where": None, "quote": None, "own_choice": "month-end rebalancing"})
    ours = re.sub(r'"evidence": \[.*?\]', f'"evidence": [{own}]', envelope())
    ex = extract.run(cand(), FakeLLM([ours]), PAPER, "test", TODAY, set(), tickers=no_tickers)
    assert ex.attempts == 1 and ex.evidence == ["our own choice: month-end rebalancing"]


def test_process_stops_on_claude_error_and_retries_later(paths, market):
    append_jsonl(paths.candidates, [cand("arxiv:2611.00001"), cand("arxiv:2611.00002", title="Another paper title")])
    recs = run_batch(paths, market, FakeLLM(fail_with=LLMError("usage limit reached")))
    assert len(recs) == 1 and recs[0]["outcome"] == "error" and recs[0]["stage"] == "llm"
    assert len(process.pending(paths)) == 2   # both still queued


def test_scheduled_runs_take_only_new_papers(paths, market, monkeypatch):
    monkeypatch.setattr(settings, "NEW_PAPERS_DAYS", 7)          # cand() was discovered 2026-11-20
    append_jsonl(paths.candidates, [
        cand("arxiv:old", title="An older paper title here", published="2026-11-12", priority=99.0),
        cand("arxiv:new", title="A brand new paper title", published="2026-11-13", priority=1.0),
        cand("doi:hand", title="Queued by hand paper title", published="2009-05-01", added_by_hand=True),
        cand("doi:nodate", title="Paper without a date title", published=None),
    ])
    assert [c["key"] for c in process.pending(paths, backlog=False, today=TODAY)] == ["doi:hand", "arxiv:new"]
    llm = FakeLLM([envelope("reject")] * 2)
    recs = run_batch(paths, market, llm, backlog=False, limit=None)   # the old papers do not fill the run
    assert sorted(r["key"] for r in recs) == ["arxiv:new", "doi:hand"]
    assert all(isinstance(r["seconds"], int) for r in read_jsonl(paths.runs))   # time per paper is recorded
    assert {c["key"] for c in process.pending(paths)} == {"arxiv:old", "doi:nodate"}   # backlog untouched
    assert "older backlog 2" in metrics.report(paths)


def test_a_new_paper_stays_new_until_it_is_processed(paths, monkeypatch):
    monkeypatch.setattr(settings, "NEW_PAPERS_DAYS", 30)
    late = cand("doi:late", published="2026-10-25", discovered="2026-11-20")    # listed 26 days late: new
    old = cand("doi:old", published="2026-10-20", discovered="2026-11-20")      # 31 days: backlog
    assert process.is_new(late) and not process.is_new(old)
    assert process.is_new(cand(published="2026-12-30"))                         # journals date some issues ahead
    append_jsonl(paths.candidates, [late, old])
    for today in (date(2026, 11, 21), date(2027, 3, 1)):                         # computer off for months
        assert [c["key"] for c in process.pending(paths, backlog=False, today=today)] == ["doi:late"]


def test_a_failed_paper_is_retried_once_a_week_later(paths):
    append_jsonl(paths.candidates, [cand()])
    key = cand()["key"]
    append_jsonl(paths.runs, [{"key": key, "outcome": "failed", "date": "2026-11-21"}])
    assert process.pending(paths, today=date(2026, 11, 27)) == []
    assert [c["key"] for c in process.pending(paths, today=date(2026, 11, 28))] == [key]
    append_jsonl(paths.runs, [{"key": key, "outcome": "failed", "date": "2026-11-28"}])
    assert process.pending(paths, today=date(2027, 1, 1)) == []                 # two failures: done
    assert metrics.compute(paths)["outcomes"] == {"failed": 1}                  # counted once


def test_a_failed_paper_is_retried_although_its_variant_is_in_the_library(paths):
    main = cand()
    variant = dict(main, key=f"{main['key']}#sell-in-may", parent_key=main["key"], variant="Sell in May: hold SPY")
    twin = dict(main, key="doi:10.1/the-same-paper")            # the same paper from another source
    append_jsonl(paths.candidates, [main, variant, twin])
    append_jsonl(paths.runs, [
        {"key": main["key"], "id": "main-x-2026", "outcome": "failed", "date": "2026-11-21"},
        {"key": variant["key"], "id": "variant-x-2026", "outcome": "published", "date": "2026-11-21"}])
    paper = {k: main.get(k) for k in ("doi", "arxiv_id", "title")}
    process.write_json(paths.strategies / "variant-x-2026" / "meta.json", {"paper": paper})
    assert process.pending(paths, today=date(2026, 11, 27)) == []
    assert [c["key"] for c in process.pending(paths, today=date(2026, 11, 28))] == [main["key"]]   # not the twin
    process.write_json(paths.strategies / "other-x-2026" / "meta.json", {"paper": paper})
    assert process.pending(paths, today=date(2026, 11, 28)) == []   # in the library from elsewhere: done


def test_intraday_papers_wait_for_alpaca_keys(paths, market, monkeypatch):
    from engine import alpaca
    monkeypatch.setattr(alpaca, "api_keys", lambda: None)
    append_jsonl(paths.candidates, [cand()])
    llm = FakeLLM([envelope(rebalance="I")])
    recs = run_batch(paths, market, llm)
    assert recs[0]["outcome"] == "deferred" and not any(paths.strategies.iterdir())
    assert len(llm.calls) == 1                                   # extraction only, no code call
    assert process.pending(paths) == []                          # not retried while there are no keys
    monkeypatch.setattr(alpaca, "api_keys", lambda: ("id", "secret"))
    assert [c["key"] for c in process.pending(paths)] == [cand()["key"]]   # keys set: queued again
    assert "waiting for data" in paths.register.read_text(encoding="utf-8-sig")


def test_a_paper_waits_for_minute_history_and_goes_on_from_its_draft(paths, market, monkeypatch):
    """Minute history is only downloaded by the data vault at night, never while a paper waits for it."""
    monkeypatch.setattr(process.data, "missing_minutes", lambda tickers: ["SPY"])
    monkeypatch.setattr(process.data, "prefetch", lambda *a: pytest.fail("a paper run downloaded minute history"))
    append_jsonl(paths.candidates, [cand()])
    llm = FakeLLM([envelope(rebalance="I")])
    rec = run_batch(paths, market, llm)[0]
    assert rec["outcome"] == "deferred" and rec["needs"] == ["SPY"] and len(llm.calls) == 1
    assert process.pending(paths, today=TODAY) == []                                  # nothing to do yet
    late = TODAY + timedelta(days=settings.DATA_WAIT_DAYS)
    assert [c["key"] for c in process.pending(paths, today=late)] == [cand()["key"]]

    # the history is there: coded from the draft, without reading the paper again
    monkeypatch.setattr(process.data, "missing_minutes", lambda tickers: [])
    monkeypatch.setattr(process.data, "prefetch", lambda *a: [])
    monkeypatch.setattr(process.alpaca, "api_keys", lambda: ("id", "secret"))
    append_jsonl(paths.runs, [{"key": cand()["key"], "date": TODAY.isoformat(), "outcome": "error", "stage": "llm",
                               "reason": "usage limit"}])                             # changes nothing
    monkeypatch.setattr(process.coder, "run", lambda meta, *a: coder.CodeResult(True, GOOD_CODE, {}, 1, True))
    unread = FakeLLM(fail_with=LLMError("the paper was read again"))
    before = read_jsonl(paths.runs)
    rec = process.process_one(cand(), unread, paths, TODAY, tickers=no_tickers, log=lambda m: None,
                              gate=lambda p, sid, has_code: (True, "ok"))
    assert rec["outcome"] == "published" and rec["id"] == before[0]["id"] and unread.calls == []


def test_intraday_forex_is_turned_away_and_daily_forex_is_not():
    """No free source has complete minute prices of currencies (2026-12-25)."""
    meta = {"status": "active", "instruments": ["EUR_USD"], "rebalance": "I"}
    assert any("intraday forex is not available" in p for p in extract.semantic_problems(meta))
    assert not any("forex" in p for p in extract.semantic_problems(meta | {"rebalance": "D"}))


def test_a_paper_nobody_has_minute_data_for_is_rejected_in_the_end(paths, market, monkeypatch):
    monkeypatch.setattr(process.data, "missing_minutes", lambda tickers: ["SPY"])
    append_jsonl(paths.candidates, [cand()])
    run_batch(paths, market, FakeLLM([envelope(rebalance="I")]))
    late = TODAY + timedelta(days=settings.DATA_WAIT_DAYS)
    rec = process.process_one(cand(), FakeLLM(), paths, late, tickers=no_tickers, log=lambda m: None)
    assert rec["outcome"] == "rejected" and "no free minute data for SPY" in rec["reason"]


def test_daily_forex_data_outage_is_a_data_error_not_a_failed_paper(paths, market, monkeypatch):
    monkeypatch.setattr(process.data, "prefetch", lambda instruments, intraday: ["FRED hanging"])
    append_jsonl(paths.candidates, [cand()])
    llm = FakeLLM([envelope(instruments=["EUR_USD", "GBP_USD"])])
    recs = run_batch(paths, market, llm)
    assert recs[0]["outcome"] == "error" and recs[0]["stage"] == "data" and "FRED hanging" in recs[0]["reason"]
    assert len(llm.calls) == 1                                    # extraction only: no code call, no 30 minutes lost
    assert not process.counts_as_error(recs[0])                   # retried later, not the paper's fault


def test_time_budget_stops_starting_papers(paths, market):
    append_jsonl(paths.candidates, [cand("arxiv:2611.00001"), cand("arxiv:2611.00002", title="Another paper title")])
    recs = run_batch(paths, market, FakeLLM([envelope("reject")] * 2), max_minutes=0)
    assert recs == [] and len(process.pending(paths)) == 2


def test_pending_order_and_filters(paths, monkeypatch):
    append_jsonl(paths.candidates, [
        cand("arxiv:1", title="Low priority paper title", priority=1.0),
        cand("arxiv:2", title="High priority paper title", priority=9.0, title_hits=["momentum", "timing"]),
        cand("arxiv:3", title="Needs CRSP paper title", replicability="likely_not_free", priority=99.0),
        cand("arxiv:4", title="Errored too often title", priority=50.0),
    ])
    append_jsonl(paths.runs, [{"key": "arxiv:4", "outcome": "error"}] * settings.MAX_ERRORS_PER_CANDIDATE)
    # the usage limit hit arxiv:2 in many runs: not the paper's fault, so it never counts
    limit = {"key": "arxiv:2", "outcome": "error", "stage": "llm",
             "reason": "claude reported an error (error): You've hit your limit"}
    append_jsonl(paths.runs, [limit] * (settings.MAX_ERRORS_PER_CANDIDATE + 2))
    # likely_not_free papers are processed too, after the free-data ones
    assert [c["key"] for c in process.pending(paths)] == ["arxiv:2", "arxiv:1", "arxiv:3"]
    assert process.counts_as_error(dict(limit, reason="claude did not answer within 900 s"))
    assert [c["key"] for c in process.pending(paths, ["arxiv:3"])] == ["arxiv:3"]   # explicit key wins


def test_classics_are_queued_once_and_processed_last(paths):
    from pipeline import classics
    rows = [{"doi": "10.1111/j.1540-6261.1993.tb04702.x", "title": "Returns to buying winners and selling losers",
             "year": "1993", "first_author": "Jegadeesh", "journal": "The Journal of Finance", "note": "classic: momentum"}]

    def fetch(url):
        raise HttpError("offline")         # OpenAlex unreachable: the list's own facts are used

    append_jsonl(paths.candidates, [cand("arxiv:7", title="Old backlog paper title", priority=1.0,
                                             year=2015, published="2015-01-01")])
    assert classics.queue(paths, fetch=fetch, rows=rows, log=lambda m: None) == 1
    assert classics.queue(paths, fetch=fetch, rows=rows, log=lambda m: None) == 0      # already queued
    queued = process.pending(paths, backlog=True, today=TODAY)
    assert [c["key"] for c in queued] == ["arxiv:7", "doi:10.1111/j.1540-6261.1993.tb04702.x"]  # classics last
    assert queued[1]["classic"] and queued[1]["year"] == 1993
    assert process.pending(paths, backlog=False, today=TODAY) == []                  # never "new"
    prompt = extract.user_prompt(queued[1], None, "none")
    assert "# A classic paper" in prompt and "classic: momentum" in prompt


def test_volatility_dial_papers_wait_until_everything_else_is_done(paths):
    dial = cand("arxiv:8", title="Volatility Targeting for Equity Investors", priority=99.0,
                abstract="We scale an equity index position by its inverse realised volatility (volatility targeting).")
    hedged = cand("arxiv:9", title="Volatility-managed momentum", priority=1.0,
                  abstract="Volatility scaling of a long-short momentum portfolio.")      # has a signal: normal place
    classic = cand("doi:10.1/x", title="An old classic paper", classic=True, priority=1.0,
                   published="1993-01-01", year=1993)
    append_jsonl(paths.candidates, [dial, hedged, classic, cand("arxiv:10", title="Plain new paper", priority=1.0)])
    assert discover.is_vol_dial(dial) and not discover.is_vol_dial(hedged)
    order = [c["key"] for c in process.pending(paths, backlog=True, today=TODAY)]
    assert order[-2:] == ["doi:10.1/x", "arxiv:8"]                 # after the classics too
    new_only = [c["key"] for c in process.pending(paths, backlog=False, today=TODAY)]
    assert "arxiv:8" not in new_only and "arxiv:9" in new_only     # a new dial paper does not count as new
    append_jsonl(paths.candidates, [dict(dial, key="arxiv:11", added_by_hand=True)])
    assert process.pending(paths, backlog=True, today=TODAY)[0]["key"] == "arxiv:11"   # by hand: first


def test_allocation_and_rotation_papers_go_after_everything_but_the_volatility_dials(paths):
    rotation = cand("arxiv:20", title="Sector ETF Rotation With Momentum", priority=99.0,
                    abstract="A sector rotation strategy holds the three ETFs with the highest momentum each month.")
    phenomenon = cand("arxiv:21", title="Portfolio construction around the overnight return", priority=1.0,
                      abstract="We exploit the overnight return anomaly in a long-short portfolio.")
    dial = cand("arxiv:22", title="Volatility targeting", priority=1.0, abstract="Volatility targeting of an index.")
    classic = cand("doi:10.1/y", title="An old classic paper", classic=True, priority=1.0,
                   published="1993-01-01", year=1993)
    append_jsonl(paths.candidates, [dial, rotation, classic, phenomenon])
    assert discover.is_allocation(rotation) and not discover.is_allocation(phenomenon)
    order = [c["key"] for c in process.pending(paths, backlog=True, today=TODAY)]
    assert order == ["arxiv:21", "doi:10.1/y", "arxiv:20", "arxiv:22"]
    assert "arxiv:20" not in [c["key"] for c in process.pending(paths, backlog=False, today=TODAY)]
    assert metrics.compute(paths)["queue_new"] == len(process.pending(paths, backlog=False))      # status says the same
    # an allocation title is not saved by a phenomenon word that only the abstract mentions
    assert discover.is_allocation({"title": "Static Indexing Beats Tactical Asset Allocation",
                                   "abstract": "Gaps in the evidence; earnings and news matter less than costs."})
    assert discover.is_allocation({"title": "Why Naive 1/N Diversification Is Not So Naive", "abstract": "anomalies"})


def test_links_with_spaces_or_accents_are_encoded(monkeypatch):
    """Such a link raised an error that is not a network error, and five papers were dropped after three tries."""
    asked = []

    def urlopen(req, timeout):
        asked.append(req.full_url)
        return io.BytesIO(b"pdf")

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    for url in ("https://x.org/files/10_Kozmenko et al.pdf", "https://x.org/a\u2013b.pdf", "https://x.org/a%20b?q=c%3Ad&r=e+f"):
        assert http_get(url) == b"pdf"
    assert asked == ["https://x.org/files/10_Kozmenko%20et%20al.pdf", "https://x.org/a%E2%80%93b.pdf",
                     "https://x.org/a%20b?q=c%3Ad&r=e+f"]


def test_automatic_log_dumps_are_never_processed(paths):
    junk = cand("doi:10.5281/zenodo.1", title="LAB #5488 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2 #5487: FAILS_BENCH",
                abstract="IDEA: AUTO-FORWARDED from the Telegram/breakthrough stream: a forex sweep reversal engine.")
    append_jsonl(paths.candidates, [junk, cand("arxiv:12", title="A real momentum paper")])
    assert [c["key"] for c in process.pending(paths, backlog=True, today=TODAY)] == ["arxiv:12"]
    assert discover.assess(junk["title"], junk["abstract"])["kept"] is False


def test_a_failed_data_download_is_retried_later_not_dropped(paths):
    append_jsonl(paths.candidates, [cand("arxiv:5", title="Intraday paper title")])
    data_err = {"key": "arxiv:5", "outcome": "error", "stage": "data", "reason": "Alpaca minute data download failed"}
    append_jsonl(paths.runs, [dict(data_err, date="2026-12-09")] * 3)
    assert not process.counts_as_error(data_err)                   # not the paper's fault
    assert process.pending(paths, today=date(2026, 12, 10)) == []  # waits DATA_RETRY_DAYS
    assert [c["key"] for c in process.pending(paths, today=date(2026, 12, 13))] == ["arxiv:5"]
    append_jsonl(paths.runs, [dict(data_err, date="2026-12-09")] * (settings.MAX_DATA_ERRORS - 3))
    assert process.pending(paths, today=date(2026, 12, 30)) == []  # given up on eventually


def test_multi_strategy_paper_queues_variants(paths, market):
    append_jsonl(paths.candidates, [cand()])
    others = [{"name": "Sell in May", "description": "Hold SPY from November to April, T-bills otherwise."},
              {"name": "January effect", "description": "Hold IWM in January only."},
              {"name": "", "description": "malformed entries are dropped"}]
    recs = run_batch(paths, market, FakeLLM([envelope(other=others)], [py(GOOD_CODE)]))
    assert recs[0]["outcome"] == "published" and recs[0]["variants_queued"] == 2
    waiting = process.pending(paths)       # the paper is already in the library, its variants still wait
    assert [c["key"] for c in waiting] == [f"{cand()['key']}#sell-in-may", f"{cand()['key']}#january-effect"]
    assert waiting[0]["variant"].startswith("Sell in May: Hold SPY") and waiting[0]["parent_key"] == cand()["key"]
    # processing a variant: the prompt names it, its own variants are ignored, its id is new
    llm = FakeLLM([envelope(other=others)], [py(GOOD_CODE)])
    recs = run_batch(paths, market, llm, limit=1)
    assert "Implement only this one: Sell in May" in llm.calls[0][1]
    assert recs[0]["outcome"] == "published" and recs[0]["id"] == "trend-lovelace-2026-2"
    assert "variants_queued" not in recs[0] and len(process.pending(paths)) == 1
    assert metrics.compute(paths)["variants"] == 2


def test_metrics_funnel(paths, market):
    append_jsonl(paths.seen, [{"key": "arxiv:2611.00001", "kept": True}, {"key": "x", "kept": False}])
    append_jsonl(paths.candidates, [cand()])
    run_batch(paths, market, FakeLLM([envelope()], [py(BAD_CODE), py(GOOD_CODE)]))
    m = metrics.compute(paths)
    assert m["seen"] == 2 and m["kept"] == 1 and m["processed"] == 1
    assert m["outcomes"] == {"published": 1} and m["reached_code"] == 1
    assert m["first_try_pass"] == 0 and m["pass_after_repairs"] == 1
    assert "published (active)" in metrics.report(paths)


def test_noted_block_keeps_figures_with_a_source_only():
    found = {"sharpe": 1.2, "annual_return": None, "annual_vol": True, "source_note": " Abstract "}
    assert extract.noted_block(found) == {"sharpe": 1.2, "annual_return": None, "annual_vol": None,
                                          "source_note": "Abstract"}
    assert extract.noted_block({"sharpe": 1.2, "source_note": ""}) is None      # says not where it is from
    assert extract.noted_block({"sharpe": None, "source_note": "Abstract"}) is None
    assert extract.noted_block(None) is None


def test_an_index_and_the_dotted_contents_are_removed_and_nothing_else():
    from pipeline.fulltext import shorten, strip_indexes
    contents = "1 Introduction ........ 3\n2.1 Data . . . . . . . 12\n"
    body = "We buy the winners each month, as in 1993.\nThe spread is 0.8 ... 1.2 percent.\n" * 200
    table = "Index\nS&P 500 0.51 0.72 12\nNASDAQ 0.40 0.61 15\n" + "The next paragraph explains the table.\n" * 10
    index = "Subject Index\n" + "momentum, 12, 45–47\nreversal, short-term 8\n" * 40
    out = strip_indexes(contents + body + table + index)
    assert out == (body + table).strip()
    assert strip_indexes(body + table) == (body + table).strip()      # a table headed "Index" stays
    assert shorten(body.strip(), "pdf") == (body.strip(), "pdf")


def test_strip_references_keeps_appendices_and_removes_the_list():
    from pipeline.fulltext import strip_proof_appendices, strip_references

    body = "We buy the winners.\n" * 300
    refs = "References\n" + "Smith, J. (2001). A paper. Journal of Finance 56, 1-20.\n" * 60
    data = "Appendix A Variable definitions\nMomentum is the past 12-month return.\n"
    proofs = "Appendix B Proofs\n" + "Proof of Lemma 1. By Theorem 2 the claim follows.\n" * 40
    text = body + refs + data + proofs
    out = strip_proof_appendices(strip_references(text))
    assert "Smith" not in out and "Proof of Lemma" not in out
    assert "We buy the winners." in out and "Momentum is the past 12-month return." in out
    assert strip_references(body) == body.strip()
    contents = "Contents\nReferences 30\n" + body       # a table of contents line removes nothing
    assert "We buy" in strip_references(contents) and "References 30" in strip_references(contents)


def test_screen_rejects_only_on_a_clear_answer():
    from pipeline import screen

    cand = {"title": "t", "abstract": "a" * 400}
    assert screen.run(cand, lambda s, p: "REJECT: a bank profit study") == "a bank profit study"
    for answer in ("PASS", "I am not sure", ""):
        assert screen.run(cand, lambda s, p: answer) is None
    assert screen.applies(cand)
    assert not screen.applies(dict(cand, classic=True)) and not screen.applies(dict(cand, abstract="short"))


def test_every_claude_call_is_logged_with_its_tokens(paths):
    from pipeline import tokens
    from pipeline.llm import ClaudeCLI

    out = json.dumps({"result": "PASS", "total_cost_usd": 0.5, "usage": {
        "input_tokens": 2, "cache_creation_input_tokens": 30, "cache_read_input_tokens": 40,
        "output_tokens": 7, "output_tokens_details": {"thinking_tokens": 5}}})
    llm = ClaudeCLI(model="m", effort="low", run=lambda *a, **k: subprocess.CompletedProcess(a, 0, out, ""))
    tokens.watch(llm, paths, "screen", {"key": "doi:1"})
    llm("s", "p")
    llm("s", "p")
    rows = read_jsonl(paths.queue / "tokens.jsonl")
    assert [(r["step"], r["key"], r["output"], r["thinking"], r["ok"]) for r in rows] == [("screen", "doi:1", 7, 5, True)] * 2
    assert "1 papers, $1.000 each" in tokens.report(paths)


def test_pause_ends_by_itself(tmp_path):
    from datetime import datetime

    from pipeline.cycle import paused_until

    assert paused_until(tmp_path) is None
    (tmp_path / "pipeline").mkdir()
    (tmp_path / "pipeline" / "paused_until.txt").write_text("2026-12-26T06:00:00+00:00\n", encoding="utf-8")
    assert paused_until(tmp_path, datetime.fromisoformat("2026-12-26T05:00:00+00:00"))
    assert paused_until(tmp_path, datetime.fromisoformat("2026-12-26T07:00:00+00:00")) is None
