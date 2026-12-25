# Global ESG Premium: Broad Market minus Sustainable Funds (`esg-premium-gregory-2020`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The global pricing of environmental, social, and governance (ESG) criteria (Richard Paul Gregory, Jean Garner Stead, Edward Stead, 2020). https://doi.org/10.1080/20430795.2020.1731786
- Found by: openalex (`doi:10.1080/20430795.2020.1731786`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract implies that sustainable firms have a lower cost of equity, and so lower expected returns, than other firms. This can be tested as a dollar-neutral spread between broad market ETFs and long-running ESG ETFs, although it is only a loose proxy for the paper's factor model.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant target weights each month-end; no warm-up is needed. ESGD and ESGE started trading in mid-2016, so all instruments have prices by the 2018 start. Check for NaN on the decision date per regional leg (the US leg needs SPY, DSI and SUSA). Gross exposure is exactly 2.0, so avoid any rounding that pushes it above the limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-premium-gregory-2020 --match yes` (or `--match no --note "..."`)
