# G10 Currency Momentum (One-Month Winners minus Losers) (`fx-momentum-politicalrisk-filippou-2014`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Global Political Risk and Currency Momentum (Ilias Filippou, Arie Eskenazi Gozluklu, Mark Taylor, 2018). https://doi.org/10.1017/s0022109018000686
- Found by: openalex (`doi:10.1017/s0022109018000686`); text used: full text (https://web.archive.org/web/2id_/https://wrap.warwick.ac.uk/96779/3/WRAP-global-political-risk-currency-momentum-Fillippou-2017.pdf), read in memory, references and proofs removed (10,697 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a cross-sectional currency momentum strategy (winners minus losers, formed monthly) that can be computed from spot rates and interest differentials. We can trade it on the G10 part of the authors' 48 currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.66, annual return: 0.0629, annual vol: 0.0958
- Where: Table 2, Panel A, column WMLτ (formation 1 month, holding 1 month, after transaction costs, 48 currencies, January 1985 to January 2014). Before costs the Sharpe ratio is 1.06 and the mean return 10.18%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Exchange Rate Data); our own choice: Restriction to the nine non-dollar G10 currencies; the paper uses 48 countries.
- Rule 2: found in the paper (Section 5.1, Descriptive Statistics)
- Rule 3: found in the paper (Section 4, Currency Excess Returns); our own choice: Using the previous month-end rate difference divided by 12 in place of the forward discount, and the decision-date value if none is available at the first decision.
- Rule 4: found in the paper (Section 4, Momentum Portfolios); our own choice: Two currencies in each extreme portfolio.
- Rule 5: found in the paper (Section 4, Momentum Portfolios); our own choice: Scaling each leg to 100% of NAV.
- Rule 6: found in the paper (Section 4, Momentum Portfolios)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The formation return adds the interest differential read on the decision date (month-end t), labelled our choice. The paper's excess return over month t uses the forward set at its start (t-1), so the differential should be read at the previous month-end, then divided by 12. (the paper: "buys a foreign currency in the one-month forward market at time t")

## Notes from extraction to coding
Take the previous month-end close as the last available close in the calendar month before the decision date. The interest-rate difference in the formation return must be the one at that previous month-end, not the current one. If the engine gives the rate history, read it at that date. If it exposes only the decision-date value, store each monthly decision's values with their date and use the ones stored at the previous month-end; when none are stored (first call), use the current values. Check the sign convention of the engine's rate difference: it should be base rate minus quote rate, so foreign-minus-US equals the difference for XXX_USD pairs and its negative for USD_XXX pairs. Drop a currency with a missing price or rate from that month's ranking; if fewer than four remain, hold nothing. Break ties by the order of the instruments list. If there is no previous month-end in the window, return all zeros. Gross exposure is exactly 2.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-politicalrisk-filippou-2014 --match yes` (or `--match no --note "..."`)
