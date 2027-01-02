# Currency Carry Only After US Rate Cuts (`carry-after-fed-cuts-falconio-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Carry Trades and Monetary Conditions (Andrea Falconio, 2016). https://doi.org/10.2139/ssrn.2854134
- Found by: openalex (`doi:10.2139/ssrn.2854134#carry-trade-only-after-expansive-us-monetary-policy`); text used: full text (https://www.ecb.europa.eu//pub/pdf/scpwps/ecbwp1968.pdf), read in memory, references and proofs removed (2,912 characters)
- One of several strategies in this paper: Carry trade only after expansive US monetary policy: Hold the high-minus-low currency carry portfolio in a month only if the latest change in the federal funds rate up to the previous month was a cut, and stay in cash after a rise; monthly. It needs the level of the US policy rate, which the currency-pair data do not show on their own.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors chart this rule themselves: hold the high-minus-low carry portfolio only after expansive US policy. Only the direction of the latest US rate change is needed, and it can be estimated from the common move of all nine dollar interest differentials, so it is built as a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.1, annual return: 0.0907, annual vol: None
- Where: Table 3, Panel B (net of transaction costs), Expansive column, November 1983 to December 2007, 37 currencies. The figures describe the months after expansive policy only, not a series that includes the months in cash, so they are not directly comparable with the full timed strategy.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Empirical framework); our own choice: Nine G10 currencies and the use of the pair's interest-rate difference in place of the forward discount
- Rule 2: our own choice: The whole estimation method: the median of daily changes in the dollar differentials, summed by month
- Rule 3: found in the paper (Section 2.2, Monetary policy measures); our own choice: The 0.10 percentage point threshold
- Rule 4: found in the paper (Section 3, Empirical framework)
- Rule 5: found in the paper (Section 3, Empirical framework); our own choice: Two currencies per side, equally weighted at 50% each
- Rule 6: found in the paper (Figure 1, note); our own choice: Holding nothing before the first detected rate change

## Notes from extraction to coding
Check the engine's sign convention for the pair's interest difference (expected: base rate minus quote rate), so that d_x = r_x - r_USD for every foreign currency x. Check its units too: 0.10 percentage points is 0.10 if the rates are in percent and 0.001 if they are fractions.

Compute the daily estimate c_s = -median_x(d_x,s - d_x,s-1), using the currencies with data on both days (at least 5, otherwise c_s = 0). Sum c_s by calendar month, with the first session of a month differenced against the last session of the previous month. The decision date's month counts in full.

Recompute the label from the whole available history at each call, so the function is stateless. Ask for all history (expanding window). Only about one month is needed mechanically, but the label needs a detected move, and the moves from late 2015 onward are enough for a 2018 start. Use a small numeric tolerance at the threshold.

Break ranking ties by the order of the instrument list. If fewer than 4 currencies have a differential, hold nothing.

As a sanity check only (do not hard-code it), the label should be restrictive through 2018, expansive from about mid or late 2019 until early 2022, restrictive from 2022 until about autumn 2024, and expansive afterwards. If the detected labels differ widely, inspect how the engine's rate series are built.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-after-fed-cuts-falconio-2016 --match yes` (or `--match no --note "..."`)
