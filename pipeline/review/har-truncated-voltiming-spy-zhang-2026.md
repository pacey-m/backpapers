# Truncated HAR Volatility Timing on SPY (`har-truncated-voltiming-spy-zhang-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Forecasting S&P 500 Realized Volatility with Upper-Tail Truncation (Chen Zhang, 2026). https://doi.org/10.54691/v65fpc15
- Found by: openalex (`doi:10.54691/v65fpc15`); text used: open-access PDF (https://fsdjournal.net/pdf/2026/10.54691-v65fpc15.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's allocation exercise can be tested on SPY. Realized variance is proxied by squared daily returns, a capped HAR forecast of variance drives a mean-variance equity weight, and the rest is cash. Intraday realized variance is not available, which is a documented deviation.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports forecast losses and certainty-equivalent gains over HAR-RV (Table 4), not a Sharpe ratio.

## Notes from extraction to coding
Compute quantiles with numpy percentile on the window RV. Skip the decision if fewer than 250 observations or if the regression fails (return no change). Weights are fractions of NAV; the maximum is 1.5, within the gross limit of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review har-truncated-voltiming-spy-zhang-2026 --match yes` (or `--match no --note "..."`)
