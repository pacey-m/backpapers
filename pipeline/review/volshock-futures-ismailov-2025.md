# Own-Volatility Shock Timing Across Futures Markets (`volshock-futures-ismailov-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Integrating Volatility Shocks Into Financial Management Methodologies: Evidence From US Equity (Ismailov Dilshod Anvarjonovich, 2025). https://doi.org/10.54216/jier.010203
- Found by: openalex (`doi:10.54216/jier.010203#volatility-shock-timing-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Volatility-shock timing across futures markets: Monthly, long-short across ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F and 6J=F: go long a market if its own realised volatility (standard deviation of daily returns within the month) did not rise from the previous month, and short if it rose. Weights are equal, with gross exposure of 1; this adapts the paper's volatility-shock idea by using each market's realised volatility in place of the VIX.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned rule needs only daily futures returns to measure each market's monthly realised volatility and its change. It is a cross-asset, long-short signal based on each market's own volatility, so it is distinct from a VIX-based equity entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns per market on its own non-missing closes (dropna per column, then pct_change), then group by calendar year-month. Take the decision date's month as the current month and the calendar month before it as the previous one. The 700-session history is more than enough, so the first decision needs no special handling beyond the 15-return minimum. Equal volatilities count as 'did not rise' (long). Always return all eight weights, using 0 for unavailable markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volshock-futures-ismailov-2025 --match yes` (or `--match no --note "..."`)
