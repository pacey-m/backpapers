# Post-Filing Drift After WARN Act Layoff Notices (`warn-notice-drift-layoffs-2026`)

- Outcome: **not_replicable** on 2026-12-14 (AI-generated, unverified)
- Paper: Do Mass-Layoff Notices Move Stock Prices? Evidence from WARN Act Filings at US-Listed Companies, 2019 to 2026 (AI Layoffs, 2026). https://doi.org/10.5281/zenodo.25153957
- Found by: openalex (`doi:10.5281/zenodo.25153957`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's only portfolio rule holds stocks that filed a WARN layoff notice, and the notice dates and tickers come from a licensed dataset that no free daily price series can stand in for. The abstract also reports no abnormal return after the filing, so a price-only proxy would not test the paper's idea.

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
      `python -m pipeline review warn-notice-drift-layoffs-2026 --match yes` (or `--match no --note "..."`)
