# Sell in May into Minimum-Volatility ETF (SPY winter, USMV summer) (`sell-in-may-minvol-switch-fiore-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Tale of Two Anomalies: Higher Returns of Low‐Risk Stocks and Return Seasonality (Christopher Fiore, Atanu Saha, 2015). https://doi.org/10.1111/fire.12066
- Found by: openalex (`doi:10.1111/fire.12066#sell-in-may-into-low-vol-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: Sell in May into low-vol ETF: Hold SPY from November to April and USMV (min-vol ETF) or SHY from May to October, rebalanced monthly, which is the paper's long-only switch to low-risk stocks in summer.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a seasonal switch from the market in winter to low-risk stocks in summer. It can be built from SPY and USMV daily closes. It differs from the library's main entry for this paper and from plain sell-in-May (cash in summer), because summer money goes into a min-vol ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the decision date's calendar month: months 11,12,1,2,3,4 -> SPY 100%; months 5-10 -> USMV 100%. Both tickers have data since 2016, so no warm-up is needed. Return weights of 0 for the non-held ETF.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sell-in-may-minvol-switch-fiore-2015 --match yes` (or `--match no --note "..."`)
