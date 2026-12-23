# HFT Net Marketable Buying as a Short-Horizon Return Predictor (`hft-anticipatory-flow-hirschey-2020`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Do High-Frequency Traders Anticipate Buying and Selling Pressure? (Nicholas Hirschey, 2020). https://doi.org/10.1287/mnsc.2020.3608
- Found by: openalex (`doi:10.1287/mnsc.2020.3608`); text used: open-access PDF (https://lbsresearch.london.edu/id/eprint/1458/1/trade-ant.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is second-by-second net marketable buying by NASDAQ-classified HFTs, built from proprietary trader-level trade data with HFT and non-HFT labels. No free price series can approximate it, even loosely. The paper itself gives no tradable strategy for outsiders, only evidence about order-flow predictability.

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
      `python -m pipeline review hft-anticipatory-flow-hirschey-2020 --match yes` (or `--match no --note "..."`)
