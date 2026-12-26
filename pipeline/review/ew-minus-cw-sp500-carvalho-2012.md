# Equal-Weight minus Cap-Weight S&P 500 Spread (`ew-minus-cw-sp500-carvalho-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Demystifying Equity Risk–Based Strategies: A Simple Alpha plus Beta Description (Raul Leote de Carvalho, Xiao Long Lu, Pierre Moulin, 2012). https://doi.org/10.3905/jpm.2012.38.3.056
- Found by: openalex (`doi:10.3905/jpm.2012.38.3.056#equal-weight-minus-cap-weight-s-p-500`); text used: abstract only (no open full text)
- One of several strategies in this paper: Equal-weight minus cap-weight S&P 500: Each month, hold all point-in-time S&P 500 members in equal weights (+100%) and short SPY (-100%), capturing the small-size tilt the paper attributes to equal weighting.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Equal weighting all index members and shorting the cap-weighted index needs only daily prices of point-in-time S&P 500 members and SPY. It isolates the small-size tilt as a long-short spread, with no market beta to speak of.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe columns are the S&P 500 members plus SPY: exclude SPY from the equal-weight set before counting N. Do not forward-fill to make a stock eligible; it needs a non-NaN close on the decision date. The gross exposure is exactly the engine limit of 2, so guard against floating-point excess (for example, use a long weight of 0.999999/N per stock). No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ew-minus-cw-sp500-carvalho-2012 --match yes` (or `--match no --note "..."`)
