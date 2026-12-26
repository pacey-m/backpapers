# Kernel-Regression Tactical Allocation across Hedge Fund Styles (`hf-tsa-anand-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Influence of Macroeconomic and BehavioralFactors on Tactical Strategy Allocation (TSA)for Funds of Hedge Funds (Gaurav Anand, Iliya Kutsarov, Thomas Maier, Marcus Storr, 2013). https://doi.org/10.3905/jwm.2013.16.2.063
- Found by: openalex (`doi:10.3905/jwm.2013.16.2.063`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea of timing hedge fund strategy allocations with a non-linear kernel regression on economic, volatility and behavioural factors can be tested with liquid ETFs standing in for the strategies and price-based proxies for the factors. Only the abstract is available and the OECD indicator and crowdedness measure must be proxied, so it is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align all series on the NYSE sessions in the history and forward-fill isolated missing closes. A sample at s needs at least 126 prior sessions of data for all ETFs. Compute sleeve daily returns from the leg returns (rebalanced daily), and the sleeve target as prod(1+r)-1 over s+1..s+21. If a factor has zero standard deviation, set its standardised value to 0. Compute kernel weights by subtracting the minimum squared distance before exponentiating, to avoid all-zero underflow. SPY's weight is negative only through the convertible sleeve.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hf-tsa-anand-2013 --match yes` (or `--match no --note "..."`)
