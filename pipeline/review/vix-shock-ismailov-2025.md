# Stepping Out of Equities After a VIX Shock (`vix-shock-ismailov-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Integrating Volatility Shocks Into Financial Management Methodologies: Evidence From US Equity (Ismailov Dilshod Anvarjonovich, 2025). https://doi.org/10.54216/jier.010203
- Found by: openalex (`doi:10.54216/jier.010203`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's core signal, the monthly change in the VIX, can be computed from free daily data and turned into a monthly equity timing rule, which the paper suggests as a use. The paper's link is same-month, so trading it with a one-month lag is our own assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Get month-end values by grouping the ^VIX series by calendar month and taking the last non-missing close. The last group is the current decision month, and the one before it is the previous month. Forward-fill ^VIX over any gaps. Always return 0 for ^VIX.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-shock-ismailov-2025 --match yes` (or `--match no --note "..."`)
