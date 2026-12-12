# Earnings-Season Winner/Loser State: Momentum after Underreaction, Value after Overreaction (`winner-loser-release-state-chen-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Moments of Truth: The Identification of Underreaction and Overreaction, and Anomalies (Xin Chen, Deyang Su, Jin Zhang, 2026). https://doi.org/10.2139/ssrn.7770158
- Found by: ssrn (`doi:10.2139/ssrn.7770158`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The state measure (winners minus losers return during the clustered earnings-release month) and the conditional momentum trade use only stock prices, so they can be built on the S&P 500 point-in-time universe. The value leg is proxied with a value-minus-growth ETF spread. Only the abstract is available, so most details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end prices: take the last available session of each calendar month in the price window. Decile size is floor(N/10), with a minimum of 1 stock. Before the first release month-end with enough history (about 13 months of prices before F), no state exists: hold nothing (all weights 0) until the first state is set. Keep the current state in strategy memory between calls; if no memory is available, recompute the most recent release-month state from the window on each call (only about 14 months of history are needed). When computing the state, drop stocks with NaN at any of the required dates. In the momentum leg, re-form deciles at each month-end from the current members.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review winner-loser-release-state-chen-2026 --match yes` (or `--match no --note "..."`)
