# Volatility-Managed Momentum with a Two-Year Bear-Market Switch (`vm-mom-bear-switch-mthembu-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The surviving strategy is a 12-1 momentum long-short factor scaled to constant volatility and switched off when the market's two-year return is negative. All of it can be computed from daily prices of S&P 500 members plus SPY. Only the abstract is available, so the details are standard choices from the literature.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rebalance only at month-end. Decile size is n = max(1, floor(0.1 * number of eligible stocks)); break ties by ticker order for determinism. For the 126-session volatility, use the daily pct_change of member closes over the window, fill NaN returns with 0, and take the dot product with the unscaled weights. Use the sample standard deviation (ddof=1). For the SPY 504-session return, if fewer than 505 SPY closes are available, treat the switch as off (stay invested) only if at least 252 closes exist; otherwise hold cash. The 2018 start has enough SPY history (data from 2015), so this edge case should rarely matter. SPY must always get weight 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 505 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vm-mom-bear-switch-mthembu-2026 --match yes` (or `--match no --note "..."`)
