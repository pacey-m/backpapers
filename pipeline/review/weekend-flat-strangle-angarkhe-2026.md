# Weekly NIFTY Short Strangle: Wings versus Weekend Flattening (`weekend-flat-strangle-angarkhe-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Wings or Weekends? The Cost of Tail Protection for Weekly NIFTY Option Sellers (Ashish Angarkhe, 2026). https://doi.org/10.5281/zenodo.24580445
- Found by: openalex (`doi:10.5281/zenodo.24580445`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper measures premium kept by weekly NIFTY short strangles with and without wings, using option prices, strikes, CVaR and India VIX smile pricing. No free daily close series can reproduce that, and a short-volatility ETF would be a different instrument and a different test.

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
      `python -m pipeline review weekend-flat-strangle-angarkhe-2026 --match yes` (or `--match no --note "..."`)
