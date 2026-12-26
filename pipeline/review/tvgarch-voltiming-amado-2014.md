# Volatility Timing with a Time-Varying Long-Run Variance (Market-Hedged) (`tvgarch-voltiming-amado-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Conditional Correlation Models of Autoregressive Conditional Heteroscedasticity With Nonstationary GARCH Equations (Cristina Amado, Timo Teräsvirta, 2014). https://doi.org/10.1080/07350015.2013.847376
- Found by: openalex (`doi:10.1080/07350015.2013.847376`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly econometric, but it also tests volatility-timing portfolios built on variance forecasts with a time-varying long-run level, and these need only daily stock closes. Only the abstract is available, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise across stocks: build one (number of candidates x 480) matrix of G values and solve each two-parameter least-squares fit in closed form for all stocks at once. Only the GARCH recursion needs a loop over the 480 time steps.

The SP500 columns change over time, so select the eligible columns on each date from the last 481 rows and exclude SPY. Skip stocks with a zero or non-finite return variance. Do not forward-fill missing prices.

If fewer than 50 stocks are eligible, the cap of 0.02 cannot be met in full; return all zeros in that case. Break ties between candidates by taking the first, with the constant candidate listed first.

The long leg sums to 1 and the hedge is at most 1, so gross exposure never exceeds 2. Guard against floating-point excess.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tvgarch-voltiming-amado-2014 --match yes` (or `--match no --note "..."`)
