# Relative T-Bill Yield Forecasts Applied to Bonds, Gold, Commodities and the Dollar (`predictive-regression-country-giot-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: On the statistical and economic performance of stock return predictive regression models: an international perspective (Pierre Giot, Mikael J. K. Petitjean, 2011). https://doi.org/10.1080/14697680903468971
- Found by: openalex (`doi:10.1080/14697680903468971#relative-t-bill-yield-regression-on-bonds-gold-commodities-a`); text used: full text (https://research.dial.uclouvain.be/bitstreams/b8752302-c3f6-4d62-8dcd-822894ba425b/download), read in memory, references and proofs removed (3,302 characters)
- One of several strategies in this paper: Relative T-bill yield regression on bonds, gold, commodities and the dollar: The same monthly regression of next-month return on the T-bill yield's gap to its 12-month average plus the lagged return, run separately for TLT, GLD, DBC and UUP in equal slices. Each slice holds its ETF when the forecast beats the T-bill rate and BIL otherwise, with ^IRX as the signal.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper only trades national stock indices against T-bills, and the S&P 500 version belongs to the other entry. This entry applies the same one-month rule to bonds, gold, commodities and the dollar, which counts as the authors' rule on another market, so it stays and is now labelled as a transfer they did not test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The four non-equity ETFs, equal 25% slices and combining them into one portfolio; the paper trades only stock indices.
- Rule 2: found in the paper (Section 3, Data); our own choice: ^IRX as the T-bill yield, sampled at month-end.
- Rule 3: found in the paper (Section 3, Data); our own choice: The average excludes the current month.
- Rule 4: found in the paper (Section 3, Data); our own choice: Excess log return computed as nominal log return minus the previous month-end T-bill rate over one month.
- Rule 5: found in the paper (Section 2.1); our own choice: Minimum of 15 observations; sample limited to the engine's price window.
- Rule 6: found in the paper (Section 2.1); our own choice: Applying the restrictions to the trading forecasts and to non-equity assets.
- Rule 7: found in the paper (Section 2.2); our own choice: Non-equity ETFs in place of stocks, BIL as the risk-free instrument and the 25% slice size.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade TLT, GLD, DBC and UUP. The paper forecasts and trades only ten national stock indices against T-bills; it has no bond, gold, commodity or dollar strategy, and these assets are not close substitutes. The stock-index rule (e.g. S&P 500 versus T-bills) should be used, or the entry dropped.

## Notes from extraction to coding
Take month-end rows as the last available session of each calendar month in the history (the decision date is the last one). Forward-fill ^IRX before sampling. z needs 12 earlier month-ends and y needs one, so the first usable s is the 13th month-end in the window. Fit with numpy.linalg.lstsq on [1, z, y], which copes with a nearly constant z in near-zero-rate periods. Drop observations with NaN. ^IRX has weight 0. Truncating a negative forecast to zero does not change the decision because the threshold is strictly greater than zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review predictive-regression-country-giot-2010 --match yes` (or `--match no --note "..."`)
