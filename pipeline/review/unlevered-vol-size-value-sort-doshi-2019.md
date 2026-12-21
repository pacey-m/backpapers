# Unlevered-Return Volatility and Value Sorts (`unlevered-vol-size-value-sort-doshi-2019`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Leverage and the Cross‐Section of Equity Returns (Hitesh Doshi, Kris Jacobs, Praveen Kumar, Ramon Rabinovitch, 2019). https://doi.org/10.1111/jofi.12758
- Found by: openalex (`doi:10.1111/jofi.12758`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core object is unlevered equity returns, which need each firm's market value of debt and equity from balance-sheet data. Free daily prices cannot provide this, even approximately. The paper is mainly an asset-pricing study showing that the value and volatility anomalies largely disappear once returns are unlevered.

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
      `python -m pipeline review unlevered-vol-size-value-sort-doshi-2019 --match yes` (or `--match no --note "..."`)
