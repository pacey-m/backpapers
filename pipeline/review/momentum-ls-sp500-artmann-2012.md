# Cross-Sectional Momentum Long-Short in S&P 500 Stocks (German-market momentum factor, adapted) (`momentum-ls-sp500-artmann-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Determinants of Expected Stock Returns: Large Sample Evidence from the German Market (Sabine Artmann, Philipp Finter, Alexander Kempf, 2012). https://doi.org/10.1111/j.1468-5957.2012.02286.x
- Found by: openalex (`doi:10.1111/j.1468-5957.2012.02286.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names momentum as a priced cross-sectional characteristic, which can be tested with daily prices of S&P 500 members. The value factors need accounting data and are left out.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end rows of the daily close panel. Take the price one month before the decision date as the close of the previous month-end session, and the price 12 months before the decision date as the close of the month-end session 12 months earlier. Skip names with NaN in either price. If fewer than 50 valid stocks, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-ls-sp500-artmann-2012 --match yes` (or `--match no --note "..."`)
