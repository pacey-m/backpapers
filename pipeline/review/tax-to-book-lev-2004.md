# Taxable Income to Book Income Stock Selection (`tax-to-book-lev-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Taxable Income, Future Earnings, and Equity Values (Baruch Itamar Lev, Doron Nissim, 2004). https://doi.org/10.2308/accr.2004.79.4.1039
- Found by: openalex (`doi:10.2308/accr.2004.79.4.1039`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the ratio of estimated taxable income to reported book income, which needs income-tax expense, deferred taxes and net income from company filings. Daily prices cannot approximate it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tax-to-book-lev-2004 --match yes` (or `--match no --note "..."`)
