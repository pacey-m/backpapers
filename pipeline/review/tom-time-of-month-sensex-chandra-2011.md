# Turn-of-the-Month Effect in Indian Equities (BSE Sensex) (`tom-time-of-month-sensex-chandra-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Stock Market Anomalies: A Test of Calendar Effect in the Bombay Stock Exchange (BSE) (Abhijeet Chandra, 2011). https://www.indianjournaloffinance.co.in/index.php/IJF/article/view/72511
- Found by: openalex (`title:stock market anomalies a test of calendar effect in the bombay stock exchange bse`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a turn-of-the-month / time-of-the-month calendar effect in Sensex returns, which can be tested with daily closes of an India ETF (INDA) as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify sessions by calendar month in the INDA index. The decision on date t needs to know whether t is the second-to-last session of its month; this cannot be seen in the data on t, so use the calendar: the last two NYSE business days of the month, treating weekends as non-sessions and ignoring holidays (use the next-session data if available). A simpler, acceptable approximation: the second-to-last session is the session two before the last weekday of the month. Weight is 0 until INDA has enough history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-time-of-month-sensex-chandra-2011 --match yes` (or `--match no --note "..."`)
