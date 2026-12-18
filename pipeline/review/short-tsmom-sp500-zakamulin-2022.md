# Short-Term Time Series Momentum on the S&P 500 (`short-tsmom-sp500-zakamulin-2022`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Time series momentum in the US stock market: Empirical evidence and theoretical analysis (Valeriy Zakamulin, Javier Giner, 2022). https://doi.org/10.1016/j.irfa.2022.102173
- Found by: openalex (`doi:10.1016/j.irfa.2022.102173`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1057521922001363/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes time-series momentum (trend following) on the S&P index, which is testable with SPY monthly closes. Lookback and other details are not given in the abstract, so they are filled with standard choices and recorded as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes from the daily series. If fewer than 4 month-ends are available, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review short-tsmom-sp500-zakamulin-2022 --match yes` (or `--match no --note "..."`)
