# Cross-Asset Futures VAR Arbitrage (Daily Lead-Lag Long-Short) (`var-futures-demiguel-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Stock Return Serial Dependence and Out-of-Sample Portfolio Performance (Victor DeMiguel, Francisco J. Nogales, Raman Uppal, 2014). https://doi.org/10.1093/rfs/hhu002
- Found by: openalex (`doi:10.1093/rfs/hhu002#var-arbitrage-across-futures-asset-classes`); text used: abstract only (no open full text)
- One of several strategies in this paper: VAR arbitrage across futures asset classes: The same daily VAR(1) long-short rule (demeaned next-day forecasts, scaled to 100% long and 100% short) on futures from different asset classes: ES=F, ZN=F, CL=F, GC=F, ZC=F and 6E=F, with returns divided by each market's recent volatility before fitting and weighting.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The VAR(1) long-short rule needs only daily returns, so it can be run on six futures from different asset classes. Its instruments differ from the stock-portfolio main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the returns from the rows where all six closes are present. sigma(i,t) is returns.rolling(60).std().shift(1); s(i) is the unshifted rolling std at T. Use ddof=1. This needs 561 returns (500 pairs need 501 z values, each with 60 prior returns), about 562 closes, within the 700-session window. Fit with np.linalg.lstsq on the design matrix [1, z(t)] against all six z(t+1) columns at once. Return full target weights on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review var-futures-demiguel-2014 --match yes` (or `--match no --note "..."`)
