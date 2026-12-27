# Low-Volatility Smart Beta Minus Cap Weighting (`lowvol-smartbeta-spread-malkiel-2014`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Is Smart Beta Really Smart? (Burton Gordon Malkiel, 2014). https://doi.org/10.3905/jpm.2014.40.5.127
- Found by: openalex (`doi:10.3905/jpm.2014.40.5.127#low-volatility-smart-beta-hedged`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low-volatility smart beta hedged: Long the S&P 500 low-volatility ETF (SPLV) and short SPY in equal dollar amounts, rebalanced monthly, to test whether the low-volatility tilt adds return over cap weighting.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned spread, long a low-volatility S&P 500 ETF and short the cap-weighted S&P 500 ETF, needs only daily prices of SPLV and SPY. Only the abstract is available, so the exact construction is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return {"SPLV": 1.0, "SPY": -1.0} on every monthly decision date, including the first. The absolute weights sum to exactly 2, the engine's limit, so do not scale them up. No lookback is needed beyond a valid current close for both tickers; if either is missing (NaN), return zero weights for both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowvol-smartbeta-spread-malkiel-2014 --match yes` (or `--match no --note "..."`)
