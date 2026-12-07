# Cross-Asset Regime Oscillator Banded S&P 500 Exposure (`cross-asset-regime-oscillator-brooks-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Does a Transparent Cross-Asset Regime Oscillator Time the S&P 500? A Pre-Registered Test of a Public TradingView Indicator (Ryan Brooks, 2026). https://doi.org/10.2139/ssrn.7700598
- Found by: ssrn (`doi:10.2139/ssrn.7700598`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The oscillator is built from five daily price series that Yahoo provides (HYG/IEF, ^VIX, XLI/XLU, ^TNX minus ^IRX, DX-Y.NYB). The allocation rule is a simple banded equity exposure in SPY, so it can be implemented from the abstract with standard assumptions filling the gaps.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align all series on SPY's NYSE sessions and forward-fill the index tickers (^VIX, ^TNX, ^IRX, DX-Y.NYB), which can have holiday gaps or missing days. A z-score needs a full 252-session window; until all five are available, use whatever z-scores exist, and hold 0% SPY if none exist. If a standard deviation is 0 or NaN, treat that z-score as unavailable. Compare against the band thresholds with >= on the lower bound. On the first decision, set the weight from the band directly. Return 'no change' when the target SPY weight equals the currently held target.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cross-asset-regime-oscillator-brooks-2026 --match yes` (or `--match no --note "..."`)
