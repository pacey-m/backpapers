# Treasury Duration Timing on Curve Slope and the Forecast Policy Gap (`curve-policy-duration-yu-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Treasury Macro Lab: What drove Treasury losses, and which hedges helped? (Yu, 2026). https://doi.org/10.6084/m9.figshare.35528314.v1
- Found by: openalex (`doi:10.6084/m9.figshare.35528314.v1#curve-slope-and-policy-gap-duration-timing-strategy-c`); text used: full text (https://figshare.com/articles/preprint/Untitled_Item/35528314/1/files/73180396.pdf), read in memory
- One of several strategies in this paper: Curve-slope and policy-gap duration timing (Strategy C): Target duration of 6 + 4 × signal, where the signal is the sum of clipped expanding-window z-scores of the 10Y-2Y slope and of the 10Y yield minus the SPF four-quarter-ahead bill forecast, divided by four. It uses 2Y, 5Y and 10Y Treasuries, updated daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. Strategy C is a distinct, fully stated duration-timing rule, but half of its signal is the gap between the 10-year yield and the Survey of Professional Forecasters' bill-rate forecast. The engine has no survey forecasts, and using another measure of policy expectations would make it a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.55, annual return: -0.0235, annual vol: 0.04146
- Where: Strategy C (Curve), 2022-2025 evaluation window, net of financing and trading costs. Sharpe and CAGR are from the 'Evaluation window, 2022-2025' table (p. 1). Volatility is from the hedge-optimization text and table (p. 9, no overlay).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review curve-policy-duration-yu-2026 --match yes` (or `--match no --note "..."`)
