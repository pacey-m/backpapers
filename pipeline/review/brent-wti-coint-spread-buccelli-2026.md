# Brent-WTI Rolling Cointegration Spread Mean Reversion (`brent-wti-coint-spread-buccelli-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Cross-Commodity Statistical Arbitrage in Crude Oil Futures: A Rolling Cointegration and Mean-Reversion Approach (Cristian Buccelli, 2026). https://doi.org/10.2139/ssrn.7734860
- Found by: ssrn (`doi:10.2139/ssrn.7734860`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core signal is a z-score of the residual from a rolling OLS regression of Brent on WTI prices. It can be computed from daily closes of the Brent and WTI oil ETFs (BNO, USO), so the strategy can be tested with assumed parameters even though only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Daily rebalance. Return 'no change' on days without an entry or exit event. Use at least 61 sessions of history; return flat weights before that. If s is zero or NaN, skip the day. Hold a state variable for the current trade direction (+1 = long spread, i.e. long BNO and short USO; -1 = short spread), the frozen beta, and a post-stop re-entry block per direction. The block is cleared once |z| < 2. If state cannot be persisted, infer the direction from the signs of the current positions, and the entry beta from the ratio |w_USO|/|w_BNO|. Evaluate exits before entries. A new entry may be opened on the same day as an exit only if the opposite threshold is breached, which is effectively impossible with an exit at zero, so the simplest rule is no same-day re-entry. Skip the entry when b <= 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review brent-wti-coint-spread-buccelli-2026 --match yes` (or `--match no --note "..."`)
