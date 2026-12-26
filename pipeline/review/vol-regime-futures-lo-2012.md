# Cross-Asset Volatility-Regime Switch in Non-Equity Futures (`vol-regime-futures-lo-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Adaptive Markets and the New World Order (corrected May 2012) (Andrew W. Lo, 2012). https://doi.org/10.2469/faj.v68.n2.6
- Found by: openalex (`doi:10.2469/faj.v68.n2.6#cross-asset-volatility-regime-premium-switch-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset volatility-regime premium switch (futures): Weekly, on ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F, 6J=F and 6A=F: hold each market long when its 21-session realised volatility is at or below its 504-session median and short when above, with equal notional of 1/8 each. This tests whether the sign of the risk premium flips with the volatility environment outside equities.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The volatility-regime idea (the reward for holding risk may turn negative when volatility is high) can be tested with daily futures settlements on eight non-equity markets. The instruments differ from an equity-based main entry, so its returns should not simply repeat it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each market's returns on its own non-missing closes (drop NaNs per column before pct_change), then rolling(21).std() with ddof=1, then take the last 504 non-NaN values and their median. A tie (current volatility equal to the median) counts as long. If a market has fewer than 504 volatility values, set its weight to 0. Return the full set of eight weights on every weekly decision date; there is no 'no change' state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-regime-futures-lo-2012 --match yes` (or `--match no --note "..."`)
