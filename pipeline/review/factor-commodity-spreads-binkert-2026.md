# Volatility-Conditioned Reversion in Commodity Futures Spreads (`factor-commodity-spreads-binkert-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity (Balint Binkert, David Itkin, Paul Mangers Bastian, Josef Teichmann, 2026). https://doi.org/10.1111/mafi.70072
- Found by: openalex (`doi:10.1111/mafi.70072#factor-conditioned-commodity-futures-spreads`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/mafi.70072)
- One of several strategies in this paper: Factor-conditioned commodity futures spreads: The same VIX-conditioned spread-reversion rule, traded daily on related commodity futures pairs: CL=F/BZ=F, ZC=F/ZW=F, ZS=F/ZM=F and LE=F/HE=F, using cumulative-return series built from the back-adjusted prices.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea (trade a spread back towards a level that depends on a stochastic factor) can be tested on four related commodity futures pairs with daily prices. The VIX cannot join an all-futures universe, so realised E-mini S&P 500 volatility stands in as the factor.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe includes ES=F for the signal only; its weight is always 0. Compute daily returns from the back-adjusted prices, after forward-filling missing closes so a missing day gives a zero return. If a price is zero or negative, or a return is -100% or below, treat that day's return as 0. At least 252 + 21 + 1 sessions of history are needed. Starting the cumulative series at any constant is equivalent because the regression has an intercept. If the factor has no variance in the window, give all pairs weight 0. Always return the full target weights (never 'no change').

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-commodity-spreads-binkert-2026 --match yes` (or `--match no --note "..."`)
