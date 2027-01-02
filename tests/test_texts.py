"""Finding a free copy of a paper (pipeline/texts.py), with a made-up web."""
from __future__ import annotations

import json
import shutil
from datetime import date, timedelta
from urllib.parse import unquote_plus

import pytest

from pipeline import fulltext, settings, texts
from pipeline.store import HttpError, Paths, append_jsonl, read_jsonl

TODAY = date(2026, 12, 28)
TITLE = "Overnight Momentum in Commodity Futures"
CAND = {"key": "doi:10.1/abc", "doi": "10.1/abc", "openalex_id": "W1", "title": TITLE,
        "authors": ["Ada Lovelace"], "pdf_url": None}
BODY = "We buy the winners and sell the losers. " * 500
PAPER = f"{TITLE}\nAda Lovelace\nIntroduction\n{BODY}\nConclusion\nIt works."


EMPTY_FEED = '<feed xmlns="http://www.w3.org/2005/Atom"></feed>'
NOTHING = '{"results": []}'


class Web:
    """URL -> page; everything else is a 404. Counts what was asked."""

    def __init__(self, pages: dict[str, str | int]):
        self.pages = pages | {"https://export.arxiv.org": EMPTY_FEED, "https://api.openalex.org": NOTHING,
                              "https://api.core.ac.uk": NOTHING, "https://api.openaire.eu": NOTHING}
        self.asked: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.asked.append(unquote_plus(url))
        for start, page in self.pages.items():
            if unquote_plus(url).startswith(start):
                if isinstance(page, int):
                    raise HttpError(f"HTTP {page} for {url}")
                return page.encode()
        raise HttpError(f"HTTP 404 for {url}")


@pytest.fixture(autouse=True)
def _fast(monkeypatch):
    monkeypatch.setattr(texts, "PAUSE_S", 0)
    monkeypatch.setattr(texts, "ARXIV_API_PAUSE_S", 0)
    monkeypatch.setattr(texts, "CORE_PAUSE_S", 0)
    monkeypatch.setattr(texts, "CORE_WAIT_S", 0)
    monkeypatch.setattr(texts, "ADDED", {"core": "2026-12-28"})
    monkeypatch.setattr(texts, "pdf_to_text", lambda data: data.decode()[5:])      # "%PDF-" + the text


@pytest.fixture
def paths(tmp_path):
    p = Paths.under(tmp_path)
    p.queue.mkdir(parents=True)
    return p


def work(title=TITLE, *locations) -> str:
    return json.dumps({"results": [{"id": "https://openalex.org/W1", "display_name": title,
                                    "authorships": [{"author": {"display_name": "Ada Lovelace"}}],
                                    "locations": list(locations)}]})


def place(pdf=None, page=None, free=True) -> dict:
    return {"pdf_url": pdf, "landing_page_url": page, "is_oa": free}


def look(paths, web, cand=CAND, post=lambda url, data: b"[null]"):
    texts.look(paths, [cand], TODAY, fetch=web, post=post, log=lambda m: None)
    return texts.known(paths)[texts.paper_key(cand)]


def test_every_free_location_is_tried_and_only_the_link_is_kept(paths):
    web = Web({"https://api.openalex.org/works?filter=openalex:W1": work(
                   TITLE, place("https://journal.com/x.pdf"), place(None, "https://uni.edu/record/7"),
                   place(None, "https://journal.com/paywall", free=False)),
               "https://journal.com/x.pdf": 403,
               "https://uni.edu/record/7": '<meta name="citation_pdf_url" content="https://uni.edu/7/paper.pdf">',
               "https://uni.edu/7/paper.pdf": "%PDF-" + PAPER})
    rec = look(paths, web)
    assert rec["url"] == "https://uni.edu/7/paper.pdf" and rec["chars"] == len(PAPER)
    assert "https://journal.com/paywall" not in web.asked
    assert "winners" not in paths.texts.read_text(encoding="utf-8")            # never the text itself
    text, source = texts.read(CAND, paths, TODAY, web)
    assert text.startswith(TITLE) and "uni.edu" in source
    variant = dict(CAND, key="doi:10.1/abc#second", parent_key=CAND["key"])
    assert texts.read(variant, paths, TODAY, web)[0] == text                   # one paper, one text


def test_another_paper_or_a_preview_is_not_taken(paths):
    web = Web({"https://api.openalex.org/works?filter=openalex:W1": work(
                   TITLE, place("https://a.org/other.pdf"), place("https://a.org/preview.pdf")),
               "https://a.org/other.pdf": "%PDF-A Survey of Bond Pricing\nAda Lovelace\n" + BODY,
               "https://a.org/preview.pdf": "%PDF-" + PAPER[:3000]})
    rec = look(paths, web)
    assert rec["url"] is None
    assert rec["tried"]["https://a.org/other.pdf"] == "another paper"
    assert rec["tried"]["https://a.org/preview.pdf"] == "too short or unreadable"
    n = len(web.asked)
    look(paths, web)
    assert len(web.asked) == n and texts.read(CAND, paths, TODAY, web)[0] is None      # not asked again so soon
    texts.look(paths, [CAND], TODAY + timedelta(days=settings.TEXT_RETRY_DAYS), fetch=web,
               post=lambda u, d: b"[null]", log=lambda m: None)
    assert len(web.asked) > n


def test_working_papers_are_found_by_title(paths):
    found = work("Overnight momentum in commodity futures.", place("https://fed.gov/wp12.pdf"))
    web = Web({"https://api.openalex.org/works?filter=title.search": found, "https://fed.gov/wp12.pdf": "%PDF-" + PAPER})
    assert look(paths, web)["url"] == "https://fed.gov/wp12.pdf"
    assert not texts.same_paper("Overnight Momentum in Commodity Futures", ["Someone Else"], CAND)
    assert not texts.same_paper("Momentum in Bond Futures", ["Ada Lovelace"], CAND)


def core(*works) -> str:
    return json.dumps({"results": [{"title": t, "authors": [{"name": a}], "sourceFulltextUrls": u and [u],
                                    "downloadUrl": "https://core.ac.uk/download/1.pdf"} for t, a, u in works]})


def test_core_finds_the_copy_in_a_university_archive(paths):
    pdf = "https://eprints.uni.edu/1.pdf"
    web = Web({"https://api.core.ac.uk/v3": core((TITLE, "Lovelace, Ada", ""), ("Momentum in Bonds", "Ada Lovelace", pdf + "x"),
                                              (TITLE, "Lovelace, Ada", pdf)), pdf: "%PDF-" + PAPER})
    assert look(paths, web)["url"] == pdf and not any(u.endswith("pdfx") or "//core.ac.uk" in u for u in web.asked)


def test_openaire_ties_the_doi_to_a_copy_in_another_archive(paths):
    pdf = "https://www.econstor.eu/1.pdf"
    other = {"pids": [{"value": "10.1/other"}], "instances": [{"urls": [pdf + "x"]}]}
    hit = {"pids": [], "instances": [{"alternateIdentifiers": [{"value": "10.1/PAPER"}], "urls": [pdf]}]}
    web = Web({"https://api.openaire.eu/graph": json.dumps({"results": [other, hit]}), pdf: "%PDF-" + PAPER})
    paper = dict(CAND, doi="10.1/paper")
    texts.look(paths, [paper], TODAY, fetch=web, post=lambda u, d: b"[null]", log=lambda m: None)
    assert texts.known(paths)[CAND["key"]]["url"] == pdf and not any(u.endswith("pdfx") for u in web.asked)


@pytest.mark.parametrize("top", ["Supplement to", "Online Appendix for", "Internet Appendix to:"])
def test_a_supplement_is_not_the_paper(top):
    assert texts.is_paper(PAPER, CAND) and not texts.is_paper(f"{top} {PAPER}", CAND)


def test_core_is_asked_again_when_it_was_too_busy(paths):
    """Its allowance for the day: after a second refusal the other papers keep their turn for tomorrow."""
    many = [dict(CAND, key=f"doi:10.1/{i}", doi=f"10.1/{i}", openalex_id=f"W{i}") for i in range(3 * texts.CORE_TITLES)]
    web = Web({"https://api.core.ac.uk/v3": 429})
    texts.look(paths, many, TODAY, fetch=web, post=lambda u, d: b"[null]", log=lambda m: None)
    assert sum("core.ac.uk" in u for u in web.asked) == 2
    assert all(rec["unasked"] == ["core"] for rec in texts.known(paths).values())


def test_papers_looked_up_before_core_was_added_are_asked_there_only(paths):
    pdf = "https://eprints.uni.edu/1.pdf"
    append_jsonl(paths.texts, [{"key": CAND["key"], "date": "2026-12-27", "url": None}])
    web = Web({"https://api.core.ac.uk/v3": core((TITLE, "Ada Lovelace", pdf)), pdf: "%PDF-" + PAPER})
    assert look(paths, web)["url"] == pdf
    assert all("api.core.ac.uk" in u or u == pdf for u in web.asked)


@pytest.mark.parametrize("answer, found", [(404, True), (403, False)])
def test_the_internet_archive_stands_in_for_a_dead_link_never_for_a_refusal(paths, answer, found):
    pdf = "https://journal.com/open.pdf"
    web = Web({"https://api.openalex.org/works?filter=openalex:W1": work(TITLE, place(pdf)), pdf: answer,
               texts.WAYBACK + pdf: "%PDF-" + PAPER})
    assert look(paths, web)["url"] == (texts.WAYBACK + pdf if found else None)
    assert found or not any(texts.WAYBACK in u for u in web.asked)


def test_semantic_scholar_names_the_arxiv_version(paths):
    answer = [{"openAccessPdf": {"url": ""}, "externalIds": {"ArXiv": "1234.56789"}}]
    web = Web({"https://arxiv.org/html/1234.56789": f"<p>{PAPER}</p>"})
    assert look(paths, web, post=lambda u, d: json.dumps(answer).encode())["url"].endswith("html/1234.56789")


def test_ssrn_is_never_opened_and_nothing_personal_is_sent(paths):
    cand = dict(CAND, pdf_url="https://papers.ssrn.com/sol3/Delivery.cfm/1.pdf")
    web = Web({"https://api.openalex.org/works?filter=openalex:W1": work(
        TITLE, place("https://papers.ssrn.com/2.pdf"), place("https://sci-hub.se/3.pdf"),
        place(None, "https://doi.org/10.2139/ssrn.123"))})
    assert look(paths, web, cand)["url"] is None
    assert not any("ssrn" in u or "sci-hub" in u for u in web.asked)
    assert not any("mailto" in u or "email" in u for u in web.asked)


def test_a_redirect_to_ssrn_is_not_followed():
    from pipeline.store import _Redirects

    ask = _Redirects(texts.allowed)
    with pytest.raises(HttpError, match="not opened"):
        ask.redirect_request(None, None, 302, "", {}, "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1")


def test_a_site_that_keeps_refusing_is_left_alone():
    web = Web({"https://journal.com": 403})
    get = texts.Downloader(web)
    for i in range(20):
        with pytest.raises(HttpError):
            get(f"https://journal.com/{i}.pdf")
    assert len(web.asked) == texts.HOST_REFUSALS


def test_a_refusal_behind_a_doi_link_is_not_held_against_the_other_papers():
    web = Web({"https://doi.org": 403})
    get = texts.Downloader(web)
    for i in range(20):
        texts.try_links(CAND, [f"http://dx.doi.org/10.1/{i}", f"https://doi.org/10.1/{i}"], get, {})
    assert web.asked == [f"https://doi.org/10.1/{i}" for i in range(20)]


def test_a_pdf_saved_with_restrictions_is_read():
    import io

    from pypdf import PdfWriter


    w = PdfWriter()
    w.add_blank_page(100, 100)
    w.encrypt("", "owner", algorithm="AES-256")
    w.write(out := io.BytesIO())
    from pypdf import PdfReader
    assert fulltext.pdf_to_text(out.getvalue()) is None and len(PdfReader(out).pages) == 1     # blank, but it opens


def test_a_quote_is_found_across_line_breaks_and_hyphens():
    assert texts.contains("we rank stocks on their pre-\nvious month's ﬁrst return", "on their previous month's first return")
    assert not texts.contains("we rank stocks", "we rank bonds") and not texts.contains("abc", " .. ")


def test_a_paper_already_found_is_not_looked_up_again(paths):
    append_jsonl(paths.texts, [{"key": CAND["key"], "date": "2020-01-01", "url": "https://uni.edu/a.pdf"}])
    web = Web({})
    texts.look(paths, [CAND], TODAY, fetch=web, log=lambda m: None)
    assert web.asked == [] and len(read_jsonl(paths.texts)) == 1
    assert "1 of 1" in texts.report(paths)


def test_a_source_that_does_not_answer_is_asked_again_the_next_day(paths):
    """OpenAlex's free allowance ran out after 150 of 2,561 papers, and the rest counted as "no copy" (2026-12-28)."""
    other = dict(CAND, key="doi:10.1/xyz", doi="10.1/xyz", openalex_id="W2", title="Carry Trades in Emerging Market Bonds")
    both = [CAND, other]
    ask = lambda web, day: texts.look(paths, both, day, fetch=web, post=lambda u, d: b"[null, null]",  # noqa: E731
                                      log=lambda m: None)
    used_up = Web({"https://api.openalex.org/works?filter=title.search": 429})
    ask(used_up, TODAY)
    assert sum("openalex.org" in u for u in used_up.asked) == 2                 # all locations first, then one title
    recs = texts.known(paths)
    assert all(r["unasked"] == ["openalex titles"] for r in recs.values())
    assert texts.is_missing(recs[CAND["key"]], TODAY)                           # not twice a day
    web = Web({"https://api.openalex.org/works?filter=title.search:overnight": work(TITLE, place("https://fed.gov/1.pdf")),
               "https://fed.gov/1.pdf": "%PDF-" + PAPER})
    ask(web, TODAY + timedelta(days=1))
    assert not any("arxiv" in u or "fatcat" in u for u in web.asked)            # only what was not answered
    recs = texts.known(paths)
    assert recs[CAND["key"]]["url"] == "https://fed.gov/1.pdf" and "unasked" not in recs[other["key"]]
    assert texts.is_missing(recs[other["key"]], TODAY + timedelta(days=20))     # everyone answered: a month's rest


# --------------------------------------------------------------------------- #
# the web search (Claude names links, the program checks them)
# --------------------------------------------------------------------------- #
def searcher(*links):
    asked = []

    def llm(system, prompt):
        asked.append(prompt)
        return "```json\n" + json.dumps({"links": list(links)}) + "\n```"

    llm.asked = asked
    return llm


def test_a_paper_no_catalogue_knows_is_found_on_its_authors_page(paths):
    look(paths, Web({}))
    web = Web({"https://uni.edu/lovelace.pdf": "%PDF-" + PAPER, "https://uni.edu/other.pdf": "%PDF-Another\n" + BODY})
    llm = searcher("https://papers.ssrn.com/x.pdf", "http://127.0.0.1/x.pdf", "https://uni.edu/other.pdf",
                   "https://uni.edu/lovelace.pdf")
    assert texts.look_web(paths, [CAND], llm, TODAY, fetch=web, log=lambda m: None) == 1
    assert web.asked == ["https://uni.edu/other.pdf", "https://uni.edu/lovelace.pdf"]
    assert TITLE in llm.asked[0] and "Ada Lovelace" in llm.asked[0]
    rec = texts.known(paths)[CAND["key"]]
    assert rec["url"] == "https://uni.edu/lovelace.pdf" and "tried" not in rec and BODY[:30] not in json.dumps(rec)
    assert texts.look_web(paths, [CAND], llm, TODAY, fetch=web, log=lambda m: None) == 0 and len(llm.asked) == 1


def test_the_first_papers_are_searched_for_first(paths):
    """The library's own papers stand first in the list and again at its end: the first place counts."""
    a, b, c = ({"key": f"title:{x}", "title": f"{TITLE} {x}", "authors": ["Ada Lovelace"]} for x in "abc")
    texts.look(paths, [a, b, c], TODAY, fetch=Web({}), log=lambda m: None)
    llm = searcher()
    texts.look_web(paths, [a, b, c, a], llm, TODAY, limit=1, fetch=Web({}), log=lambda m: None)
    assert f"{TITLE} a" in llm.asked[0]


def test_a_web_search_without_result_is_not_repeated_for_half_a_year(paths):
    look(paths, Web({}))
    llm = searcher()
    quiet = dict(fetch=Web({}), log=lambda m: None)
    texts.look_web(paths, [CAND], llm, TODAY, **quiet)
    later = TODAY + timedelta(days=settings.TEXT_RETRY_DAYS)
    texts.look(paths, [CAND], later, fetch=Web({}), post=lambda url, data: b"[null]", log=lambda m: None)
    texts.look_web(paths, [CAND], llm, later, **quiet)                  # a later look in the catalogues keeps the date
    assert len(llm.asked) == 1
    texts.look_web(paths, [CAND], llm, TODAY + timedelta(days=settings.WEB_RETRY_DAYS), **quiet)
    assert len(llm.asked) == 2


def test_the_usage_limit_ends_the_web_search_and_loses_nothing(paths):
    look(paths, Web({}))
    before = paths.texts.read_bytes()

    def limit(system, prompt):
        raise texts.LLMError("You've hit your 5-hour limit")

    assert texts.look_web(paths, [CAND], limit, TODAY, fetch=Web({}), log=lambda m: None) == 0
    assert paths.texts.read_bytes() == before


def test_only_the_web_search_has_a_tool():
    from pipeline.llm import ClaudeCLI
    web, other = ClaudeCLI(web=True).command(paths), ClaudeCLI().command(paths)
    assert web[web.index("--tools") + 1] == web[web.index("--allowedTools") + 1] == "WebSearch"
    assert "--tools" not in other and other[other.index("--disallowedTools") + 1] == "*"


def test_a_link_escaped_twice_is_read_right():
    page = '<meta name="citation_pdf_url" content="https://uni.edu/cgi/view.cgi?article=7&amp;amp;context=papers">'
    assert texts.pdf_links(page, "https://uni.edu/7") == ["https://uni.edu/cgi/view.cgi?article=7&context=papers"]


def test_links_on_a_page_reached_by_a_redirect_belong_to_the_site_it_ended_on():
    from pipeline.store import Page
    file = "6d20e4ef-7741-419e-b2ea-0cb103bfa1dd"
    page = Page(f'<a href="/bitstreams/{file}/download">PDF</a>'.encode())
    page.url = "https://archive.uni.example/items/1"
    _, links = texts.open_link("https://hdl.handle.net/10024/1", lambda u: page)
    assert links == [f"https://archive.uni.example/server/api/core/bitstreams/{file}/content"]


@pytest.mark.skipif(not (shutil.which("tesseract") and shutil.which("pdftoppm")), reason="Tesseract is not installed")
def test_a_scanned_paper_is_read_from_its_pictures(tmp_path):
    import subprocess
    words = "Returns to Buying Winners and Selling Losers"

    def pdf(page: bytes, extra: bytes, more: tuple = ()) -> bytes:
        parts = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
                 b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R/Resources<<" + extra + b">>>>",
                 b"<</Length %d>>stream\n%s\nendstream" % (len(page), page), *more]
        out, at = b"%PDF-1.4\n", []
        for k, part in enumerate(parts, 1):
            at.append(len(out))
            out += b"%d 0 obj%s endobj\n" % (k, part)
        table = b"".join(b"%010d 00000 n \n" % x for x in at)
        n = len(parts) + 1
        return out + b"xref\n0 %d\n0000000000 65535 f \n%strailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % (n, table, n, len(out))

    typed = pdf(b"BT /F 20 Tf 60 700 Td (" + words.encode() + b") Tj ET", b"/Font<</F<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>>>")
    (tmp_path / "typed.pdf").write_bytes(typed)
    image = subprocess.run(["pdftoppm", "-r", "150", "-gray", tmp_path / "typed.pdf"], capture_output=True, check=True).stdout
    _, size, _, pixels = image.split(b"\n", 3)
    w, h = map(int, size.split())
    picture = b"<</Type/XObject/Subtype/Image/Width %d/Height %d/ColorSpace/DeviceGray/BitsPerComponent 8/Length %d>>stream\n%s\nendstream" % (
        w, h, len(pixels), pixels)
    scan = pdf(b"612 0 0 792 0 0 cm /I Do", b"/XObject<</I 5 0 R>>", (picture,))
    assert words in fulltext.pdf_to_text(scan)


def test_a_pdf_whose_letters_come_out_as_gibberish_is_read_by_eye(monkeypatch):
    import pypdf

    class Reader:
        def __init__(self, *_):
            self.pages = [type("P", (), {"extract_text": lambda self: "/LTXLGLW\\ 5LVN DQG " * 400})()]
    monkeypatch.setattr(pypdf, "PdfReader", Reader)
    monkeypatch.setattr(fulltext, "ocr", lambda data: "Liquidity Risk and Expected Stock Returns")
    assert fulltext.pdf_to_text(b"%PDF-1.4") == "Liquidity Risk and Expected Stock Returns"
    monkeypatch.setattr(fulltext, "ocr", lambda data: None)                       # not installed: as before
    assert fulltext.pdf_to_text(b"%PDF-1.4").startswith("/LTX")


def test_the_viewer_page_of_a_journal_leads_to_its_pdf():
    url = "http://www.journal.example/index.php/ejsd/article/view/324/321"
    assert texts.pdf_links("<title>View of it</title>", url)[0].endswith("/article/download/324/321")
