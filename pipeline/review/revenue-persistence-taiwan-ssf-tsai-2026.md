# Taiwan Monthly Revenue Persistence Long-Short with Single-Stock Futures (`revenue-persistence-taiwan-ssf-tsai-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Monthly Revenue Persistence in Taiwan: A Pre-Specified Long-Short Test with Single-Stock Futures (Chih-Chun Tsai, 2026). https://doi.org/10.5281/zenodo.25553965
- Found by: openalex (`doi:10.5281/zenodo.25553965`); text used: full text (https://zenodo.org/records/25553966/files/paper.pdf), read in memory, references and proofs removed (1,731 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is year-over-year growth in Taiwanese companies' monthly revenue, which daily price data cannot provide or proxy. The strategy also needs the Taiwan single-stock futures universe and its closing bid and ask quotes, which the engine does not hold.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.34, annual return: None, annual vol: None
- Where: Table 1, p. 3: annualised Sharpe ratio after costs in the held-out period, January 2024 to August 2026 (32 months), with the 0.5% spread filter. The same table gives 0.25 after costs for the design period, August 2020 to December 2023 (41 months).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review revenue-persistence-taiwan-ssf-tsai-2026 --match yes` (or `--match no --note "..."`)
