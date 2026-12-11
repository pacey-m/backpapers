# Real-Time Two-Regime Equity Overlay (Calm = Index, Turbulent = Cash) (`realtime-regime-overlay-varma-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Stable Parameters, Delayed Trades, Inflated Backtests: The Role of Hindsight Regime Labels (Samir Varma, 2026). https://doi.org/10.3905/jpm.2026.101
- Found by: openalex (`doi:10.3905/jpm.2026.101`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's main point is about hindsight bias in backtests, but it tests a concrete overlay: hold an equity index in calm regimes and cash in turbulent ones. The real-time version of that overlay labels each day with a regime model fitted to past daily returns only, which can be computed from daily index or ETF prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the Gaussian HMM in plain numpy. Use the scaled forward-backward algorithm for EM, and the scaled forward pass only for the final filtered probability. Each of the five ETFs is fitted independently on every decision date.

If fewer than 500 returns are available, use all available returns, but require at least 250. Until then the ETF's weight is 0.

Drop NaN returns. Keep everything deterministic: no random initialisation.

To reduce churn, return 'no change' when no slice's state flips. Weights stay at exactly 0 or 0.20 per ETF.

If EM produces degenerate variances, apply the 1e-8 floor and still label the larger-variance state as turbulent.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review realtime-regime-overlay-varma-2026 --match yes` (or `--match no --note "..."`)
