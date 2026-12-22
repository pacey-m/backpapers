# Intraday Market Return Prediction from Factor Zoo Returns (`factor-zoo-intraday-market-aleti-2025`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Intraday Market Return Predictability Culled from the Factor Zoo (Saketh Aleti, Tim Bollerslev, Mathias Siggaard, 2025). https://doi.org/10.1287/mnsc.2023.01657
- Found by: openalex (`doi:10.1287/mnsc.2023.01657`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal comes from intraday returns on a zoo of 100+ characteristic-sorted factor portfolios, which are built from accounting and firm-level data. A regularised machine-learning model trained on those returns is then used to predict the market's intraday return. Free daily or 1-minute ETF data cannot reproduce this. Only the abstract was available.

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
      `python -m pipeline review factor-zoo-intraday-market-aleti-2025 --match yes` (or `--match no --note "..."`)
