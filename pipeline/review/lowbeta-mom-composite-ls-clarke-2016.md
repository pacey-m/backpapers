# Low-Beta plus Momentum Composite Long-Short on S&P 500 Stocks (`lowbeta-mom-composite-ls-clarke-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Fundamentals of Efficient Factor Investing (corrected May 2017) (Roger Clarke, Harindra de Silva, Steven R. Thorley, 2016). https://doi.org/10.2469/faj.v72.n6.3
- Found by: openalex (`doi:10.2469/faj.v72.n6.3`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a multi-factor equity portfolio (low beta, small size, value, momentum); the price-only factors (low beta, momentum) can be built on S&P 500 members, and a long-short version is the more distinctive one to test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY must have weight 0. Align returns by date, drop NaNs per stock, and require at least 240 valid return observations. Use a population or sample variance consistently for the beta. If fewer than 50 stocks pass the filters, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowbeta-mom-composite-ls-clarke-2016 --match yes` (or `--match no --note "..."`)
