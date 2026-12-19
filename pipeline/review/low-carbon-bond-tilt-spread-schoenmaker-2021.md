# Low-Carbon Corporate Bond Tilt Spread (ESG-Aware vs Broad IG Credit) (`low-carbon-bond-tilt-spread-schoenmaker-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Greening monetary policy (Dirk Schoenmaker, 2021). https://doi.org/10.1080/14693062.2020.1868392
- Found by: openalex (`doi:10.1080/14693062.2020.1868392`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14693062.2020.1868392?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes tilting a corporate bond portfolio toward low-carbon issuers. We test it as a market-neutral spread between a carbon-tilted corporate bond ETF and a plain investment-grade corporate bond ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SUSC started in July 2017, so the full backtest starts in 2018. No lookback is needed. Return the same weights at every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-carbon-bond-tilt-spread-schoenmaker-2021 --match yes` (or `--match no --note "..."`)
