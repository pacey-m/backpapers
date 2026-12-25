# Low versus High Price-Earnings Stocks (Value-Growth ETF Proxy) (`ep-value-basu-1977`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: INVESTMENT PERFORMANCE OF COMMON STOCKS IN RELATION TO THEIR PRICE‐EARNINGS RATIOS: A TEST OF THE EFFICIENT MARKET HYPOTHESIS (S. Basu, 1977). https://doi.org/10.1111/j.1540-6261.1977.tb01979.x
- Found by: openalex (`doi:10.2307/2326304`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The stock-level P/E sort needs earnings data, but the core claim (low-P/E stocks beat high-P/E stocks) can be roughly tested with a long value ETF, short growth ETF spread. Those funds select stocks partly on earnings-to-price.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the same weights (RPV +1.0, RPG -1.0) on every monthly call once both have a valid close on the decision date; otherwise return zero weights. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ep-value-basu-1977 --match yes` (or `--match no --note "..."`)
