# VIX Hysteresis Rule for Equity Drawdown Management (`vix-hysteresis-drawdown-lopresti-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Does Implied Volatility Add Value for Equity Drawdown Management? Evidence from a VIX Hysteresis Rule (Ferdinando Lo Presti, 2026). https://doi.org/10.2139/ssrn.7816538
- Found by: ssrn (`doi:10.2139/ssrn.7816538`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a complete two-threshold VIX rule (enter equities below 14, exit to T-bills above 24, one-day lag) that can be computed from daily ^VIX and SPY/BIL closes. Only the starting state and the T-bill proxy are unstated, so I filled those in.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0741, annual vol: None
- Where: Abstract: full-sample (1990-2026) return of the rule is 7.41% a year with maximum drawdown 14.9%, against 10.71% and 55.3% for the index. No Sharpe ratio is given in the abstract.

## Notes from extraction to coding
Loop over the VIX history in the window to reconstruct the state, starting in SAFE. Align SPY, BIL and ^VIX dates, and drop days where VIX is NaN. Never put weight on ^VIX. The weights always sum to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-hysteresis-drawdown-lopresti-2026 --match yes` (or `--match no --note "..."`)
