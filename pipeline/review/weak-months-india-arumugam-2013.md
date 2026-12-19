# Indian Equity Weak-Month Calendar Rule (March, April, October) (`weak-months-india-arumugam-2013`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Stock Market Seasonality- Time Varying Volatility In The Emerging Indian Stock Market (A.Arumugam, 2013). https://doi.org/10.9790/487x-09687103
- Found by: openalex (`doi:10.9790/487x-09687103`); text used: open-access PDF (https://doi.org/10.9790/487x-09687103), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a descriptive seasonality study with no explicit strategy, but it identifies March, April and October as poor months for Indian stocks, which gives a testable calendar rule on an India ETF. Confidence is low because the rule is derived from the paper's finding, not stated by the authors.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date, determine the next calendar month from the date (December goes to January) and set the weight to -1 for months 3, 4 and 10, otherwise +1. INDA trades from 2012, so the warm-up is no issue.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weak-months-india-arumugam-2013 --match yes` (or `--match no --note "..."`)
