# Day-of-the-Week Long Friday / Short Monday on Indian Equities (INDA) (`weekday-ls-inda-patel-2012`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: An Econometric Analysis of Bombay Stock Exchange: Annual Returns Analysis, Day-of-The-Week Effect and Volatility of Returns (Ritesh Jayantibhai Patel, Mitesh Patel, 2012). https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2677054_code1868461.pdf?abstractid=2677054&mirid=1&type=2
- Found by: openalex (`title:an econometric analysis of bombay stock exchange annual returns analysis day of the week effect and volatility of returns`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It tests for a day-of-the-week effect in Indian equities, which can be turned into a weekday long/short rule on a US-listed India ETF, with every detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight for next session: +1 if next session's weekday is Friday, -1 if next session's weekday is Monday, else 0. Determine the weekday from the next trading date in the index; on the last row, infer it from the following business day. INDA history starts in 2012.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-ls-inda-patel-2012 --match yes` (or `--match no --note "..."`)
