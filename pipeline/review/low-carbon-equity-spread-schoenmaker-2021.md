# Low-Carbon Equity Minus Broad Equity Spread (CRBN vs ACWI) (`low-carbon-equity-spread-schoenmaker-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Greening monetary policy (Dirk Schoenmaker, 2021). https://doi.org/10.1080/14693062.2020.1868392
- Found by: openalex (`doi:10.1080/14693062.2020.1868392#low-carbon-equity-minus-broad-equity-spread`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14693062.2020.1868392?needAccess=true)
- One of several strategies in this paper: Low-carbon equity minus broad equity spread: Long CRBN (MSCI ACWI Low Carbon Target ETF), short ACWI, equal dollar weights, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's low-carbon tilt can be tested as a market-neutral spread between the low-carbon ACWI ETF (CRBN) and the broad ACWI ETF, both with long daily price history. It is distinct from the bond-tilt entry already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weights {CRBN: 0.5, ACWI: -0.5} on every monthly rebalance date. If either series is missing on a date, return no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-carbon-equity-spread-schoenmaker-2021 --match yes` (or `--match no --note "..."`)
