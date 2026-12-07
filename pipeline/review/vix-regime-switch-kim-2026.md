# VIX Regime Switch Between Sector Trend and RSI Mean Reversion (`vix-regime-switch-kim-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Behavioral Economics in the Stock Market: The Deviation From Expected Utility Theory (Michael Kim, 2026). https://doi.org/10.2139/ssrn.7728861
- Found by: ssrn (`doi:10.2139/ssrn.7728861`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's core claim is that the VIX regime decides whether mean-reversion or momentum rules work. A VIX-switched rule (trend-following in calm markets, RSI mean reversion in stressed markets) needs only daily ETF prices and ^VIX as a signal, so it can be tested. Only the abstract is available, so every detail is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
RSI uses Wilder smoothing (alpha = 1/14) on daily close-to-close changes; seed it with the full available history in the window (about 700 sessions), so values are stable. The 200-day SMA needs 200 sessions of history; before that, treat every weight as 0. Keep per-ETF holding state across calls: use the current positions the engine provides (weight > 0 means held). On the first decision, use the rule of the current regime; in STRESS with no prior positions, enter only ETFs with RSI < 30. Return the full weight vector every day. Returning unchanged weights is fine, because unchanged weights cause no trades. Always set ^VIX's weight to 0. If ^VIX is missing on a date, use its last available close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-regime-switch-kim-2026 --match yes` (or `--match no --note "..."`)
