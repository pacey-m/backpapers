# Implied-Volatility Tiered Risk Control on SPY (`iv-tiered-risk-control-spy-du-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: An Analysis of Option Trading Risk Control and Iterative System Construction From the Perspective of Implied Volatility (都继成, 2026). https://doi.org/10.54691/k4k32294
- Found by: openalex (`doi:10.54691/k4k32294`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes dynamic, tiered risk control driven by implied volatility, which can be approximated with a VIX-percentile tier rule on SPY. It is a loose proxy of the paper, which is about options in the Chinese market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VIX percentile is computed over the last 252 observations including today. Return weights for SPY only (^VIX weight 0). If VIX is missing on a day, carry forward the last value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review iv-tiered-risk-control-spy-du-2026 --match yes` (or `--match no --note "..."`)
