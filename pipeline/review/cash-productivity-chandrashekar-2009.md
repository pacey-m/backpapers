# Cash Productivity and the Cross-Section of Stock Returns (`cash-productivity-chandrashekar-2009`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Productivity of Corporate Cash Holdings and the Cross-Section of Expected Stock Returns (Satyajit Chandrashekar, R. Kavita Rao, 2009). https://doi.org/10.2139/ssrn.1334162
- Found by: openalex (`doi:10.2139/ssrn.1334162`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is a ratio of market value minus total assets to cash holdings, so it needs balance-sheet data that free daily price series cannot provide or reasonably approximate.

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
      `python -m pipeline review cash-productivity-chandrashekar-2009 --match yes` (or `--match no --note "..."`)
