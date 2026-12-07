# Minimum-Variance Portfolio of AI-Energy Assets (Copper, Uranium, Utilities, Semiconductors, Natural Gas) (`minvar-ai-energy-naifar-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: The semiconductor-uranium link in the emerging AI-energy system: Financial connectedness and portfolio implications (Nader Naifar, 2026). https://doi.org/10.1016/j.iref.2026.106150
- Found by: openalex (`doi:10.1016/j.iref.2026.106150`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's best out-of-sample result is a minimum-variance portfolio over five AI-energy assets (copper, uranium, utilities, semiconductors, natural gas), and every leg has a liquid US ETF. Only the abstract is available, so the covariance model, lookback, constraints and rebalancing frequency are standard assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy.linalg.solve (or pinv if a sub-matrix is singular) for each subset. Treat weights >= -1e-12 as non-negative, then clip them to 0 and renormalise to sum to 1. Single-asset subsets are always feasible, so a solution always exists. If any ETF has fewer than 251 valid closes on the decision date, skip the decision (no positions) until all five do. All five ETFs have traded since 2011 or earlier, so this should not happen after warm-up. Drop rows with NaN within the window before computing returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review minvar-ai-energy-naifar-2026 --match yes` (or `--match no --note "..."`)
