# International Price Momentum across Country ETFs (Long-Short) (`intl-price-momentum-country-etf-leippold-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: International price and earnings momentum (Markus Leippold, Harald Lohre, 2011). https://doi.org/10.1080/1351847x.2011.628683
- Found by: openalex (`doi:10.1080/1351847x.2011.628683`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes international price momentum across countries; this can be implemented as a long-short country ETF momentum strategy with daily adjusted closes. The earnings-momentum part needs analyst or fundamental data and is dropped.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
All ETFs should have prices since 2016 or earlier; if any lacks history at the first decision date, just exclude it until available. Use month-end closes of the last session of each month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intl-price-momentum-country-etf-leippold-2011 --match yes` (or `--match no --note "..."`)
