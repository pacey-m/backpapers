# Currency Value: Five-Year Spot Reversal Rank Portfolio (G10) (`currency-value-spot-reversal-menkhoff-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Currency Value (Lukas Menkhoff, Lucio Sarno, Maik Schmeling, Andreas Schrimpf, 2017). https://doi.org/10.1093/rfs/hhw067
- Found by: openalex (`doi:10.1093/rfs/hhw067`); text used: full text (https://openaccess.city.ac.uk/id/eprint/14851/13/FXVALUE_Rev3_cepr.pdf), read in memory, references and proofs removed (7,533 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The headline strategy (real-exchange-rate value adjusted for macro fundamentals) and the plain real-exchange-rate sort need CPI and macro data we lack. The authors also form and report a rank portfolio on the 5-year nominal spot change alone, which can be computed from daily currency prices and is traded here on the G10 part of their currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.75, annual return: 0.0587, annual vol: 0.0781
- Where: Table 8, Panel B (rank portfolios), last column (negative 5-year spot rate change): mean 5.87%, volatility 7.81%, Sharpe 0.75. It covers 22 exchange rates including emerging markets, quarterly, in the paper's sample from 1976.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1 Data (also Internet Appendix A.1)); our own choice: Restriction to the nine non-USD G10 currencies
- Rule 2: found in the paper (Section 3.4.1)
- Rule 3: found in the paper (Table 8 caption (Section 4.2))
- Rule 4: found in the paper (Section 3.4.1, Eq. (8)); our own choice: Average rank for ties

## Notes from extraction to coding
Request at least about 1,400 weekday sessions of history. The engine calls monthly; act when the decision date's month is 3, 6, 9 or 12 and otherwise return 'no change'. If no position is held yet on a non-quarter-end call, form the portfolio from the latest completed quarter-end's data. The past rate is the last observation on or before the end of the same calendar month five years earlier. s = log(price) for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and s = -log(price) for the USD_XXX pairs. Signal x = -(s_now - s_past). Foreign-currency weight w = (rank - mean rank) / sum of the positive deviations. The pair weight is +w for XXX_USD and -w for USD_XXX. Gross exposure is exactly 2, so guard against floating-point overshoot of the limit. If a pair lacks data, rank the remaining ones. Interest-rate differences are not part of the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review currency-value-spot-reversal-menkhoff-2016 --match yes` (or `--match no --note "..."`)
