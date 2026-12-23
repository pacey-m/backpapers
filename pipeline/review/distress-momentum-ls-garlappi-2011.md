# Momentum Within High-Distress Stocks (Long-Short, S&P 500) (`distress-momentum-ls-garlappi-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Financial Distress and the Cross‐section of Equity Returns (Lorenzo Garlappi, Hong Yan, 2011). https://doi.org/10.1111/j.1540-6261.2011.01652.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2011.01652.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its momentum-concentrated-in-distressed-firms prediction can be tested with a price-only distress proxy (high trailing volatility) applied to point-in-time S&P 500 members, run long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaN in the required windows. Distress tercile is computed on the eligible stocks only. If fewer than 10 stocks fall in the distressed set, hold no positions (all weights 0). Each leg should hold at least 1 stock (use ceil of 30% of the set). Weights are zero for non-selected names.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review distress-momentum-ls-garlappi-2011 --match yes` (or `--match no --note "..."`)
