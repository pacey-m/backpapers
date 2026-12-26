# Harvesting the Volatility Risk Premium at Equity-Like Tail Risk (`volatility-premium-briere-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Exposure for Strategic Asset Allocation (Marie Brière, Alexandre Burgues, Ombretta Signori, 2010). https://doi.org/10.3905/jpm.2010.36.3.105
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.105`); text used: open-access PDF (https://dipot.ulb.ac.be/dspace/bitstream/2013/54307/1/RePEc_sol_wpaper_08-034.pdf), read in memory, references and proofs removed (7,077 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's volatility premium and long-volatility exposures can be approximated with a VIX short-term futures ETF, and its risk calibration uses only price history. The stand-alone premium strategy is used as the main entry, with variance swaps replaced by a short position in VIXY.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.31, annual return: 0.3713, annual vol: 0.1178
- Where: Table 1 (Appendix 3), VRP strategy (short 1-month S&P 500 variance swap, leveraged to the equity modified VaR, including the cash return), monthly returns, February 1990 to August 2008. Read from the open-access working paper version (CEB WP 08/034).

## Notes from extraction to coding
VIXY has had reverse splits; use adjusted closes and returns only. Drop NaNs on the joint SPY/VIXY frame before taking 21-row returns. Skewness = mean((r-m)^3)/s^3 and excess kurtosis = mean((r-m)^4)/s^4 - 3, with s the population standard deviation (ddof=0). Return weights for both tickers, with SPY set to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volatility-premium-briere-2010 --match yes` (or `--match no --note "..."`)
