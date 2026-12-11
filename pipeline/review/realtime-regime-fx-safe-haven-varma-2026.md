# Real-Time Two-State Regime Overlay on Yen and Swiss Franc vs Dollar (`realtime-regime-fx-safe-haven-varma-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Stable Parameters, Delayed Trades, Inflated Backtests: The Role of Hindsight Regime Labels (Samir Varma, 2026). https://doi.org/10.3905/jpm.2026.101
- Found by: openalex (`doi:10.3905/jpm.2026.101#real-time-regime-overlay-on-yen-and-franc-vs-dollar`); text used: abstract only (no open full text)
- One of several strategies in this paper: Real-time regime overlay on yen and franc vs dollar: The same two-state Gaussian regime overlay is applied to JPY and CHF held against the USD (short USD_JPY and short USD_CHF), using daily returns. Each currency position is held in calm states and flattened in turbulent ones, rebalanced daily.
- Model: claude-opus-5-5
- Decision: replicate. The abstract applies the same calm/turbulent regime overlay to the yen and the Swiss franc held against the dollar, and that can be built from daily currency-pair prices. It is a different asset class from the main equity-index entry (safe-haven currencies, whose large moves tend to be rises), so its returns should be distinct.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement Baum-Welch in numpy with scaled forward-backward recursions to avoid underflow. Use a deterministic initialisation: means = sample mean for both states; variances = 0.5x and 2x the sample variance; transition matrix [[0.95,0.05],[0.05,0.95]]; initial probabilities [0.5,0.5]. Floor each variance at 1e-10 to prevent collapse. After convergence, identify the turbulent state by its larger variance, not by its index. Drop NaN prices before computing returns. Process each pair independently. Fitting both pairs every day on 500 observations is cheap enough; caching is optional but must not change results. On any numerical failure, keep the previous target weight, or 0 if there is none.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review realtime-regime-fx-safe-haven-varma-2026 --match yes` (or `--match no --note "..."`)
