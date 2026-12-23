# Perpetual Futures Funding Carry plus Momentum 50/50 (`funding-carry-momentum-perp-dong-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Carry and Momentum in Cryptocurrency Perpetual Futures: Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction (2020–2026) (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25529039
- Found by: openalex (`doi:10.5281/zenodo.25529039`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the cross-sectional funding rate of Binance USDT perpetuals, which is not in any free daily price series. A price-only proxy would just be another momentum rule, and the library already has crypto momentum entries. Only the abstract was available.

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
      `python -m pipeline review funding-carry-momentum-perp-dong-2026 --match yes` (or `--match no --note "..."`)
