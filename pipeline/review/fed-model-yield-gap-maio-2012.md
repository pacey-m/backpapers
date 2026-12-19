# Fed Model Yield Gap Equity Timing (`fed-model-yield-gap-maio-2012`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: The “Fed Model” and the Predictability of Stock Returns (Paulo F. Maio, 2013). https://doi.org/10.1093/rof/rfs025
- Found by: openalex (`doi:10.1093/rof/rfs025`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the gap between the stock market's earnings (or dividend) yield and the 10-year Treasury yield. The Treasury yield is available as ^TNX, but the market earnings and dividend yields need accounting data that no free daily price series provides.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fed-model-yield-gap-maio-2012 --match yes` (or `--match no --note "..."`)
