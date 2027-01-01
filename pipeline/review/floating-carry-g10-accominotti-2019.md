# Floating-Regime G10 Currency Carry Trade (`floating-carry-g10-accominotti-2019`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Currency Regimes and the Carry Trade (Olivier Accominotti, Jason Cen, David Chambers, Ian W. Marsh, 2019). https://doi.org/10.1017/s002210901900019x
- Found by: openalex (`doi:10.1017/s002210901900019x`); text used: full text (https://openaccess.city.ac.uk/id/eprint/21718/1/fxregimeRevision-20190210-JFQA-FINAL.pdf), read in memory, references and proofs removed (5,149 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully defines its floating carry trade: linear forward-discount weights over all currency pairs, filtered by an ex ante 4% volatility threshold and rebalanced monthly. It can be computed on the G10 currencies, the authors' own universe since 1999, with interest-rate differences standing in for forward discounts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.46, annual return: 0.0711, annual vol: 0.1542
- Where: Table 3, Floating row, after transaction costs, full sample Dec. 1919 to Dec. 2017 (log excess returns). For comparison, Table 5 Panel C (Aug. 1971 to Dec. 2017, floating, after costs) gives a Sharpe ratio of 0.55.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section II, Data); our own choice: The exact list of ten currencies is the standard G10; the paper names them through Figure 5 and the sample description.
- Rule 2: found in the paper (Section II, Data); our own choice: Forming on the last session of the month.
- Rule 3: found in the paper (Section III, strategy definitions); our own choice: Interest-rate difference against USD used in place of the forward discount against GBP.
- Rule 4: found in the paper (Section IV.A); our own choice: Truncating the sum at the history available.
- Rule 5: found in the paper (Section IV.A)
- Rule 6: found in the paper (Section III, equation (1))
- Rule 7: found in the paper (Appendix A, equations (A.4)-(A.5)); our own choice: Holding nothing when no pair is floating or all rates are equal.
- Rule 8: found in the paper (Appendix A); our own choice: The US dollar is used as the reference currency instead of sterling.
- Rule 9: our own choice: The whole rule: a cap of 2 on gross pair exposure.

## Notes from extraction to coding
Build log prices in USD per unit of currency: use log(price) for EUR_USD, GBP_USD, AUD_USD and NZD_USD, -log(price) for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, and 0 for USD. The log cross rate of (i, j) is the difference of the two series, so d = daily change of that difference.

Check the sign of the engine's rate difference. It should be base rate minus quote rate. Then fd_i equals it for X_USD pairs and its negative for USD_X pairs.

Do not renormalise the exponential weights; with several hundred observations the truncation is negligible. Sum over u = 0 up to the number of available returns minus 1. Drop missing returns.

omega equals the count of floating unordered pairs divided by 45. A currency with no floating pair gets weight 0. The first decision needs no special handling beyond having enough price history (at least about 250 sessions).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review floating-carry-g10-accominotti-2019 --match yes` (or `--match no --note "..."`)
