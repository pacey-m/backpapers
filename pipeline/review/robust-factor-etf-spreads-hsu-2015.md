# Equal-Weight Portfolio of Robust Equity Factor ETF Spreads (`robust-factor-etf-spreads-hsu-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Framework for Assessing Factors and Implementing Smart Beta Strategies (Jason C. Hsu, Vitali mname Kalesnik, Vivek Viswanathan, 2015). https://doi.org/10.3905/jii.2015.6.1.089
- Found by: openalex (`doi:10.3905/jii.2015.6.1.089`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only lists robust equity factors (value, size, momentum, low beta) and discusses allocating to them. The implementable version is a monthly rebalanced, equal-weight long-short portfolio of ETF factor spreads. Only the abstract is available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Fixed target weights each month-end: IWD 0.2, IWF -0.2, IWM 0.2, MTUM 0.2, USMV 0.2, SPY -0.6. All tickers have been trading since 2013 or earlier.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review robust-factor-etf-spreads-hsu-2015 --match yes` (or `--match no --note "..."`)
