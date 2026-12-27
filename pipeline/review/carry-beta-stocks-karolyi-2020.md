# Currency Carry Beta Long-Short in US Stocks (`carry-beta-stocks-karolyi-2020`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Is Currency Risk Priced in Global Equity Markets? (George Andrew Karolyi, Ying Wu, 2020). https://doi.org/10.1093/rof/rfaa026
- Found by: openalex (`doi:10.1093/rof/rfaa026#carry-beta-long-short-in-us-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Carry-beta long-short in US stocks: Each month, sort S&P 500 members on their beta to a currency-ETF carry factor (FXA and FXC minus FXY and FXF), controlling for SPY and a dollar factor. Buy the top quintile and short the bottom quintile.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The carry-factor exposure of each stock can be estimated from daily prices of S&P 500 members, SPY and currency ETFs. It is a cross-sectional stock long-short built from the abstract, so it is only a loose proxy of the paper's global asset-pricing tests.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Compute returns without forward-filling missing prices (pct_change(fill_method=None)). Use the last 500 rows of returns.
- SPY and the six FX ETFs must be excluded from the stock cross-section; their weight is always 0.
- Regress each stock on its own valid-observation mask with numpy.linalg.lstsq, or in groups of stocks that share a mask.
- Require all six FX ETFs and SPY to have a return on a day for that day to be used.
- Break ties in the sort by ticker name so the result is deterministic.
- Long weights are +0.5/n each and short weights are -0.5/n each. The first decision is the first month-end with at least 250 factor returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-beta-stocks-karolyi-2020 --match yes` (or `--match no --note "..."`)
