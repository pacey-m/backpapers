# Regime-Gated Momentum Winners versus the Market (`regime-gated-winners-spy-dong-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Conditioning Factor Exposure on Economic Regimes: Evidence from Momentum Investing (Feng Dong, 2026). https://doi.org/10.3905/jpm.2026.087
- Found by: openalex (`doi:10.3905/jpm.2026.087`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core idea is a gate that holds the momentum-winner portfolio in favourable regimes and the market otherwise. The paper's macro, sentiment and policy-uncertainty inputs are not available, so a price-based regime gate (SPY trend and VIX) is substituted. This is implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.56, annual return: None, annual vol: None
- Where: Abstract: out-of-sample annualized Sharpe of 1.56 for the gated strategy versus 0.96 for the market benchmark; the paper's own regime classifier, not our proxy.

## Notes from extraction to coding
Both VIX and SPY are in the same price frame; the VIX column must never receive weight. If fewer than 20 members have valid momentum, hold SPY. On the first decision dates, if there is not enough history for the 200-day SMA or the 252-day VIX median, hold SPY. Turnover between the winner basket and SPY is expected at gate flips.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-gated-winners-spy-dong-2026 --match yes` (or `--match no --note "..."`)
