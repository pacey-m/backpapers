# Trading Insider Form 4 Filings Ahead of EDGAR Posting (`pds-form4-latency-rogers-2017`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Run EDGAR Run: SEC Dissemination in a High-Frequency World (Jonathan L. Rogers, Douglas J. Skinner, Sarah L. C. Zechman, 2017). https://doi.org/10.1111/1475-679x.12167
- Found by: openalex (`doi:10.1111/1475-679x.12167`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's trading advantage comes from reading SEC Form 4 insider filings from the paid PDS feed a few seconds to minutes before EDGAR posts them. That needs filing-level data with second-level timestamps and tick data, which no free daily price series provides. It also has no daily-frequency strategy that could stand in for it.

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
      `python -m pipeline review pds-form4-latency-rogers-2017 --match yes` (or `--match no --note "..."`)
