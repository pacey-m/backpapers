# Intermediate-Horizon Momentum, Months 12 to 7 (Korean Stocks) (`intermediate-momentum-korea-eom-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358#intermediate-horizon-momentum-months-12-to-7-s-p-500`); text used: full text (https://www.e-kjfs.org/upload/pdf/KJFS-2026-12-55-6-559.pdf), read in memory
- One of several strategies in this paper: Intermediate-Horizon Momentum, Months 12 to 7 (S&P 500): Each month-end, rank S&P 500 stocks on their total return over months t-12 to t-7, buy the top tenth and short the bottom tenth with equal weights, and hold for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors test months 12-to-7 momentum only on Korean KOSPI and KOSDAQ stocks, which we have no data for, and an S&P 500 version would move their rule to another country's market, which the instructions forbid. The S&P 500 and futures entries already listed from this paper appear to have the same problem and are worth reviewing.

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
      `python -m pipeline review intermediate-momentum-korea-eom-2026 --match yes` (or `--match no --note "..."`)
