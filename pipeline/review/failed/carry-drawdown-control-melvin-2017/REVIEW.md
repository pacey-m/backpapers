# G10 Currency Carry with Drawdown/Stress Control (`carry-drawdown-control-melvin-2017`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: When Carry Goes Bad: The Magnitude, Causes, and Duration of Currency Carry Unwinds (Michael T. Melvin, Duncan D. Shand, 2017). https://doi.org/10.2469/faj.v73.n1.4
- Found by: openalex (`doi:10.2469/faj.v73.n1.4`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes G10 currency carry with an overlay that cuts exposure during carry-drawdown and stress regimes, and this can be tested with G10 currency pairs and their interest-rate differences. The overlay details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank on the interest-rate difference at the decision date. For the overlay, hold the new weights fixed and apply them to the historical daily pair returns. If fewer than 260 sessions of history exist, skip the overlay and use scale 1. Realized volatility is the standard deviation of daily returns over 20 sessions. Take the 80th percentile of the rolling 20-session volatility series over the last 260 sessions.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-drawdown-control-melvin-2017 --match yes` (or `--match no --note "..."`)
