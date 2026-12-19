# Global Equities Momentum (Dual Momentum, GEM) (`dual-momentum-gem-antonacci-2014`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Dual Momentum Investing: An Innovative Strategy for Higher Returns with Lower Risk (Gary Antonacci, 2014). http://cds.cern.ch/record/2658919
- Found by: openalex (`title:dual momentum investing an innovative strategy for higher returns with lower risk`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The book's core Global Equities Momentum rule (relative momentum between US and ex-US equities, gated by absolute momentum against T-bills, with bonds as the fallback) can be computed from monthly ETF prices. Only the abstract (the table of contents) was available, so the rule follows the book's well-known GEM specification.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end adjusted closes. The 12-month return compares the current month-end with the month-end 12 months earlier, which needs at least 13 month-end observations. BIL has a tiny return, so ties are unlikely; if BIL data are missing at a decision, treat its return as 0. Weight on BIL is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dual-momentum-gem-antonacci-2014 --match yes` (or `--match no --note "..."`)
