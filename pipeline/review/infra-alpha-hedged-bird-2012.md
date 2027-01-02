# Synthetic Infrastructure: Covered Calls plus Inflation-Linked Bonds (`infra-alpha-hedged-bird-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Infrastructure: Real Assets and Real Returns (Ron Bird, Harry Liem, Susan Thorp, 2012). https://doi.org/10.1111/j.1468-036x.2012.00650.x
- Found by: openalex (`doi:10.1111/j.1468-036x.2012.00650.x`); text used: full text (https://www.uts.edu.au/sites/default/files/wp11.pdf), read in memory, references and proofs removed (4,378 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 7 states a portfolio (a covered-call index and inflation-linked bonds, with weights re-estimated monthly on an expanding window) and Table 7 reports its out-of-sample returns. The US version can be built from liquid ETFs; the Australian version is outside our data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.066, annual vol: 0.067
- Where: Table 7, US 'Replicator' column, out of sample January 1998 to December 2009. The paper gives no Sharpe ratio; its 'reward to risk' of 1.0 is return divided by risk, with no risk-free rate subtracted.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7, p. 17); our own choice: The tickers XLU, PBP and TIP standing in for the paper's indices; the month-end decision day.
- Rule 2: found in the paper (Table 2 caption); our own choice: Using the same log returns in the replication regression.
- Rule 3: found in the paper (Section 7, p. 17); our own choice: The three-year window is moved to 2015-2017, where our data start; cash before it is complete.
- Rule 4: found in the paper (Section 7, p. 18); our own choice: Intercept, weights summing to 1 and bounded between 0 and 1.
- Rule 5: found in the paper (Section 7, p. 18)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rule starts trading after 30 monthly returns (about August 2017). The paper's initial window is three full years, with out-of-sample trading from the next January; 30 is only a floor that window satisfies. Require the three-year window (35 returns at end-December 2017), first holding January 2018, as the deviation note itself assumes. (the paper: "from January 1995 to December 1997 is used to set the initial")

## Notes from extraction to coding
Build month-end closes from the daily history (the last available close in each calendar month) and keep only months where all three series have a value. The first return is February 2015, so there are 35 returns at the end of December 2017, which is the first decision with positions (traded at the first session of January 2018). The strategy needs the whole history since January 2015, not a rolling window. Log return = ln(P_t / P_t-1). Use the same ddof for cov and var. If there are fewer than 35 returns or var(d) is zero, return zero weights. Otherwise return {PBP: w, TIP: 1 - w, XLU: 0}. Reset to the target weights at every month-end, even if they barely changed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review infra-alpha-hedged-bird-2012 --match yes` (or `--match no --note "..."`)
