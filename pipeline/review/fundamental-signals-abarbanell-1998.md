# Fundamental Analysis Signals from Financial Statements (`fundamental-signals-abarbanell-1998`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Abnormal returns to a fundamental analysis strategy. (Jeffery S. Abarbanell, Brian J. Bushee, 1998). https://doi.org/10.2308/tar-274315
- Found by: openalex (`doi:10.2308/tar-274315`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. Every signal in the paper comes from annual financial statements (inventories, receivables, margins, expenses, capital spending, taxes, audit opinions, employees). Daily prices cannot provide or approximate these.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.132, annual vol: None
- Where: Abstract: average 12-month cumulative size-adjusted abnormal return of 13.2% for the fundamental-signal portfolios. This is an abnormal return, not a raw annualised return; no Sharpe ratio is given in the abstract.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fundamental-signals-abarbanell-1998 --match yes` (or `--match no --note "..."`)
