# Cutler RSI(2) Pullback Inside an Uptrend (S&P 500 Stocks) (`cutler-rsi2-pullback-walton-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Daily RSI(2) Pullback Inside an Uptrend (Cutler RSI): A Reproduced Research Note (Timothy Walton, 2026). https://doi.org/10.5281/zenodo.24236031
- Found by: openalex (`doi:10.5281/zenodo.24236031`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a fully price-based rule: buy a stock when its 2-day Cutler RSI shows a short-term pullback while simple moving averages show an uptrend, then exit on a rule. It can be tested on the survivorship-free S&P 500 universe with daily closes. The missing thresholds and the exit rule are filled with standard Connors-style choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute indicators per stock from that stock's own non-NaN closes; skip stocks with fewer than 201 valid closes. Process exits first, then fill the freed slots with new entries the same day. The holding count is the number of sessions since the entry date; exit when it reaches 10 or more. Keep existing positions at their drifted weights: return 'no change' for held names, or re-emit their current weights, but never resize them to 0.10. On the first decision there are no positions, so only entries apply. If a held ticker is missing from today's member columns, set its weight to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cutler-rsi2-pullback-walton-2026 --match yes` (or `--match no --note "..."`)
