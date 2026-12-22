# Accounting Signals in Swedish Stocks (Pre-registered Fama-MacBeth and Tertile Sorts) (`swedish-accounting-signals-johansson-2026`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Do accounting signals predict stock returns in Sweden? A pre-registered test on survivorship-free data, 2001–2022 (Andreas Johansson, 2026). https://doi.org/10.5281/zenodo.23887101
- Found by: openalex (`doi:10.5281/zenodo.23887101`); text used: open-access PDF (https://zenodo.org/records/23887102/files/F1_accounting_signals_Sweden_latex.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The ten signals (profitability, accruals, asset growth, F-score, earnings yield, EBIT/EV and others) are computed from annual-report items in the Serrano database, and the sample is the Stockholm main list including delisted firms. Neither is available from free daily prices, and the paper itself says it is research and not a trading rule.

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
      `python -m pipeline review swedish-accounting-signals-johansson-2026 --match yes` (or `--match no --note "..."`)
