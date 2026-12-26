# Long-Short 10-Month Moving-Average Timing on Diversified Futures (`sma10-ls-futures-wang-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: How Meb Faber Timing Model Inspired Improving Portfolio Construction in China (K. Philip Wang, 2024). https://doi.org/10.54254/2754-1169/72/20240658
- Found by: openalex (`doi:10.54254/2754-1169/72/20240658#10-month-sma-long-short-timing-on-diversified-futures`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: 10-month SMA long-short timing on diversified futures: Monthly, go long each futures market whose back-adjusted price is above its 10-month average of month-end values and short each one below it, in equal notional weights with gross exposure of 100%. Markets: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested long-short 10-month moving-average rule on diversified futures needs only daily futures prices. It differs clearly from a timing model on China's market, although only the abstract is available, so the details are assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily prices by calendar month, take the last non-missing value of each month, and use the last 10 of these, including the month of the decision date. Require all 10 to be present, otherwise the weight is 0. Divide by 12 always, not by the number of markets with a signal. Compare the price with the average directly (price > mean, price < mean) and do not take logs, since a back-adjusted series could in principle be non-positive. Return target weights for all twelve tickers on every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma10-ls-futures-wang-2024 --match yes` (or `--match no --note "..."`)
