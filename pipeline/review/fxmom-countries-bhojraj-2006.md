# Currency Momentum as a Contrarian Signal for Country Equity ETFs (`fxmom-countries-bhojraj-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Macromomentum: Returns Predictability in International Equity Indices* (Sanjeev Bhojraj, Bhaskaran Swaminathan, 2006). https://doi.org/10.1086/497416
- Found by: openalex (`doi:10.1086/497416#currency-momentum-predicts-country-returns`); text used: abstract only (no open full text)
- One of several strategies in this paper: Currency momentum predicts country returns: Monthly, rank country equity ETFs by the past 6-month change of their local currency against the US dollar (measured with currency ETFs or Yahoo exchange-rate series as signal only). Go long the countries with the weakest currencies and short those with the strongest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract states that positive currency momentum predicts low future country index returns, which can be tested with US-listed country ETFs and Yahoo exchange rates used only as signals. The signal comes from currencies, not from past equity returns, so it is distinct from the main equity momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Map each ETF to its currency series with a dictionary. Invert the local-per-USD series before computing changes. Build month-end values by grouping history by calendar month: drop NaNs, then take the median of the last 5 values. The current date is the last session of its month, so the current month counts as complete. A currency needs at least one value in both the current month and the month six months earlier, otherwise that country is left out of the cohort. An ETF needs a price on the cohort's month-end. Do not forward-fill a currency across more than the month concerned. The six cohorts need 12 month-ends of history at most. If fewer than six cohorts can be formed, average over six anyway only once all six exist; before that return all zeros. A cohort with N < 6 counts as not formable. Always set every =X ticker's weight to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fxmom-countries-bhojraj-2006 --match yes` (or `--match no --note "..."`)
