# Pre-Holiday Effect in ADRs (`pre-holiday-adr-lobao-2019`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JEFAS-09-2018-0088/full/pdf?title=seasonal-anomalies-in-the-market-for-american-depository-receipts)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's strongest finding is a pre-holiday effect in ADRs, which can be traded with daily closes of ADR tickers around US market holidays. Details are filled in with standard choices and documented as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute NYSE holidays by rule, or from the gaps in the session calendar: a session H whose next weekday is not a session is a pre-holiday day. The code cannot see future dates, so the holiday dates must be generated from rules. Exclude cases where the only gap is a weekend. For Good Friday, use the Easter computus. The pre-holiday day H may be a Thursday (before Good Friday or Thanksgiving) or a Friday or Monday adjacent to a holiday. Only decide H-2 and H-1 as described. If H-2 is itself a holiday-adjacent pre-holiday session, there is no overlap in practice, so no special handling is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-holiday-adr-lobao-2019 --match yes` (or `--match no --note "..."`)
