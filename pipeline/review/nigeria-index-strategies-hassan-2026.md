# Nigerian Index-Based Equity and Fixed-Income Strategies (`nigeria-index-strategies-hassan-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Index-Based Investment Strategies and Portfolio Performance: Evidence from the Nigerian Fixed-Income and Equity Markets (Abimbola Gboyega Hassan, 2026). https://doi.org/10.22178/pos.136-2
- Found by: openalex (`doi:10.22178/pos.136-2`); text used: open-access PDF (https://pathofscience.org/index.php/ps/article/download/4051/1983), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a passive performance evaluation of Nigerian (NGX) indices and an ETF basket with no trading signal. Nigerian index data, ETF distributions and FGN yields are not available as Yahoo daily prices, and the paper has no tradable rule to port to US or global assets.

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
      `python -m pipeline review nigeria-index-strategies-hassan-2026 --match yes` (or `--match no --note "..."`)
