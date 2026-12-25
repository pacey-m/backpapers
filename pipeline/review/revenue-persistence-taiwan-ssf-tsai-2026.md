# Taiwan Monthly Revenue Persistence Long-Short with Single-Stock Futures (`revenue-persistence-taiwan-ssf-tsai-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Monthly Revenue Persistence in Taiwan: A Pre-Specified Long-Short Test with Single-Stock Futures (Chih-Chun Tsai, 2026). https://doi.org/10.5281/zenodo.25553965
- Found by: openalex (`doi:10.5281/zenodo.25553965`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is year-over-year monthly revenue growth of Taiwan-listed companies, which is fundamental data that no free daily price series carries. The tradable universe also depends on single-stock futures spreads, which the engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: 2.82% a month after costs in the 32 held-out months (Jan 2024 to Aug 2026), no Sharpe ratio given.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review revenue-persistence-taiwan-ssf-tsai-2026 --match yes` (or `--match no --note "..."`)
