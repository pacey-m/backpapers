# Momentum Gap Timed Long-Short Momentum (`momentum-gap-timing-huang-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The Momentum Gap and Return Predictability (Simon Huang, 2021). https://doi.org/10.1093/rfs/hhab093
- Found by: openalex (`doi:10.1093/rfs/hhab093`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The momentum gap (formation-period return of winners minus losers) is computed from stock prices, and momentum is traded only when the gap is below its 80th percentile. This can be implemented on the point-in-time S&P 500 universe from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.78, annual return: None, annual vol: None
- Where: Abstract: real-time strategy investing in momentum only when the momentum gap is below the 80th percentile, Sharpe ratio 0.78.

## Notes from extraction to coding
Per-date history of the gap needs lookback ~273 sessions at each past month-end; with a window of at most ~500-700 sessions only a few months of past gaps are available inside a single call. Persist past gap values in strategy state across calls if possible; otherwise compute as many past month-ends as the window allows (for example within the last 700 sessions, month-ends with at least 253 sessions of prior data), and if fewer than 12 past values exist during warm-up, trade momentum without the filter (assumption). Use the stocks present at the current date for past gaps if past membership is not available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-gap-timing-huang-2021 --match yes` (or `--match no --note "..."`)
