# Post-Filing Drift After WARN Act Layoff Notices (`warn-notice-drift-layoffs-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Do Mass-Layoff Notices Move Stock Prices? Evidence from WARN Act Filings at US-Listed Companies, 2019 to 2026 (AI Layoffs, 2026). https://doi.org/10.5281/zenodo.25153957
- Found by: openalex (`doi:10.5281/zenodo.25153957`); text used: full text (https://zenodo.org/records/25153958/files/warn-notices-stock-returns-2026-12.pdf), read in memory, references and proofs removed (1,487 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the date of each company's WARN layoff notice, matched from state filings to stock tickers. Our price-only data does not hold it, and the authors' matched file is licensed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review warn-notice-drift-layoffs-2026 --match yes` (or `--match no --note "..."`)
