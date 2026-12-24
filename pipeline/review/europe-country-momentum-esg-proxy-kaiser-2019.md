# European Momentum Long-Short (country ETF proxy for ESG-split momentum) (`europe-country-momentum-esg-proxy-kaiser-2019`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Risk-mitigating effect of ESG on momentum portfolios (Lars Kaiser, Jan Welters, 2019). https://doi.org/10.1108/jrf-05-2019-0075
- Found by: openalex (`doi:10.1108/jrf-05-2019-0075`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract documents a momentum premium across European stocks. The ESG split needs ESG ratings that are not free, but the base momentum rule can be tested as a long-short on European country ETFs, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end sessions; the 1-month-ago and 12-month-ago prices are the previous and the 12th previous month-end closes. Skip any ETF with missing data at those dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review europe-country-momentum-esg-proxy-kaiser-2019 --match yes` (or `--match no --note "..."`)
