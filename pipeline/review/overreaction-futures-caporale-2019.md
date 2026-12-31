# Overreaction-Count Fair Value on Commodity and Bond Futures (`overreaction-futures-caporale-2019`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: On stock price overreactions: frequency, seasonality and information content (Guglielmo Maria Caporale, Alex Plastun, 2019). https://doi.org/10.2139/ssrn.3198485
- Found by: openalex (`doi:10.2139/ssrn.3198485#overreaction-count-fair-value-on-commodity-and-bond-futures`); text used: full text (https://www.econstor.eu/bitstream/10419/314075/1/1689564903.pdf), read in memory, references and proofs removed (4,576 characters)
- One of several strategies in this paper: Overreaction-Count Fair Value on Commodity and Bond Futures: Apply the monthly fair-value rule to CL=F, GC=F, HG=F, ZC=F and ZN=F, with each market's large-down-day threshold and return-on-count regression estimated on its own trailing data. Buy a market for the next month when its monthly return falls short of the model-implied return.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper briefly proposes a trading use of its results: estimate a fair value from the month's count of large down days and buy when that value is above the current price. It needs only daily closes, so it can be applied to the named commodity and bond futures, with the unstated details filled in.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methodology); our own choice: The five futures markets and the equal 20% slices.
- Rule 2: found in the paper (Section 3, equation (1)); our own choice: Trailing estimation window and the 24-month minimum.
- Rule 3: found in the paper (Section 4, Empirical results, first paragraphs); our own choice: Reading the criterion as each market's 10th percentile of daily returns.
- Rule 4: found in the paper (Section 3, static approach)
- Rule 5: found in the paper (Section 4, before Table 14); our own choice: Rolling re-estimation; zero weight if the count does not vary.
- Rule 6: found in the paper (Section 4, final paragraph before Conclusions); our own choice: Building the fair price from the previous month-end close.
- Rule 7: found in the paper (Section 4, final paragraph before Conclusions); our own choice: One-month holding period, no short positions.

## Notes from extraction to coding
Drop the first calendar month in the window, since it may be partial and has no previous month-end close. A month needs the previous month's last close for R_m and for the first day's daily return. The decision date is the last session of month T, so month T counts as complete. Compute the percentile with numpy's default linear interpolation over the daily returns of exactly the months used in the regression. Futures prices are back-adjusted, so use only price ratios. The fair-price test reduces to R_T < a + b*OF_T. Each market's state is recomputed every month, and an unmet condition sets its weight to 0. Skip missing prices per market.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overreaction-futures-caporale-2019 --match yes` (or `--match no --note "..."`)
