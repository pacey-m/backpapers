# Market-to-Value (Firm-Specific Valuation Error) Value Strategy (`market-to-value-golubov-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Where Is the Risk in Value? Evidence from a Market‐to‐Book Decomposition (Andrey Golubov, Theodosia Konstantinidi, 2019). https://doi.org/10.1111/jofi.12836
- Found by: openalex (`doi:10.1111/jofi.12836`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/21414/1/GK%20accepted.pdf), read in memory, cut to the first 200,000 of 233,408 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, the firm-specific market-to-value error, comes from yearly industry regressions of market equity on book equity, net income and leverage. These need accounting fundamentals (Compustat), which free daily price data cannot provide, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.901, annual return: None, annual vol: None
- Where: Table II Panel A, firm-specific error column, gross-return-weighted Low-minus-High decile portfolios, July 1975 to June 2013: 0.85% per month, annualized Sharpe 0.90.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review market-to-value-golubov-2019 --match yes` (or `--match no --note "..."`)
