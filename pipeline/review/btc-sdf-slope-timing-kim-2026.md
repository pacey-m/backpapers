# Bitcoin Timing with the Option-Implied SDF Slope (`btc-sdf-slope-timing-kim-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Bitcoin Return Predictability (Yongjin Kim, Lars-Alexander Kuehn, 2026). https://doi.org/10.2139/ssrn.7745858
- Found by: ssrn (`doi:10.2139/ssrn.7745858`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The predictor is built from Bitcoin option prices: an option-implied projection of the SDF onto Bitcoin returns. Free daily price series cannot provide it, even approximately. The strategy itself is tradable: it times Bitcoin exposure in proportion to the signal.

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
      `python -m pipeline review btc-sdf-slope-timing-kim-2026 --match yes` (or `--match no --note "..."`)
