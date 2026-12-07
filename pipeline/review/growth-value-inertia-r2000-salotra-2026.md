# Small-Cap Growth-Value Inertia Rotation (Russell 2000) (`growth-value-inertia-r2000-salotra-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262#monthly-growth-value-inertia-russell-2000`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monthly growth-value inertia, Russell 2000: The same monthly rule applied to small caps: at each month-end, hold 100% of IWO (Russell 2000 Growth) or IWN (Russell 2000 Value), whichever had the higher return over the month just completed. The benchmark is IWM.
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a monthly growth-value inertia rule that only needs daily closes of the Russell 2000 Growth and Value ETFs (IWO, IWN). It uses small-cap instruments, which sets it apart from the main Russell 1000 entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.51, annual return: 0.1174, annual vol: None
- Where: Abstract: monthly inertia on the Russell 2000 triplet at a 2 bp one-way cost earns 11.74% a year with a Sharpe of 0.51, against 9.56% and 0.43 for the Russell 2000 benchmark.

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month from the price window. At the first decision, use the last two month-end closes available. If either return is NaN, keep the current weights, or hold IWO if nothing is held yet. The weights always sum to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-value-inertia-r2000-salotra-2026 --match yes` (or `--match no --note "..."`)
