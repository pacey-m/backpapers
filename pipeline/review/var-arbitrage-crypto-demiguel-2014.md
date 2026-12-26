# VAR Lead-Lag Arbitrage Across Major Cryptocurrencies (`var-arbitrage-crypto-demiguel-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Stock Return Serial Dependence and Out-of-Sample Portfolio Performance (Victor DeMiguel, Francisco J. Nogales, Raman Uppal, 2014). https://doi.org/10.1093/rfs/hhu002
- Found by: openalex (`doi:10.1093/rfs/hhu002#var-arbitrage-on-major-cryptocurrencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: VAR arbitrage on major cryptocurrencies: The same daily VAR(1) long-short rule on BTC-USD, ETH-USD, LTC-USD, XRP-USD, BCH-USD and ADA-USD, with a 250-day estimation window, to trade lead-lag and reversal effects among coins.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The VAR(1) long-short rule needs only daily closes, which exist for all six coins. Applying it to cryptocurrencies gives a different asset class from the main entry, though only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep only rows where all six closes are present (do not forward-fill), then take the last 252. The regressor matrix is 250 x 7 (intercept plus six lagged returns) and the response is 250 x 6; solve with numpy.linalg.lstsq. The regressors are the returns at positions 0..249 of the 251 returns and the responses those at positions 1..250; the forecast uses the return at position 250. Return explicit zero weights, not 'no change', when the conditions fail.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review var-arbitrage-crypto-demiguel-2014 --match yes` (or `--match no --note "..."`)
