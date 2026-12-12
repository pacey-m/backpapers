# Cross-Asset Rebalancing Premium Spread (Rebalanced minus Buy-and-Hold) (`rebal-premium-spread-andreev-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Non-Extractability of the Rebalancing Premium (Maksim Aleksandrovich Andreev, Joseph Howden, 2026). https://doi.org/10.2139/ssrn.7718659
- Found by: ssrn (`doi:10.2139/ssrn.7718659`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's core object, the realized rebalancing premium (a fixed-weight rebalanced portfolio minus buy-and-hold of the same starting weights), can be traded as a long-short spread built only from daily ETF prices. The paper reports it as a null result, and testing it out of sample is still useful. Only the abstract is available, so the universe and details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find the anchor as the last available session whose calendar year is earlier than the decision date's year. If an ETF has no price on the anchor date (it should not, since all trade since before 2008), use the first available price after it. On the very first decision, the anchor is the previous year-end within the history window; if that is unavailable, return zero weights. Weights sum to zero by construction; do not normalise gross exposure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rebal-premium-spread-andreev-2026 --match yes` (or `--match no --note "..."`)
