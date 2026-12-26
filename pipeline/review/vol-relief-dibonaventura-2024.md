# High-Volatility Relief Trade on Stocks and High Yield versus Treasuries (`vol-relief-dibonaventura-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: How Do Macro-Financial Factors Influence Asset Classes' Performance? An Empirical Analysis (Luca Di Bonaventura, Riccardo Morini, 2024). https://doi.org/10.21203/rs.3.rs-5431562/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-5431562/v1#high-volatility-relief-trade`); text used: open-access PDF (https://www.researchsquare.com/article/rs-5431562/latest.pdf), read in memory, references and proofs removed (3,607 characters)
- One of several strategies in this paper: High-volatility relief trade: Monthly: when the composite of ^VIX and ^MOVE is above the top quartile of its trailing history and has started to fall over the last month, go long SPY and HYG and short IEF until it returns to its median; otherwise stay in cash. It builds on the paper's finding that risk assets gain most when volatility falls from high levels.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only daily closes of ^VIX and ^MOVE, and the trade uses liquid ETFs. It is an episodic volatility-reversal trade on a risk-asset versus Treasury spread, though the paper only suggests it indirectly through conditional averages.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe order: SPY, HYG, IEF, ^VIX, ^MOVE. Build month-end values by grouping the daily history by calendar month and taking the last non-missing close of each index; the history ends on the decision date, so the last group is the current month. Drop months where either index is missing, then keep the last 33. The first month of a 700-session window may be partial, but its last close is still a valid month-end. Use std with ddof=1; if either std is zero or not finite, treat it as no signal (stay flat if flat, hold if in the trade). Use np.percentile or pandas quantile with linear interpolation. 'In the trade' means a non-zero SPY position is currently held. While in the trade and above the median, return 'no change'. Exit and re-entry cannot happen on the same date. If the current month's index value is missing on the decision date, the latest available close in that month is used.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-relief-dibonaventura-2024 --match yes` (or `--match no --note "..."`)
